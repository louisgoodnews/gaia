---
id: STORY-019
type: story
title: "Post-M6 performance"
status: backlog
resolution: null
priority: medium
epic: EPIC-019
milestone: MS-007
blocked_by: [EPIC-030]
blocks: []
relates_to: [TASK-033]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# STORY-019: Post-M6 performance

## Summary

After M6, measure and reduce the cost of rollback: the re-simulation per step, the incremental Merkle root (vision 6.3), and desync detection through the Merkle roots.

## Acceptance criteria

- [ ] Rollback costs are measured, and desync detection still works after optimisation.
