---
id: TASK-026
type: task
title: "Optimise the fixed-point scene step against the M0 baseline"
status: ready
priority: medium
story: STORY-007
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [TASK-017]
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-026: Optimise the fixed-point scene step against the M0 baseline

## Description

The M0 baseline (TASK-017) measured the fixed-point scene step at about 7 700 ns a frame, against about 4 000 ns for the raw `i64` variant and about 4 800 ns for the Rust `i128` rival, on this container. Find where the fixed-point step spends its extra time, likely the per-entity `try`/`catch` and the checked arithmetic, and reduce it without changing the results or the overflow behaviour.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] Results match the raw and fixed variants exactly, and overflow still traps
- [ ] The zero-allocation budget test still passes
- [ ] Before and after timings recorded in vision section 3.1, with the machine
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

## Notes

The container is not pinned, so compare variants measured in the same run, not against earlier absolute numbers.
