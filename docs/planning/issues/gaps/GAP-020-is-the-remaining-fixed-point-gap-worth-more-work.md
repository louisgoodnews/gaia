---
id: GAP-020
type: gap
title: "Is the remaining fixed-point gap worth more work?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-026, TASK-029]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-020: Is the remaining fixed-point gap worth more work?

## Current state

After TASK-026 the fixed-point step is about 1.4 times the raw path on this container. TASK-029 is to explain the rest.

## Desired state

A decision on whether the remaining gap is worth more work, from a measured explanation.

## Notes

Measurements on this container are noisy.

## Decision

Accepted by the project owner, without review, on the measurement recommendation in [docs/engine/RECOMMENDATIONS-MEASURE.md](../../../engine/RECOMMENDATIONS-MEASURE.md): Do not spend more on the scene step. The residual is about 1.5 microseconds of a 197 microsecond frame, under 1 percent, and about 80 percent of the frame is BLAKE3.
