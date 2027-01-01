---
id: TASK-006
type: task
title: "Vulkan smoke test with validation in CI"
status: in-progress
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

Lavapipe part done; NVIDIA on Arch is still open, so the task stays in progress.

The smoke test (`crates/prometheus/smoke_tests.blood`) creates an instance with `VK_LAYER_KHRONOS_validation` enabled, enumerates the devices, reads the properties, finds a graphics queue family, creates a device with one queue, gets that queue, and destroys the device and the instance. It runs in the gate's `test` and `test-release` steps.

Driver versions, on this container, read from the test output with `blood test crates/prometheus --show-output`:
- Device: `llvmpipe (LLVM 20.1.2, 256 bits)`, the Mesa software driver (lavapipe), from `mesa-vulkan-drivers` 25.2.8.
- Driver version 104865800, which decodes to Mesa 25.2.8.
- API version 4211006, which decodes to Vulkan 1.4.318.
- Vendor 0x10005 (Mesa), device 0.
- Validation layer: `vulkan-validationlayers` 1.3.275.0-1. Headers: `libvulkan-dev` 1.3.275.0-1. The generated bindings are from registry header 372; the struct sizes match the 275 headers.

Validation messages are printed by the layer and are not captured by the test. The test asserts that creation succeeds with the layer enabled, and the run printed no validation errors.

Open for the NVIDIA run: install the NVIDIA driver on Arch, run the same test, and record its driver version. A vendor's ICD may install its own `libvulkan.so.1` or only ICD JSON; this is not yet verified (ADR 0010 lists it as unverified).

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
