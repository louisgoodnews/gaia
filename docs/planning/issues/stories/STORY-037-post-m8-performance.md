---
id: STORY-037
type: story
title: "Post-M8 performance"
status: backlog
resolution: null
priority: medium
epic: EPIC-033
milestone: MS-008
blocked_by: []
blocks: []
relates_to: [EPIC-033, EPIC-022, EPIC-023]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-02
updated: 2027-01-02
---
# STORY-037: Measure the protocol's cost per command against the frame budget.

## Summary

Measure the protocol's cost per command against the frame budget.

## Acceptance criteria

- [ ] The cost of each protocol command (list_systems, step, read_frames) is measured with its spread on the M2 scene.
- [ ] The step command's overhead over a direct step is measured and recorded against the 16.67 ms frame budget.
- [ ] A refused command (NotPermitted) costs no more than a permitted one, measured on the same scene, and the result is recorded.
