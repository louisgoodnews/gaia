---
id: GAP-013
type: gap
title: "Which GPU abstraction does the first render target use?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [EPIC-002]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-013: Which GPU abstraction does the first render target use?

## Current state

Vision section 10, question 4: gaia.prometheus could wrap an existing abstraction or define its own. ADR 0004 chose owned bindings, which leaves this open.

## Desired state

A decision on whether gaia.prometheus wraps a GPU abstraction or defines its own.

## Notes

Relevant when the render milestone starts.

## Decision

Accepted by the project owner, without review, on the research recommendation in [docs/engine/RECOMMENDATIONS-DESIGN.md](../../../engine/RECOMMENDATIONS-DESIGN.md): Define a thin Vulkan-specific layer in gaia.prometheus, with a Vulkan layer and a reference layer. Do not wrap wgpu-native or adopt Blood's pkg/gpu.
