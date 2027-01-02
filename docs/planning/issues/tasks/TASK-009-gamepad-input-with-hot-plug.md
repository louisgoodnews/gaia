---
id: TASK-009
type: task
title: "Gamepad input with hot-plug"
status: in-progress
resolution: null
priority: medium
story: STORY-003
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/adr/0015-gamepad-host-service.md, docs/adr/0016-gamepad-host-symbols.md, docs/engine/CONTRACT.md, docs/decisions/DEC-016-gamepad-bytes-without-a-host-service.md, docs/decisions/DEC-038-gamepad-host-service.md, docs/decisions/DEC-039-gamepad-host-symbols.md, docs/decisions/DEC-040-evdev-refuse-before-libc.md, docs/decisions/DEC-041-evdev-externs-uncalled.md, docs/decisions/DEC-042-evdev-open-missing.md, docs/decisions/DEC-043-evdev-calls-stop.md, docs/planning/issues/gaps/GAP-032-gamepad-reads-need-a-host-service.md]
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

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Not closed. `crates/theia` parses Linux x86-64 evdev `input_event` bytes into gamepad frames, and parses a kernel kobject uevent or a libudev monitor message into a slot table that adds and removes pads without restarting. Tests feed those bytes. The gate has not been run.

The package does not open `/dev/input` or a netlink socket. `gaia.theia` has `caps: []`. Accepted in [DEC-016](../../../decisions/DEC-016-gamepad-bytes-without-a-host-service.md): the parsers land, and [GAP-032](../gaps/GAP-032-gamepad-reads-need-a-host-service.md) tracks the host service that can read a real pad.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

`read_events` and `frames_of` are the evdev half. `parse_uevent` and `PadTable.apply_sequence` are the hot-plug half. A pad is an input event node (`input/eventN` or `/dev/input/eventN`) with `ID_INPUT_JOYSTICK=1` or with bit `BTN_GAMEPAD` set in the kernel `KEY=` bitmap. Joydev `input/jsN` nodes are ignored. Keymap parsing stays out of scope (TASK-008). No Wayland display is opened, and the generated bindings are unchanged.

[ADR 0016](../../../adr/0016-gamepad-host-symbols.md) names the later host package `gaia.evdev` and the symbols `open`, `read`, `close`, `socket`, and `bind`. [DEC-040](../../../decisions/DEC-040-evdev-refuse-before-libc.md) chooses the first slice: refuse a bad path, an empty read buffer, and a netlink group other than 1 or 2 before any libc call. That slice does not open a device. [DEC-043](../../../decisions/DEC-043-evdev-calls-stop.md) stops the next call. `read`, `close`, and `bind` need a descriptor this package does not have. `std.sig` names no socket triple that must fail. This record adds no Blood code and does not open `/dev/input`.
