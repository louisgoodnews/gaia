---
id: GAP-004
type: gap
title: "The NVIDIA Vulkan run on Arch has not been done"
status: open
resolution: null
priority: medium
area: engine
epic: null
story: null
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [TASK-006, EPIC-002]
duplicate_of: null
references: [docs/vision/VISION.md, https://github.com/louisgoodnews/gaia/issues/7]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---

# GAP-004: The NVIDIA Vulkan run on Arch has not been done

## Current state

Vulkan is tested on Mesa's lavapipe only (TASK-006). EPIC-002's criterion needs the same test on NVIDIA's proprietary driver on Arch.

## Desired state

The smoke test passes on NVIDIA, and the driver version is recorded in TASK-006.

## Notes

Needs the NVIDIA driver installed on an Arch machine; the container has only lavapipe.

## Review follow-up (2027-01-02)

The Vulkan 1.3 code fix is already carried by BUG-005/PR #18; validated Mesa success is not NVIDIA/Arch evidence. Keep open until the same test passes on NVIDIA with validation enabled and the driver/API versions and exact SHA are recorded.
