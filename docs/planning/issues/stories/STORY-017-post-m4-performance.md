---
id: STORY-017
type: story
title: "Post-M4 performance"
status: backlog
resolution: null
priority: medium
epic: EPIC-017
milestone: MS-005
blocked_by: [EPIC-005, EPIC-011]
blocks: []
relates_to: [TASK-031]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# STORY-017: Post-M4 performance

## Summary

After M4, measure and reduce the cost of content-addressed builds: BLAKE3 hashing throughput on asset chunks, the build cache hit path, and the hot-reload path.

## Acceptance criteria

- [ ] Build costs are measured, and the build hashes stay identical after optimisation.
