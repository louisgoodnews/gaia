---
id: GAP-010
type: gap
title: "The ledger's frame-time share is not measured"
status: resolved
resolution: delivered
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

## Decision

Accepted by the project owner, without review, on the measurement recommendation in [docs/engine/RECOMMENDATIONS-MEASURE.md](../../../engine/RECOMMENDATIONS-MEASURE.md): The ledger costs about 84 microseconds a frame, about 43 percent of the M2 scene frame, so the M2 result fails as written. Against a 16.7 ms frame it is 0.5 percent. The budget base is decided in GAP-022.

## Resolution

Delivered by STORY-024 and TASK-029 (1.22 percent of the frame budget).
