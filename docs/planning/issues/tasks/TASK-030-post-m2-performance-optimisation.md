---
id: TASK-030
type: task
title: "Post-M2 performance optimisation"
status: backlog
resolution: null
priority: medium
story: STORY-016
milestone: MS-004
blocked_by: [EPIC-014]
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
# TASK-030: Post-M2 performance optimisation

## Description

After M2, measure and reduce the cost of the entity store: stale-handle checks on the hot path, the cost of the phase freeze, and the frame-region reset. Keep the vision 6.2 success tests passing.

## Definition of done

- [ ] The store's hot-path cost (handle lookup, freeze, region reset) is measured on the scene, in interleaved runs
- [ ] Each optimisation keeps the vision 6.2 success tests passing
- [ ] Any change in a measured figure is recorded in the vision or the relevant doc
- [ ] The gate passes

## Resolution

## Notes

Follows M2 (Store). Measurements on this container are noisy; compare variants from the same run, and record the machine in any figure.
