---
id: TASK-007
type: task
title: "Generate Wayland bindings"
status: ready
resolution: null
priority: medium
story: STORY-003
milestone: MS-001
blocked_by: []
blocks: [TASK-008]
relates_to: []
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-007: Generate Wayland bindings

## Description

Generate client bindings for xdg-shell, relative-pointer, pointer-constraints and the keyboard and seat protocols, from the wayland-protocols XML, into crates/theia.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
