---
id: STORY-014
type: story
title: "Frame regions"
status: backlog
resolution: null
epic: EPIC-014
priority: medium
milestone: MS-003
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: []
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-014: Frame regions

## Summary

The frame region and its bounded reset: scratch storage freed wholesale at frame end, with a reset time independent of object count and stale references refused after reset.

## Acceptance criteria

- [ ] A frame region resets in a time independent of its object count, measured at two or more counts.
- [ ] A reference into a frame region is refused after its reset.
- [ ] The reset time and its spread are recorded.
