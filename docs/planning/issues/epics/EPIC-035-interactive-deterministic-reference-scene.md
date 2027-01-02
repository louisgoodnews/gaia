---
id: EPIC-035
type: epic
title: "Interactive deterministic reference scene"
status: backlog
resolution: null
priority: high
milestone: MS-010
blocked_by: []
blocks: []
relates_to: [EPIC-003, EPIC-034, MS-005]
duplicate_of: null
references: [docs/planning/milestones/MS-010-m10-ui.md, docs/adr/0005-wayland-and-evdev-input.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: [ui, replay]
created: 2027-01-02
updated: 2027-01-02
---

# EPIC-035: Interactive deterministic reference scene

## Summary

Expose the existing simulation as a minimal product surface: a person sees a running reference scene, drives it using window input, and can replay its exact inputs without a window. This maps directly to MS-010; Wayland creation, evdev gamepad support and the rasteriser remain M5 concerns. No editor, widgets, themes, text entry or additional UI framework.

## Acceptance criteria

- [ ] Present a reference frame in a window and update it on a simulation step.
- [ ] Capture pointer and keyboard events as recorded simulation inputs, replay them headlessly, and compare per-step hashes.
- [ ] Restrict display, file and clock access to declared adapter boundaries, with negative system tests; name the tested compositor and run the full gate.

## Resolution

Open. Child stories implement the existing exit criteria, not a milestone sequence.
