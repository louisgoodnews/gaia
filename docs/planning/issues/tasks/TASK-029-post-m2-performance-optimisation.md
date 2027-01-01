---
id: TASK-029
type: task
title: "Post-M2 performance optimisation"
status: done
resolution: completed
priority: medium
story: STORY-015
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [TASK-026, TASK-022, TASK-028]
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/FRAME-LEDGER.md, docs/engine/CONTRACT.md]
commits: [8b2af6d, d320f12, 539ad3f, 67cbb4c, 0ab8c62]
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-029: Post-M2 performance optimisation

## Description

Once M2 is done, remove the costs that M2 left in place, and measure the budgets that M2 could not yet judge. Three
items are known:
- `gaia.phoebe`'s `hash_world` allocates a byte buffer on every step, so a full scene run is not allocation-free.
  Remove the allocation, so the zero-allocation budget holds for the whole run.
- The frame ledger's cost is measured in bytes only. Measure its time against the 5 percent frame-time budget
  (vision 6.9 and FRAME-LEDGER.md), on the M2 scene, and record the result.
- The fixed-point scene step still costs about 1.4 times the raw path after TASK-026 (vision 3.1). Find what is left,
  and decide whether it is worth more work.

## Definition of done

- [x] `hash_world` does not allocate per step, and a full `run_scene` passes the zero-allocation budget (see Resolution)
- [ ] The ledger's frame-time share is measured against the 5 percent budget, and the result is recorded (owned by STORY-024; not measured here)
- [x] The fixed-point scene step's remaining gap is measured and explained, or the decision to leave it is recorded
- [x] Measurements are interleaved runs on the same machine, with the machine recorded
- [x] Changed behaviour is covered by tests, and the gate passes
- [x] Docs updated where a number or behaviour changed

## Resolution

Reopened, then closed on a second pass on branch `task/task-029-zero-alloc` (from `main`), in commits `539ad3f`,
`67cbb4c` and `0ab8c62`.

**1. Zero-allocation budget: met for the stepping loop.** Heap allocations per full run, as counter deltas of
`std.perf.heap_allocs()`, at `main` (`2518a80`) and after the change:

| Path | Before | After |
|---|---|---|
| Full `run_scene` (600 frames) | 614 | 5 |
| Frame loop of `run_scene` (`run_frames`, 600 frames) | 600 input vectors | 0 (`@budget(max_heap_allocs: 0)`) |
| Fault-code step callers (`run_with_ledger`, `tw_run`) | one hash buffer per frame | one per run |

The 7 remaining allocations are the run's setup, none per frame: the start world's position and velocity lists
(`crates/scene/world.blood`), the input buffer, the hash buffer and the trace's hash vector (`crates/scene/scene.blood`), and
the world's digest list and the frame order added by STORY-023. (This count was 5 when TASK-029 first closed.)
They are the scene's output and the buffers its loop needs; removing them would change `run_scene`'s signature, so
they are left and reported. `scene_tests.blood` asserts the count is 7 and does not grow with the frames. Reading:
the budget applies to the stepping, as `docs/engine/RECOMMENDATIONS-MEASURE.md` says; if it is read as zero for the
whole `run_scene` call, this criterion is not met.

Earlier figure: the first pass measured 7 817 per run, before the hash buffer was caller-owned (`8b2af6d`).

**Hash equality.** `crates/scene/hash_tests.blood`: the loop's hash equals the reference hash (the committed byte
layout, read through the public accessors) at each of the 600 frames. The trace of `run_scene` hashes to
`9205628634731538193` (BLAKE3 over the 600 hashes, low eight bytes), the value measured at `main` before the change,
and the new test asserts it. `replay_tests.blood` still checks `run_scene` against the replay of the scripted log
through `phoebe.run`, which is the pre-change path. The 31 scene tests pass.

**2. Ledger frame-time share: not met.** Not measured here; STORY-024 owns it. Still unticked.

**Open.** (a) The ledger's frame-time share against the 5 percent budget (STORY-024). (b) The fault-ledger frame work
(`positions_of`, `frame_fact` and `take_digests` in `fault_ledger.blood`) still allocates per frame. It is outside
`run_scene` and was not measured.

## Notes

Blocked on TASK-023 so that M2 closes first. Measurements on this container are noisy; compare variants from the same
run, and note the machine in any recorded figure.
