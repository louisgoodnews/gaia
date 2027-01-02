---
id: GAP-015
type: gap
title: "What does the declared-access context cost in a release build?"
status: resolved
resolution: delivered
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-018, TASK-020]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-015: What does the declared-access context cost in a release build?

## Current state

Vision section 10, question 6: the measured overhead of passing contexts in Blood is not known, and it sets how far 6.1 can go in release builds. TASK-020 used contexts but did not time them.

## Desired state

A measured overhead of the contexts in release builds, and a decision on what the default context compiles to.

## Notes

Can be measured with the scene bench.

## Decision

Accepted by the project owner, without review, on the measurement recommendation in [docs/engine/RECOMMENDATIONS-MEASURE.md](../../../engine/RECOMMENDATIONS-MEASURE.md): Keep the context design. The context overhead is inside noise (4,025 ns against 4,061 ns per frame).

## Resolution

Delivered by the recorded context-overhead measurement (decision: keep the context design).
