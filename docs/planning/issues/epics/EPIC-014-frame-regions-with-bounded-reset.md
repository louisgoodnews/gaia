---
id: EPIC-014
type: epic
title: "Frame regions with bounded reset"
status: done
resolution: completed
priority: medium
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [EPIC-013]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-014: Frame regions with bounded reset

## Summary

A frame region holds scratch data and is freed wholesale at the end of the frame (vision 6.2). Its reset time must not depend on how many objects it held. Delivered by STORY-014.

## Acceptance criteria

- [x] A frame region resets in a time that does not depend on how many objects it held (vision 6.2, success test c).
- [x] Reset time is measured at two or more object counts, interleaved, and the result is recorded with its spread.
- [x] Objects in a frame region are not reachable after the reset: a stale reference is refused, not read.
