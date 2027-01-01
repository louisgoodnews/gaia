---
id: TASK-038
type: task
title: "Remove per-frame allocations from the ledger path"
status: ready
resolution: null
priority: medium
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-029]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-038: Remove per-frame allocations from the ledger path

## Description

frame_fact, positions_of and take_digests in crates/scene/fault_ledger.blood still allocate per frame. These sit outside the zero-allocation budget.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] Ledger frame work allocates nothing per frame, measured with heap_allocs over a full run.
- [ ] The fault score and the pinned trace digest are unchanged.

## Resolution

Not started.
