---
id: TASK-010
type: task
title: "Specify the shader IR subset"
status: in-progress
resolution: null
priority: medium
story: STORY-004
milestone: MS-001
blocked_by: []
blocks: [TASK-011]
relates_to: []
duplicate_of: null
references: [docs/adr/0006-gaia-shader-ir-to-spirv.md, docs/engine/CONTRACT.md, docs/engine/shader-ir.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-010: Specify the shader IR subset

## Description

Write the IR's text syntax and the vertex, fragment and compute subset as a specification, with examples.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not closed. The specification at [docs/engine/shader-ir.md](../../../engine/shader-ir.md) pins the text grammar and three shaders (`copy_position`, `write_colour`, `add_one`). The task stays in progress. No Blood package. SPIR-V emission stays TASK-011.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
