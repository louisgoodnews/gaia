---
id: TASK-005
type: task
title: "Write the vk.xml binding generator"
status: ready
resolution: null
priority: high
story: STORY-002
milestone: MS-001
blocked_by: []
blocks: [TASK-006]
relates_to: []
duplicate_of: null
references: [docs/adr/0004-vulkan-through-owned-bindings.md, docs/adr/0010-runtime-vulkan-loader.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-005: Write the vk.xml binding generator

## Description

Write a generator in Blood that reads Khronos vk.xml and writes the bindings for the Vulkan subset Gaia uses into crates/prometheus. The generated output is checked in and marked as generated.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
