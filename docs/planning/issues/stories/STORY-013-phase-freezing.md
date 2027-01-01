---
id: STORY-013
type: story
title: "Phase freezing"
status: done
resolution: completed
epic: EPIC-013
priority: medium
milestone: MS-003
blocked_by: [STORY-012]
blocks: []
relates_to: []
duplicate_of: null
references: []
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-013: Phase freezing

## Summary

The freeze of a read-only phase: the store is borrowed read-only for the phase, parallel readers take no locks, and a write inside the phase does not compile.

## Acceptance criteria

- [x] A read-only phase performs no locking on its read path.
- [x] A write inside a frozen phase fails to compile, with a compile-fail test.
- [x] Parallel readers match a serial run over the M2 scene.

## Design

The freeze is a `Frozen` value in `crates/store/freeze.blood`: a struct whose only field is a `view Store`, a shared borrow
of the slot table. `freeze(s)` takes the store by view. `Frozen.is_live` and `Frozen.slot_of` read through that borrow and
take no lock. The borrow's life is the phase: it lasts to the last use of the `Frozen`, so a write to the store between the
freeze and that use is refused. There is no lexical phase block. Blood has no lifetime syntax, so the phase is the span of
the frozen value's use, not a marked region.

`crates/store/phase.blood` runs a read-only phase. `read_phase(s: view Store, hs)` freezes the store and reads every handle
with `std.tasks.par_map` on `PoolTasks`; `read_serial` is the serial run it must match. Inside `read_phase` the store is a
read parameter, so a write to it there is refused (`cannot_mutate_immutable_borrow`).

The store itself has no lock, so its read path is lock-free by construction; the freeze is what makes parallel reads safe.
`crates/store/package.blood` now grants `.Scheduler`, which `PoolTasks` needs.

## Verification

- Tests: `BLOOD_NO_VERDICT_CACHE=1 blood test crates/store`: 10 of 10 pass. Four are new in `freeze_tests.blood`: a frozen read
  sees the store's liveness for every handle (4096 entities, every third removed, 1000 reissued); a stale handle reads as
  None and a live one as its slot; a parallel phase returns the serial run's values in order; a phase reads stale handles
  as None.
- Compile-fail: `bash crates/store/compile_fail/run.sh` builds each fixture in a scratch workspace with a copy of the store.
  Control `write_after_phase` (the write after the last use of the frozen value) is accepted. `write_in_phase` (a write while
  the frozen value is used after it) is refused:

  ```
  [access] rejected live_view: cannot mutate or move `s` while view `f` borrows it (borrowed at expr 7) — finish using `f`
  first or `.clone()` it (gaia.store.write_in_phase:...write_while_frozen) at crates/write_in_phase/main.blood:10:5
  ```
  The script prints `PASS: refused with live_view`. The script is not run by `scripts/ci/ci.py`; it is run by hand.
- Read path has no lock: `blood build` of a probe entry with `--emit ir`. The frozen read (`Frozen.is_live`) calls only
  `Store.is_live`, which is loads, a bounds check and a compare, with no call into the mutex runtime. The locked read calls
  `std.sync.mutex_lock_linked`.
- Benchmark, `crates/store/freeze_bench.blood`, `blood bench -k bench_frozen_read` and `-k bench_locked_read`, 5 rounds, each
  round one of each (the order is not alternated). Each step reads one of 4096 live handles.

  | Round | Frozen median ns | Locked median ns |
  |---|---|---|
  | 1 | 2.72 | 22.90 |
  | 2 | 1.69 | 22.58 |
  | 3 | 1.74 | 23.10 |
  | 4 | 2.97 | 22.33 |
  | 5 | 1.92 | 23.81 |

  Median of round medians: frozen 1.92 ns (round range 1.69 to 2.97), locked 22.90 ns (round range 22.33 to 23.81). The locked
  baseline is a `std.sync.Mutex` around the store. Frozen reads are about 12 times faster here. The loop shapes differ only
  by the lock.
- Parallel versus serial over the M2 scene (third criterion): the scene's positions are phoebe world fields, so the store is
  not used for this check. `crates/scene/frozen_world.blood` adds `FrozenWorld`, a read-only view that holds a shared borrow
  (`view gaia.phoebe.World`) of the world, with `read_positions_parallel` (`std.tasks.par_map` on `PoolTasks`) and
  `read_positions_serial`. `crates/scene/frozen_tests.blood` steps the scene's world with the scripted inputs and, at frames
  1, 300 and 600, reads all 4096 entity positions both ways and asserts every index matches. It also asserts the world has
  moved (at least one non-zero position), so an all-zero match cannot pass. The same test checks the serial read against a
  direct `World.position_at` read at the start world. The scene's package grants `.Scheduler`, which `PoolTasks` needs; no
  scene logic, constant or system changed.
  `BLOOD_NO_VERDICT_CACHE=1 blood test crates/scene`: 40 of 40 pass (38 existing, 2 new), including the pinned hash,
  trace digest and fault score tests.
- `blood lint`: 0 findings for the workspace.

## Not verified and not expressible

- The check reads positions, not velocities, and at three frames (1, 300, 600), not every frame.
- The read goes through a view of the phoebe world, not through the store. The store's `freeze` is unchanged and still covers
  store entities only. Making the scene's entities store handles would need a store that carries values, which is not in this story.
- Blood's checker forbids a write only while the frozen value is used. If the phase is to cover a whole lexical block, the
  last use must be the block's end; a caller that drops the `Frozen` early lets writes through. The rule is enforced, but the
  phase's end is the last use, not a written scope.
- The compile-fail script is not wired into the gate.
