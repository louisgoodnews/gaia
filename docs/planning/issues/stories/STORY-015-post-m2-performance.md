---
id: STORY-015
type: story
title: "Post-M2 performance"
status: done
resolution: completed
priority: medium
epic: EPIC-015
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [TASK-029, TASK-026]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# STORY-015: Post-M2 performance

## Summary

Remove the costs M2 left in place, and measure the frame-time budgets it could not yet judge (TASK-029).

## Acceptance criteria

- [x] The zero-allocation budget holds for every frame of a full scene run (per-frame scope, GAP-029). Run setup is a pinned count outside the budget: 7 for run_scene.
- [x] The frame ledger's frame-time share is measured against the 5 percent budget (STORY-024: 1.22 percent of the 16.67 ms frame, a pass).
