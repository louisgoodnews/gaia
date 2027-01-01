---
id: TASK-029
type: task
title: "Post-M2 performance optimisation"
status: in-progress
resolution: null
priority: medium
story: STORY-015
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [TASK-026, TASK-022, TASK-028]
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/FRAME-LEDGER.md, docs/engine/CONTRACT.md]
commits: [8b2af6d, d320f12]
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

- [ ] `hash_world` does not allocate per step, and a full `run_scene` passes the zero-allocation budget (not met: see Resolution)
- [ ] The ledger's frame-time share is measured against the 5 percent budget, and the result is recorded (owned by STORY-024; not measured here)
- [x] The fixed-point scene step's remaining gap is measured and explained, or the decision to leave it is recorded
- [x] Measurements are interleaved runs on the same machine, with the machine recorded
- [x] Changed behaviour is covered by tests, and the gate passes
- [x] Docs updated where a number or behaviour changed

## Resolution

Reopened: the zero-allocation budget is not met. `run_scene` still allocates for the per-frame input vectors, and the step callers in `fault_ledger.blood` and `two_writer.blood` allocate one buffer per call. The earlier "done" status was premature.


Completed on branch `task/task-029-post-m2-performance`, in two commits: `8b2af6d` (phoebe: caller-owned hash buffer) and
`d320f12` (scene: equality and budget tests). Two definition-of-done items are not met, and are owned elsewhere or left
open as below.

**1. `hash_world` allocation (GAP-009, accepted).** `hash_world` is now `hash_world_into(buf, world)`, which clears a
caller-owned buffer, writes with `push_u64_le`, and keeps the buffer's capacity. `run` owns one buffer for the run,
`step_into` takes one from its caller, and `step` keeps its signature and allocates a buffer for its one call.
Heap allocations, measured with `std.perf.heap_allocs` (counter deltas; 12 and 0 per hash call, 7 817 and 614 per full run):

| Path | Before | After |
|---|---|---|
| One hash call, fresh buffer | 12 | 12 (no longer used by the loop) |
| One hash call, reused buffer | 12 | 0 |
| Full `run_scene` | 7 817 | 614 |

The 614 are 600 per-frame input vectors built by `scripted_inputs` (the caller's, not removed here), and about 14 from
world construction, the run's buffers and the log's growth. So a full `run_scene` does not pass a zero-allocation budget
yet; the first DoD item stays open. `step`'s remaining callers (`fault_ledger.blood`, `two_writer.blood` in `gaia.scene`)
still allocate one buffer per call; moving them to `step_into` is outside this package and is left open.

**Time (same machine, five interleaved rounds, 30 samples per run, `blood bench`, `-O3`).** Machine: Intel Xeon
2.10 GHz, 4 vCPU, 16 GiB, Linux 6.18 container (noisy; compare within one run). Hash call over the 4 096-entity start world:
before 190 126 ns median (range 186 605 to 190 510), after 162 210 ns (range 159 600 to 167 491), 14.7 percent less.

**Hash equality.** `crates/scene/hash_tests.blood` rebuilds the committed byte layout from the public accessors and
asserts that `step` returns it at each of the 600 frames of the M2 scene, and that `run_scene`'s trace matches the
same hashes. Checked by mutation: a +1 on the step count fails the equality test, and an allocation inside the budgeted
function traps the budget test. The timing and allocation probe was not committed, because it carries the old
byte-at-a-time function, which the decision keeps in tests only.

**2. Ledger frame-time share against the 5 percent budget.** Not measured here. STORY-024 owns this measurement and is
not closed by this task. The hash change above lowers the loop's own hash time, which the ledger note in
`LEDGER-FAULT-LOCALISATION.md` now records, but it is not the ledger's share.

**3. Fixed-point scene step residual.** Not changed and not re-measured. The decision is GAP-020 (accepted):
do not spend more work on the scene step; the residual is about 1.5 µs of a frame, under 1 percent, and about 80 percent
of the frame is BLAKE3. See `docs/engine/RECOMMENDATIONS-MEASURE.md`, GAP-020.

**Open.** (a) The per-frame input vectors in `scripted_inputs`, which keep a full `run_scene` off a zero-allocation
budget. (b) `step` callers that still allocate one buffer per call. (c) STORY-024 (ledger time against the budget).

## Notes

Blocked on TASK-023 so that M2 closes first. Measurements on this container are noisy; compare variants from the same
run, and note the machine in any recorded figure.
