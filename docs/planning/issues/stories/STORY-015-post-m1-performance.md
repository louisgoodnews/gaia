---
id: STORY-015
type: story
title: "Post-M1 performance"
status: backlog
resolution: null
priority: medium
epic: EPIC-015
milestone: MS-003
blocked_by: [TASK-023]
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
# STORY-015: Post-M1 performance

## Summary

Remove the costs M1 left in place, and measure the frame-time budgets it could not yet judge (TASK-029).

## Acceptance criteria

- [ ] The zero-allocation budget holds for a full scene run.
- [ ] The frame ledger's frame-time share is measured against the 5 percent budget.
