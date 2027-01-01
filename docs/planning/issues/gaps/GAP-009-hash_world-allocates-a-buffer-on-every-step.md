---
id: GAP-009
type: gap
title: "hash_world allocates a buffer on every step"
status: open
resolution: null
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-019, TASK-029]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-009: hash_world allocates a buffer on every step

## Current state

gaia.phoebe's hash_world builds a byte buffer each step, so a full scene run is not allocation-free. The per-frame systems are.

## Desired state

hash_world allocates nothing per step, and a full run passes the zero-allocation budget.

## Notes

Tracked in TASK-029 (post-M2 performance).
