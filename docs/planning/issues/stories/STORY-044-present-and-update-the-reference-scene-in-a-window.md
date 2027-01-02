---
id: STORY-044
type: story
title: "Present and update the reference scene in a window"
status: backlog
resolution: null
priority: high
epic: EPIC-035
milestone: MS-010
blocked_by: [STORY-003, STORY-042]
blocks: []
relates_to: [EPIC-003, STORY-043]
duplicate_of: null
references: [docs/planning/milestones/MS-010-m10-ui.md, docs/adr/0005-wayland-and-evdev-input.md]
commits: []
pull_requests: []
labels: [ui, render]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-044: Present and update the reference scene in a window

## User story

As a person, I want to see the running reference simulation in a real window and see its displayed frame update when I step it.

## Acceptance criteria

- [ ] Connect the M5 reference raster output to the existing Wayland presentation path without duplicating window or shader work.
- [ ] On a named permitted compositor, present the reference frame and step to a visibly updated frame; test resize/error/close behavior as applicable.
- [ ] Demonstrate that presentation does not alter deterministic per-step hashes, and run tests/full gate with recorded environment.

## Notes

Final acceptance needs the window/input foundation STORY-003 and the raster output STORY-042; offscreen work and adapter tests can proceed independently.

## Resolution

Open.
