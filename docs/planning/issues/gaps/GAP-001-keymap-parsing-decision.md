---
id: GAP-001
type: gap
title: "Decide keyboard keymap parsing (XKB)"
status: resolved
resolution: delivered
priority: high
area: docs
epic: null
story: null
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [TASK-008]
duplicate_of: null
references: [docs/adr/0008-owned-xkb-v1-keymap-parser.md, docs/decisions/DEC-009-owned-xkb-v1-keymap-parser.md, docs/adr/0005-wayland-and-evdev-input.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-001: Decide keyboard keymap parsing (XKB)

## Current state

Keyboard keymaps arrive from the Wayland compositor as XKB text. Gaia has no decision on how to parse it: a Gaia-owned XKB subset, or a `libxkbcommon` binding as a named system interface.

## Desired state

Until the owner decides, keyboard text input is not implemented (contract section 6, rule 3). ADR 0005 names the question and TASK-008 owns the decision.

## Notes

A decision recorded in a new ADR and DEC record, with the contract's open-decisions table updated. The decision is the owner's; agents present the options and do not choose.
