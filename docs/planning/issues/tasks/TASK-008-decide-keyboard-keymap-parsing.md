---
id: TASK-008
type: task
title: "Decide keyboard keymap parsing"
status: done
resolution: completed
priority: high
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
# TASK-008: Decide keyboard keymap parsing

## Description

Decide between a Gaia-owned XKB subset and a libxkbcommon binding. Record the decision in a new ADR and a DEC record, and update the contract section 14. This is an owner decision: present the options to the owner first.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Decided: a Gaia-owned parser for compiled XKB v1 text, with libxkbcommon as a dev-time oracle only. Recorded in ADR 0008 and DEC-009. GAP-001 is resolved.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
