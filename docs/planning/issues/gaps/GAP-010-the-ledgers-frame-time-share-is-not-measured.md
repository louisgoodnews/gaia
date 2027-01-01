---
id: GAP-010
type: gap
title: "The ledger's frame-time share is not measured"
status: open
resolution: null
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-022, TASK-029]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-010: The ledger's frame-time share is not measured

## Current state

The ledger's cost is measured in bytes (about 69 bytes a frame). The 5 percent budget is a share of frame time, which nobody has measured.

## Desired state

The ledger's time per frame is measured against the 5 percent budget on the M2 scene, and the result is recorded.

## Notes

Tracked in TASK-029.
