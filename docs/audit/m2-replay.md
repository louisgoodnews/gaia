# M2 Replay: audit

- Commit: e6a60f0
- Date: 2027-01-01
- Milestone: MS-002
- Verdict: partial. The milestone checks all three exit criteria, but each one holds only in a weakened form, and the 5% ledger-cost risk was not measured on this tree.

## Criteria

### 1. Default and replay contexts produce matching per-step hashes on the M2 scene

**Partial.**

The scene test compares one hash per frame. `crates/scene/replay_tests.blood` runs the M2 scene (`start_world`, `scripted_inputs`, `frame_order`, `run_system`, `FRAMES`) through `gaia.phoebe.run`, then feeds the recorded input log to `gaia.phoebe.replay`, and asserts `first_divergence` is `None`. `crates/phoebe/trace.blood` walks every step and compares the 32 hash bytes. A second test changes one raw unit of the kick at frame 100 and asserts the first difference is that frame. `crates/phoebe/hash.blood` hashes the step count, the entity count, and every entity's position and velocity. The test "the default run's trace is the scene's trace" also ties that run to `run_scene`.

**Gap.** Those two calls are not two contexts. `replay` in `crates/phoebe/loop.blood` calls `run` and returns its trace. There is no `gaia.cronus`. Vision 6.1, which MS-002 cites, defines the default context as the scheduler that builds a dependency graph and runs disjoint writers in parallel, and the replay context as the context that supplies recorded inputs. TASK-020 records the limit: the two paths differ only in the input source, because there is no scheduler, and the systems reach state through Phoebe accessors rather than Themis columns. `crates/scene/contexts.blood` types a `gaia.themis.Ctx` and then calls public `World.velocity_at` / `position_at` / `set_velocity` / `set_position`. The same accessors are public on the world, so the context is not the only route. The matching hashes show that one function, re-fed its own log, is deterministic. They do not show a default context and a replay context agreeing.

### 2. Five seeded manifest violations are caught; five clean systems raise no alarm

**Partial.**

`tools/manifest/check_tests.blood` audits `tools/manifest/fixtures/clean` (five files, zero violations) and `tools/manifest/fixtures/violations` (five files, five violations): one `undeclared-write`, one `bad-budget`, one `missing-field`, one `unknown-determinism`, and one `no-owner`. The five clean files are `damage`, `gravity`, `integrate`, `mass_audit`, and `targeting`. The checker is `tools/manifest/check.blood`. The gate step `manifests` in `scripts/ci/ci.py` runs `blood run tools/manifest`, which searches `crates/` and `app/` only. The only engine manifests there are `crates/scene/kick.manifest` and `crates/scene/motion.manifest`.

**Gap.** The five alarms are mismatches inside hand-written fixture text, not faults in a running system. `check_writes` compares the `observed_writes` field to the `writes` field of the same file. TASK-021 and GAP-011 both say `observed_writes` is written by hand, reads are not checked against code, and budgets are not measured. GAP-011 is accepted, not implemented. `bad-budget` is `budget_us <= 0` (`overrun.manifest` sets `0`); it is not a measured overrun. `unknown-determinism` is the token `random` (`shuffle.manifest`), not a nondeterministic iteration. A system that writes a component it did not declare, while its manifest lists that write under both `writes` and `observed_writes`, raises no alarm. The five clean "systems" are fixtures, not the scene. The budget half of the manifest contract was redefined from a measured frame cost to a positive integer in the file.

### 3. A fixed scripted query procedure, seeing only the ledger query interface and making at most five calls, names the system and frame for at least 18 of 20 faults, with the procedure and fault table fixed before the score

**Partial.**

The fault table in `crates/scene/fault_model.blood` matches section 7 of `docs/engine/FAULT-PROCEDURE.md`: twenty faults, ten `KickVelocityOffset` attributed to kick and ten position faults attributed to motion. `git diff 3c4711f HEAD` is empty for both that file and the procedure record. The table was not edited after the score commit `3c4711f`. `crates/scene/fault_score.blood` runs `localise` on each fault against `clean_fault()` and counts answers whose frame and `fault_system` match. `crates/scene/fault_tests.blood` asserts `total == 20`, `correct == 20`, no misses, and `max_calls <= 5`. The comparison procedure `localise_by_state` is still pinned at 10 of 20. The correctness count is not computed inside `localise`; a wrong answer fails the test. GAP-003, which GAP-008 said had to be decided before a scripted score counted, is marked resolved.

**Gap.** On this commit the procedure sees more than the query interface, and it is not the procedure that was scored.

`docs/engine/FAULT-PROCEDURE.md` allows `records_in_range`, `read_frame`, and `record_index_of`, and the fields those calls return. It forbids reading a ledger's internal store. At the scored commit `c505ff0`, `first_difference` walked `r.frames` on the records the query returned. After the score, `8344495` and `c4da9ac` changed `crates/scene/fault_query.blood`. `fact_in` and `first_difference` now index `Ledger.facts` with `Record.first` and `Record.count`. `facts` is a public field of the store (`crates/ledger/ledger.blood`). `frames_of` is the query that copies a record's frames (`crates/ledger/query.blood`, and `docs/engine/FRAME-LEDGER.md`) and the procedure does not call it. `FRAME-LEDGER.md` still says the query reads only the query interface. No new score was written. The procedure record's last commit is `3c4711f`, and that record says a later change to the procedure needs a new record and leaves the old score in the history. The 20 of 20 in section 9 is the score of `c505ff0`, not of `e6a60f0`. `ae99341`, also after the score, changed the state hash the procedure uses to pick the frame, from positions only to the loop's full step hash, and the score was not taken again.

The five-call limit is not measured. `localise` assigns `calls: 2` or `calls: 3`. The test reads that field. Nothing in `gaia.ledger` counts calls. A walk of `facts` does not increment it. `localise_by_state` still bounds the range with the scene constant `FRAMES` and names the system with `POSITION_BIT`. The scored function does not use those names, but it shares the helper that now takes the whole ledger.

The signal is also the injection. `crates/scene/fault_inject.blood` writes the fault inside the system the ground truth names, and the loop closes that system's digest around the call (`crates/phoebe/loop.blood`, `crates/scene/fault_ledger.blood`). Finding the first digest that differs finds the system the harness just wrapped. That is why 20 of 20 is the expected result once digests exist, and why the state-only procedure stays at 10. TASK-035, the test that no system is named when the frame differs and no digest does, is still `ready` and not started. The per-fault rows in the procedure record are not asserted one by one; two spot tests check faults 1 and 11, and the rest are inferred from `correct == 20`.

## Risk

The milestone risk is that the ledger's volume cost may exceed the 5% budget (`docs/planning/milestones/MS-002-m2-replay.md`). It was measured as time, and the pass depends on a base that was changed after the measurement failed. Byte volume was not compared with 5%.

Recorded time, all cited, none re-measured for this audit:

- Against the scene loop, the ledger is over 5%. `docs/engine/LEDGER-FAULT-LOCALISATION.md` (TASK-028 table) records 83 µs a frame as 43% of the loop frame and marks 83 µs not reproduced. The reproduced median there is 131 µs, 45% of a 291 µs loop frame, and about 0.8% of a 16.7 ms frame. GAP-010 records the same split and says the M2 result fails as written against the scene frame. GAP-021 accepts the overrun on the loop-frame base (about 210 µs, about 110% of a 193 µs loop) and says it does not adopt a 60 Hz base.
- GAP-022 then sets the base to the fixed step, 1/60 s (16.67 ms), so 5% is 833 µs. On that base the same 131 µs class of result passes. The gap says the check is weak: the whole M2 loop is under 2% of the deadline, and a ledger of about 800 µs would still pass.
- STORY-024 records a later median of 203 µs a frame (202.6 µs in the table; worst of 15 rounds 324 µs), 1.22% of 16.67 ms, worst 1.95%, against a 833 µs budget. The story outcome says pass. The same section says every ledger figure was taken on the pre-merge harness at `ba2c8c8` (one hash buffer per step, the scene closing its own digests) and that the merged harness on `origin/main` was not measured. TASK-040 kept those numbers and marked the pass on the merged code pending. This commit is that later code: `run_with_ledger` calls `step_into` with one buffer (`crates/scene/fault_ledger.blood`). The recorded pass is not a measurement of `e6a60f0`.

Byte volume is a different quantity. `crates/ledger/volume_tests.blood` asserts one batch of 60 one-system frames is `48 + 60 × 76 = 4608` covered bytes. `docs/engine/FRAME-LEDGER.md` states 77.3 bytes a frame with the stored hash, and 103.3 bytes a frame for the two-system scene by arithmetic on the layout, not a second measurement. That page says the 5% budget is frame time and is not applied to these bytes. STORY-024 also says the record volume was not re-measured.

## Overclaims

- MS-002 is `done` with every exit box checked. EPIC-009 is `done` while its only acceptance line is unchecked, and that line still says "an agent" names the system in 18 of 20 (`docs/planning/issues/epics/EPIC-009-frame-ledger-and-system-contracts.md`). STORY-009 checks that line as met by the scripted 20 of 20.
- EPIC-010 is `ready`, not done. Its only acceptance line, matching hashes on two machines with different core counts, is unchecked. TASK-024 says the two-machine check is not done. STORY-010 still says the epic's acceptance criteria are met. The roadmap counts the story closed and leaves the epic ready, under a milestone marked done.
- `docs/engine/LEDGER-FAULT-LOCALISATION.md` still describes the scored query as falling back to the Position writer. `localise` does not. TASK-036, which is meant to correct that, is `ready`. TASK-035, which would test the no-system path, is `ready`.
- `docs/engine/FRAME-LEDGER.md` says the localisation query reads only the query interface, and its volume section says nothing has benchmarked append cost against step time. Both are stale against `fault_query.blood` and the STORY-024 section.
- STORY-024's outcome states a pass at 1.22% of 16.67 ms. The measurement note in the same story's cited section says that pass is pre-merge and pending on the merged loop. The 5% test was redefined from the loop frame, where the recorded share is over 5%, to a 16.67 ms frame, where the same microseconds pass.
- TASK-020, TASK-021, and TASK-024 are `done` with every definition-of-done box unchecked. TASK-023's unit-test box is ticked by a note that the score test needs a 400 s timeout and exceeds 180 s. TASK-039 later records that same test at 65.4 s and 54.5 s, so the 400 s note is stale; the committed timeout is still `@timeout(ms: 180000)`.

## Not reviewed

This audit did not run the compiler, `blood test`, `blood bench`, or `scripts/check.sh`. Nothing here confirms that `replay_tests.blood`, `fault_tests.blood`, `tools/manifest/check_tests.blood`, or `crates/ledger/volume_tests.blood` pass on `e6a60f0`. The 20 of 20 score, the manifest fixture result, and the hash match are judgments of the source and the written records, not of an execution. The ledger's share of frame time on this commit was not measured, and the STORY-024 probe (`crates/scene/probe_bench.blood`) is not in the tree. Compile-fail behaviour of an undeclared Themis read was not checked; TASK-018 and TASK-020 say that check is manual.
