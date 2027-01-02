---
id: GAP-032
type: gap
title: "Gamepad reads need a host service for evdev and uevent"
status: open
resolution: null
priority: medium
area: engine
epic: null
story: STORY-003
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [TASK-009]
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/adr/0015-gamepad-host-service.md, docs/adr/0016-gamepad-host-symbols.md, docs/decisions/DEC-016-gamepad-bytes-without-a-host-service.md, docs/decisions/DEC-038-gamepad-host-service.md, docs/decisions/DEC-039-gamepad-host-symbols.md, docs/decisions/DEC-040-evdev-refuse-before-libc.md, docs/decisions/DEC-041-evdev-externs-uncalled.md, docs/decisions/DEC-042-evdev-open-missing.md, docs/decisions/DEC-043-evdev-calls-stop.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-032: Gamepad reads need a host service for evdev and uevent

## Current state

`gaia.theia` is `caps: []`. It can parse Linux `input_event` bytes and a kernel or libudev uevent into a pad table. It cannot open `/dev/input` or a netlink socket. `std.sys.Fs` cannot ioctl an evdev node, and `std.sys.Net` is IP only.

## Desired state

A host service that returns `input_event` bytes from a caller-supplied device node, and a source that returns one kobject or libudev uevent at a time. No new ffi binding without an ADR.

## Notes

Recorded in [DEC-016](../../../decisions/DEC-016-gamepad-bytes-without-a-host-service.md). [ADR 0016](../../../adr/0016-gamepad-host-symbols.md) names the later package `gaia.evdev` and the symbols `open`, `read`, `close`, `socket`, and `bind`. [DEC-040](../../../decisions/DEC-040-evdev-refuse-before-libc.md) chooses the first slice: refuse a bad path, an empty read buffer, and a netlink group other than 1 or 2 before any libc call. That slice does not open a device. TASK-009 stays in progress until this service exists. The first slice is the refusal package, and the service still does not open a device. [DEC-041](../../../decisions/DEC-041-evdev-externs-uncalled.md) chooses the next slice: declare the five symbols and call none of them. The declaration slice does not call the symbols and does not open a device. [DEC-042](../../../decisions/DEC-042-evdev-open-missing.md) chooses the next slice: call `open` on a missing path and expect `ENOENT`. That slice does not open `/dev/input`. This slice calls `open` only on `"/no/such/gaia/device"`. [DEC-043](../../../decisions/DEC-043-evdev-calls-stop.md) stops the next call. `read`, `close`, and `bind` need a descriptor this package does not have. `std.sig` names no socket triple that must fail. This record adds no Blood code and does not open `/dev/input`.
