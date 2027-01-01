---
id: TASK-006
type: task
title: "Vulkan smoke test with validation in CI"
status: blocked
resolution: null
priority: high
story: STORY-002
milestone: MS-001
blocked_by: [TASK-005]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0004-vulkan-through-owned-bindings.md, docs/adr/0010-runtime-vulkan-loader.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-006: Vulkan smoke test with validation in CI

## Description

Create an instance and device, with validation layers on, on Mesa and NVIDIA's proprietary driver on Arch. Wire the test into the gate and record the driver versions.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
