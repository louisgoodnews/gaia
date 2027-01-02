---
id: BUG-005
type: bug
title: "Verify the minimum Vulkan API version"
status: fixed
resolution: fixed
severity: major
priority: medium
story: null
task: TASK-006
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [GAP-004]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/7, crates/prometheus/smoke_tests.blood, docs/engine/CONTRACT.md]
commits: [28d6f0fe18386a6982731e4e208f880bd3fe1b37]
pull_requests: [https://github.com/louisgoodnews/gaia/pull/18]
labels: []
created: 2027-01-01
updated: 2027-01-02
---

# BUG-005: Verify the minimum Vulkan API version

## Observed behaviour

The validated Vulkan smoke test can create a legacy instance without explicitly requesting 1.3 or testing the physical device API version.

## Expected behaviour

Require standard Vulkan 1.3 or later on the loader and the physical device; request 1.3 during instance creation.

## Steps to reproduce

Inspect the instance creation info and the device properties in smoke_tests.blood.

## Environment

Blood 0.0.24; Linux x86_64; hardware NVIDIA/Arch validation remains GAP-004.

## Root cause

VkApplicationInfo was not generated and the device version was only printed.

## Resolution

Delivered in pull request 18, squash 28d6f0fe18386a6982731e4e208f880bd3fe1b37. The smoke test reads the loader version and refuses a version below Vulkan 1.3. Instance creation requests `VK_API_VERSION_1_3` through the generated `VkApplicationInfo`. The physical device API version is checked the same way. NVIDIA on Arch stays [GAP-004](../gaps/GAP-004-the-nvidia-vulkan-run-on-arch-has-not-been-done.md).
