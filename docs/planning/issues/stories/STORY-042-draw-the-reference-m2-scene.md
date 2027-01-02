---
id: STORY-042
type: story
title: "Draw the reference M2 scene"
status: backlog
resolution: null
priority: high
epic: EPIC-034
milestone: MS-005
blocked_by: []
blocks: [STORY-043, STORY-044]
relates_to: [EPIC-002, EPIC-004, STORY-002, STORY-004, GAP-004]
duplicate_of: null
references: [docs/planning/milestones/MS-005-m5-render.md, docs/engine/CONTRACT.md, docs/engine/shader-ir.md]
commits: []
pull_requests: []
labels: [render, vulkan]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-042: Draw the reference M2 scene

## User story

As an engine user, I want the existing reference simulation drawn from its scene state so a real rendered frame proves the reference rendering path.

## Acceptance criteria

- [ ] Build a minimal reference rasteriser for the M2 scene using Gaia's owned bindings and shader path; render a known scene even in a permitted headless/software Vulkan environment.
- [ ] Render successive simulation states, compare stable fixture output using documented tolerances appropriate to the driver, handle resource errors and preserve deterministic simulation hashes.
- [ ] Record Vulkan/driver/validation evidence and run regression tests and the full gate. No claim of NVIDIA validation until GAP-004 passes.

## Notes

May be implemented offscreen before window integration. Hardware verification and Wayland remain separate.

## Resolution

Open.
