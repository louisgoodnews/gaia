# M3 Store: audit

- Commit: e6a60f0
- Date: 2027-01-01
- Milestone: MS-003
- Verdict: partial. The stale-handle error is one `fail` path for every build, but a write in a read-only phase is refused only by a hand script outside the gate, and the frame-region reset was marked independent only after the test was changed to a matched residual while the recorded absolute time still grows.

## Criteria

### (a) A stale handle returns an error in debug and release

**Met.**

`Store.resolve` returns `HandleError.Stale` when the slot is missing or the generation does not match, and `HandleError.Unknown` when the index is past the table (`crates/store/store.blood`). The check is a `fail`, not a debug assertion, and the file has no build split. `Store.remove` clears the live flag and bumps the generation before the index can be reused; a slot at `MAX_GENERATION` (`4294967295`) is retired instead of wrapped, so an old generation is not issued again. `crates/store/store_tests.blood` asserts `Stale` after removal, after a second removal of the same handle, and after the index is recycled, and it asserts that the new handle still resolves.

`scripts/ci/ci.py` runs `blood test` and `blood test --release` over the workspace. `workspace.blood` members include `crates/*`, so those tests are in both lanes. The merge record is the fast lane, which drops `test-release` (`SLOW_STEPS` in `scripts/ci/ci.py`). The refusal itself does not depend on that lane: the same `fail` is what a release build compiles.

**Gap.** This audit did not run either lane. STORY-012's "6 of 6" in debug and in release is a write-up; the tree has no test log. The frozen read does not return the error: `Frozen.slot_of` maps a stale or unknown handle to `None` (`crates/store/freeze.blood`), and `freeze_tests.blood` asserts that. That is not another entity's slot. A handle also carries no store identity (`crates/store/handle.blood`); GAP-031 is still open, so a handle from another store can resolve when the index and generation happen to match.

### (b) A read-only phase performs no locking on its read path, and a write inside it is refused

**Partial.**

The frozen read is `Frozen.is_live` and `Frozen.slot_of`, which call `Store.is_live`: a bounds check, the live flag, and a generation compare (`crates/store/freeze.blood`, `crates/store/store.blood`). Neither function calls a lock. The only `std.sync.Mutex` under `crates/store` is the comparison bench `bench_locked_read` (`crates/store/freeze_bench.blood`). On the source of the read path, the "no locking" half holds.

The write half is not enforced by the compiler in CI. It is a note plus a hand script. `crates/store/compile_fail/run.sh` builds a scratch workspace and expects `write_in_phase` to be refused with `live_view`, and `write_after_phase` to be accepted. `scripts/ci/ci.py` never runs that script: its steps are lint, check, test, test-release, build, and the Python and generator checks. `workspace.blood` does not list the fixtures. They sit under `crates/store/compile_fail/`, and both package comments say the gate never builds them. STORY-013 says the script is run by hand and quotes a `live_view` refusal; the milestone repeats "run by hand, not in the gate" and still checks the vision box.

The phase is also not a scope. STORY-013 says the borrow lasts until the last use of `Frozen`, and dropping it early lets a write through. The accepted control, `write_after_phase`, is that write. There is no lexical phase block (`crates/store/phase.blood` freezes for the call only because the parameter is `view Store` and the `Frozen` is used until `par_map` returns).

**Gap.** The IR comparison in STORY-013 (frozen read versus `std.sync.mutex_lock_linked`) is not a file in the tree, and this audit did not emit IR. Whether `std.tasks.par_map` locks inside the runtime is not visible from `crates/store`. EPIC-013's checked parallel read "over the M2 scene" goes through `FrozenWorld` on `gaia.phoebe.World` (`crates/scene/frozen_world.blood`). STORY-013 says that read is not the store.

### (c) A frame region resets in time that does not depend on how many objects it held

**Not met.**

Vision 6.2 (c) is about the reset's own time: it does not depend on how many objects the region held (`docs/vision/VISION.md`). The milestone checks a different test: "independent of object count against its matched control", and it says absolute time still rises from about 28 ns to 36 to 53 ns at a million objects (`docs/planning/milestones/MS-003-m3-store.md`). That rise is what the recorded tables show. The criterion was redefined; it was not met as written.

The only numbers are in `docs/planning/issues/stories/STORY-014-frame-regions.md`. There is no bench log beside the story. All figures below are quoted from that file.

- First harness, median of round medians: 28 ns at 10 objects (rounds 28, 28, 28, 42, 27), 37 ns at 10000 (37, 37, 37, 51, 36), 64 ns at 1000000 (64, 64, 82, 64, 64).
- Corrected harness, reset, three runs: 28 / 28 / 37 ns at 10 objects, and 36 / 36 / 53 ns at 1000000. This is the milestone's "about 28 ns to 36 to 53 ns". The empty control at 1000000 in the same table is 56 / 168 / 61 ns, and the story says run 2 was noisy.
- Matched harness, medians of round medians: reset 27 / 28 / 27 ns at 10 objects and 34 / 34 / 35 ns at 1000000; scratch-reset control 27 / 28 / 27 ns and 34 / 34 / 36 ns. The story's residual (reset minus that control) is 0 / 0 / 0 ns at 10, 10000, 100000, and 1000000, with a round range of -9 to +21 ns at 1000000.

Absolute reset time grows in every table. The 0 ns residual says the large reset was not slower than a one-object reset timed in the same window after the same fill. That is a different test from vision 6.2 (c). EPIC-014 still checks the vision sentence. `crates/region/region.blood` says the reset "takes the same time whatever the count". The tables do not.

The reset in `gaia.region` is a generation increment and `items.clear()`, with no loop in that package. `crates/region/region_tests.blood` checks that a reset allocates nothing at 10 and at 100000 objects, and that a `Ref` from before the reset is `RegionError.Stale`. Those tests do not time the reset. `scripts/ci/ci.py` does not run `tools/regionbench`. The harness that is in the tree (`tools/regionbench/main.blood`) is the matched design: counts 10, 10000, 100000, and 1000000; 200 samples; 9 rounds; modes reset, scratch-reset, and empty window; `FLUSH_WORDS` is 0, so the cache-flush variant is off. The story's flush result (about +10 ns at both 10 and 1000000 objects, windows 51 to 88 ns) and its fixed-capacity result (27 ns at a 10-object fill, 46 to 57 ns at a 1000000 fill) are not what this file runs. The timed scratch path allocates one object after the warm-up and resets that, while the story calls the control a two-object region.

**Gap.** Count-independence was not shown for the reset time. It was shown, as a median of 0 ns, for a residual whose spread at a million objects (-9 to +21 ns) is wider than the rise that residual is used to dismiss. The milestone's own parenthetical is the failed vision measurement, left checked under a new name.

## Overclaims

- MS-003 checks vision 6.2 as passed. (b)'s compiler refusal is outside the gate. (c) was rewritten to a matched residual while absolute time still rises, and the milestone text says so in the same checked bullet.
- EPIC-013 checks a compile-fail test and a parallel read of the M2 scene. The compile-fail program is not a CI step. The scene read does not use `gaia.store`.
- EPIC-014 checks "does not depend on how many objects it held". STORY-014 then treats the 0 ns residual as that sentence. The status line says all three criteria are verified.
- `crates/region/region.blood` states that reset time does not depend on count. STORY-014's tables contradict that for absolute time.
- STORY-012's pass counts and STORY-013's IR comparison have no log and no IR file in the tree. The checked boxes are not that evidence.
- GAP-031 is open on this milestone. Closing STORY-012 did not make a handle name its store, so "rather than another entity's data" is not true across stores.

## Not reviewed

- Nothing here was compiled. Not run: `blood test`, `blood test --release`, `blood check`, `crates/store/compile_fail/run.sh`, `blood build --emit ir`, and `tools/regionbench`. Whether the current compiler still refuses `write_in_phase` with `live_view`, and whether a release build still returns `HandleError.Stale`, was not re-executed.
- `Vec.clear` is not in this repository. The claim that clear visits no object is unchecked. If clear walks the elements, the reset depends on count in the library, not only in the timer.
- Whether `std.tasks.par_map` or `PoolTasks` takes a lock is not visible from `crates/store`.
- EPIC-015, STORY-015, and TASK-029 sit on MS-003 and were not re-measured. They are not the vision 6.2 tests.
