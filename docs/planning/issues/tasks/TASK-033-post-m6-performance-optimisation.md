---
id: TASK-033
type: task
title: "Post-M6 performance optimisation"
status: backlog
resolution: null
priority: medium
story: STORY-019
milestone: MS-007
blocked_by: []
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
# TASK-033: Post-M6 performance optimisation

## Description

After M6, measure and reduce the cost of rollback: the re-simulation per step, the incremental Merkle root (vision 6.3), and desync detection through the Merkle roots. M6 has no epics in the planning yet, so this task has no epic block to wait on.

## Definition of done

- [ ] Rollback re-simulation and Merkle-root costs are measured, in interleaved runs
- [ ] Each optimisation keeps desync detection correct
- [ ] The gate passes

## Resolution

## Notes

Follows M6 (Network). Measurements on this container are noisy; compare variants from the same run, and record the machine in any figure.
