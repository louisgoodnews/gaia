---
id: EPIC-015
type: epic
title: "Post-M2 performance"
status: done
resolution: completed
priority: medium
milestone: MS-003
blocked_by: []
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
# EPIC-015: Post-M2 performance

## Summary

The performance pass that follows M2: measure the costs M2 left in place, and reduce them without breaking the milestone's success tests. Delivered by STORY-015.

## Acceptance criteria

- [x] The zero-allocation budget holds for every frame of a full scene run (per-frame scope, GAP-029). Run setup is a pinned count outside the budget: 7 for run_scene.
- [x] The frame ledger's frame-time share is measured against the 5 percent budget (STORY-024: 1.22 percent of the 16.67 ms frame, a pass).
