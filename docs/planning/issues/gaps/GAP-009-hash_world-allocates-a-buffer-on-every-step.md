---
id: GAP-009
type: gap
title: "hash_world allocates a buffer on every step"
status: accepted
resolution: accepted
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

## Decision

Accepted by the project owner, without review, on the measurement recommendation in [docs/engine/RECOMMENDATIONS-MEASURE.md](../../../engine/RECOMMENDATIONS-MEASURE.md): Keep a loop-owned buffer and use push_u64_le. Allocations drop from 12 to 0 per call. The allocation alone is inside noise; push_u64_le saves about 16 percent.
