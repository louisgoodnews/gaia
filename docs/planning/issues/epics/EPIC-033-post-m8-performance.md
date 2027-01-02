---
id: EPIC-033
type: epic
title: "Post-M8 performance"
status: backlog
resolution: null
priority: medium
milestone: MS-008
blocked_by: []
blocks: []
relates_to: [STORY-037]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-02
updated: 2027-01-02
---
# EPIC-033: Post-M8 performance

## Summary

Measure what the control protocol costs an agent, and check it fits in the frame budget. An agent that steps a scene through the protocol must not slow the scene past its 16.67 ms budget, so each protocol command's cost is measured and recorded.

## Acceptance criteria

- [ ] The cost of each protocol command (list_systems, step, read_frames) is measured with its spread on the M2 scene.
- [ ] The step command's overhead over a direct step is measured and recorded against the 16.67 ms frame budget.
- [ ] A refused command (NotPermitted) costs no more than a permitted one, measured on the same scene, and the result is recorded.
