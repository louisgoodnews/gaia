---
id: TASK-005
type: task
title: "Write the vk.xml binding generator"
status: done
resolution: completed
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

Delivered: `tools/vkgen`, a generator written in Blood. It reads the vendored Khronos `vk.xml` (`crates/prometheus/spec/vk.xml`, header 372) and writes `crates/prometheus/vk_enums.blood`, `vk_structs.blood` and `vk_calls.blood`. Those files are marked as generated, and the gate's `vk` step fails when they are stale. The runtime loader (`loader.blood`) opens `libvulkan.so.1` with dlopen, resolves `vkGetInstanceProcAddr` with dlsym, and resolves everything else through it (ADR 0010). Tests: eight generator tests (parsing, C layouts, emitted text, refusals) and two integration tests against the installed loader. On this container's Mesa lavapipe driver, the loader reports API 1.3 and an instance is created and destroyed.

Limits, for TASK-006: the subset is five commands and three structs (instance and physical-device enumeration, queue-family properties). Device creation is not in it. A device-count query cannot yet pass an absent array: a Blood local holding `.None` cannot be passed as `mut`, so the test uses a zero-length slice, which the loader answers with VK_INCOMPLETE. A pointer is a 64-bit address, not a typed pointer. Struct layout is computed from vk.xml and checked against gcc's sizes for the three structs.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
