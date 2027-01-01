---
id: TASK-017
type: task
title: "Measure the Blood baseline on one scene"
status: done
resolution: completed
priority: high
story: STORY-007
milestone: MS-001
blocked_by: [TASK-016]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-017: Measure the Blood baseline on one scene

## Description

Write one small scene in Blood and measure frame time and allocation on the reference machine. Record the measurement and the machine in the vision.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered: `crates/core/scene.blood` (fixed-point and raw scene), `crates/core/scene_bench.blood` (two benchmarks and a zero-allocation budget test). The measurement and the machine are recorded in vision section 3.1. Fixed point is about 7 700 ns a frame against about 4 000 ns for raw `i64` on this container, and about 1.6 times the Rust `i128` rival. The reference machine is this container, which is not pinned, so the result is a baseline for comparing variants, not a reference for absolute speed.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
