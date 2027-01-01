---
id: EPIC-015
type: epic
title: "Post-M1 performance"
status: backlog
resolution: null
priority: medium
milestone: MS-003
blocked_by: [TASK-023]
blocks: []
relates_to: [STORY-015]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-015: Post-M1 performance

## Summary

The performance pass that follows M1: measure the costs M1 left in place, and reduce them without breaking the milestone's success tests. Delivered by STORY-015.

## Acceptance criteria

- [ ] The zero-allocation budget holds for a full scene run.
- [ ] The frame ledger's frame-time share is measured against the 5 percent budget.
