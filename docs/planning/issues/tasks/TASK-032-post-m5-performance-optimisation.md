---
id: TASK-032
type: task
title: "Post-M5 performance optimisation"
status: backlog
resolution: null
priority: medium
story: STORY-018
milestone: MS-006
blocked_by: [EPIC-002, EPIC-003, EPIC-004]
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
# TASK-032: Post-M5 performance optimisation

## Description

After M5, measure and reduce the frame cost of the reference rasteriser and of the neural pass, against their frame-time budget. The reference path must stay the correctness check for the neural pass.

## Definition of done

- [ ] The rasteriser and the neural pass are measured against the frame-time budget, in interleaved runs
- [ ] Each optimisation keeps the neural pass matched to its reference path
- [ ] The gate passes

## Resolution

## Notes

Follows M5 (Render). Measurements on this container are noisy; compare variants from the same run, and record the machine in any figure.
