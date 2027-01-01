---
id: TASK-011
type: task
title: "Emit and validate SPIR-V"
status: blocked
resolution: null
priority: medium
story: STORY-004
milestone: MS-001
blocked_by: [TASK-010]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0006-gaia-shader-ir-to-spirv.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-011: Emit and validate SPIR-V

## Description

Compile a fullscreen triangle from the IR to SPIR-V, and validate it with Gaia's own validator. The Khronos validator may run in CI only as an external oracle.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
