---
id: TASK-011
type: task
title: "Emit and validate SPIR-V"
status: done
resolution: completed
priority: medium
story: STORY-004
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0006-gaia-shader-ir-to-spirv.md, docs/engine/CONTRACT.md]
commits: [a41ecd9]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# TASK-011: Emit and validate SPIR-V

## Description

Compile a fullscreen triangle from the IR to SPIR-V, and validate it with Gaia's own validator. The Khronos validator may run in CI only as an external oracle.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `gaia.shader` lexes, parses, checks, and emits SPIR-V for the IR subset. Gaia's validator accepts the fullscreen triangle, and `spirv-val` is the external oracle named by this task. It is not a gate step. STORY-004 records the 143-word module and the shader package tests. The stages have not been executed on a GPU.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
