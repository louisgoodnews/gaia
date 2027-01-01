---
id: TASK-029
type: task
title: "Post-M1 performance optimisation"
status: backlog
resolution: null
priority: medium
story: STORY-015
milestone: MS-003
blocked_by: [TASK-023]
blocks: []
relates_to: [TASK-026, TASK-022, TASK-028]
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/FRAME-LEDGER.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-029: Post-M1 performance optimisation

## Description

Once M1 is done, remove the costs that M1 left in place, and measure the budgets that M1 could not yet judge. Three
items are known:
- `gaia.phoebe`'s `hash_world` allocates a byte buffer on every step, so a full scene run is not allocation-free.
  Remove the allocation, so the zero-allocation budget holds for the whole run.
- The frame ledger's cost is measured in bytes only. Measure its time against the 5 percent frame-time budget
  (vision 6.9 and FRAME-LEDGER.md), on the M1 scene, and record the result.
- The fixed-point scene step still costs about 1.4 times the raw path after TASK-026 (vision 3.1). Find what is left,
  and decide whether it is worth more work.

## Definition of done

- [ ] `hash_world` does not allocate per step, and a full `run_scene` passes the zero-allocation budget
- [ ] The ledger's frame-time share is measured against the 5 percent budget, and the result is recorded
- [ ] The fixed-point scene step's remaining gap is measured and explained, or the decision to leave it is recorded
- [ ] Measurements are interleaved runs on the same machine, with the machine recorded
- [ ] Changed behaviour is covered by tests, and the gate passes
- [ ] Docs updated where a number or behaviour changed

## Resolution

## Notes

Blocked on TASK-023 so that M1 closes first. Measurements on this container are noisy; compare variants from the same
run, and note the machine in any recorded figure.
