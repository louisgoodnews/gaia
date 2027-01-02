---
id: EPIC-034
type: epic
title: "Reference rasteriser and neural reference path"
status: backlog
resolution: null
priority: high
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [EPIC-002, EPIC-003, EPIC-004]
duplicate_of: null
references: [docs/planning/milestones/MS-005-m5-render.md, docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [r, e, n, d, e, r]
created: 2027-01-02
updated: 2027-01-02
---

# EPIC-034: Reference rasteriser and neural reference path

## Summary

Deliver the two currently unchecked MS-005 render exit lines. Binding generation, device smoke tests, shader generation and window transport have their own epics and remain independent. Do not equate Vulkan device creation to rendering the reference scene.

## Acceptance criteria

- [ ] The owned reference rasteriser draws the M2 scene through the existing Vulkan/shader path and has reproducible checks for a known scene.
- [ ] One neural pass runs alongside its reference implementation with a measurable comparison and valid fallback; record limits rather than claiming photorealism.
- [ ] Run the complete repository gate and retain hardware-specific checks in EPIC-002/GAP-004.

## Resolution

Open. The two stories carry the already approved MS-005 exits; no new rendering architecture decision is made.
