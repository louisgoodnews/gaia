---
id: TASK-010
type: task
title: "Specify the shader IR subset"
status: done
resolution: completed
priority: medium
story: STORY-004
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0006-gaia-shader-ir-to-spirv.md, docs/engine/CONTRACT.md, docs/engine/shader-ir.md]
commits: [97bbf7e]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# TASK-010: Specify the shader IR subset

## Description

Write the IR's text syntax and the vertex, fragment and compute subset as a specification, with examples.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. [docs/engine/shader-ir.md](../../../engine/shader-ir.md) pins the text grammar and the vertex, fragment, and compute subset, with `copy_position`, `write_colour`, and `add_one`. Mesh-shader syntax stays deferred. The compiler tests that lock this grammar are TASK-011.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
