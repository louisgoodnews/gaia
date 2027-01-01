---
id: STORY-016
type: story
title: "Post-M3 performance"
status: done
resolution: completed
priority: medium
epic: EPIC-016
milestone: MS-004
blocked_by: []
blocks: []
relates_to: [TASK-030]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: [6d3c661]
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# STORY-016: Post-M3 performance

## Summary

After M3, measure and reduce the cost of the entity store: stale-handle checks on the hot path, the cost of the phase freeze, and the frame-region reset.

## Acceptance criteria

- [x] Store hot-path costs are measured, and the success tests still pass after optimisation.

## Resolution

No optimisation was taken. The three hot-path costs are measured in TASK-030, in nine interleaved rounds. The vision 6.2 tests are unchanged, and `scripts/check.sh --fast` passed.
