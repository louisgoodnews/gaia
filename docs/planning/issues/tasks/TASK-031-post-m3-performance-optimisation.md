---
id: TASK-031
type: task
title: "Post-M3 performance optimisation"
status: backlog
resolution: null
priority: medium
story: STORY-017
milestone: MS-005
blocked_by: [EPIC-005, EPIC-011]
blocks: []
relates_to: [TASK-029]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-031: Post-M3 performance optimisation

## Description

After M3, measure and reduce the cost of content-addressed builds: BLAKE3 hashing throughput on asset chunks, the build cache hit path, and the hot-reload path. Keep the build hashes identical across runs and machines.

## Definition of done

- [ ] Build and hash throughput are measured on a representative asset set, in interleaved runs
- [ ] Each optimisation keeps the build hashes identical
- [ ] The reproducibility gate (EPIC-011) still passes
- [ ] The gate passes

## Resolution

## Notes

Follows M3 (Build). Measurements on this container are noisy; compare variants from the same run, and record the machine in any figure.
