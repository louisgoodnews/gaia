---
id: TASK-009
type: task
title: "Gamepad input with hot-plug"
status: ready
resolution: null
priority: medium
story: STORY-003
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-009: Gamepad input with hot-plug

## Description

Read gamepads from evdev and handle hot-plug through udev or netlink, without restarting the engine.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
