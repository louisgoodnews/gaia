---
id: TASK-008
type: task
title: "Decide keyboard keymap parsing"
status: blocked
resolution: null
priority: high
story: STORY-003
milestone: MS-001
blocked_by: [TASK-007]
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
# TASK-008: Decide keyboard keymap parsing

## Description

Decide between a Gaia-owned XKB subset and a libxkbcommon binding. Record the decision in a new ADR and a DEC record, and update the contract section 14. This is an owner decision: present the options to the owner first.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
