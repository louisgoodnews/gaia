---
id: GAP-033
type: gap
title: "A Wayland window needs a host transport"
status: resolved
resolution: delivered
priority: medium
area: engine
epic: EPIC-003
story: STORY-003
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [EPIC-003, STORY-003, BUG-008]
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/adr/0012-wayland-host-transport.md, docs/adr/0013-wayland-transport-address.md, docs/decisions/DEC-018-wayland-window-needs-a-host-transport.md, docs/decisions/DEC-019-wayland-host-transport.md, docs/decisions/DEC-020-wayland-transport-address.md]
commits: [193e0a2]
pull_requests: []
labels: []
created: 2027-01-02
updated: 2027-01-02
---

# GAP-033: A Wayland window needs a host transport

## Current state

`gaia.theia` is `caps: []`. Generated bindings and hand-written codecs cover part of the Wayland wire. They do not connect to `$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY`. Blood 0.0.24 cannot express a Unix socket, `sendmsg` with file descriptors, or `mmap` through `std.sys.Fs` or `std.sys.Net`.

## Desired state

`gaia.transport` implements the four operations in [ADR 0012](../../../adr/0012-wayland-host-transport.md). `gaia.theia` stays `caps: []` and does not depend on it.

## Notes

[DEC-018](../../../decisions/DEC-018-wayland-window-needs-a-host-transport.md) required the ADR. [DEC-019](../../../decisions/DEC-019-wayland-host-transport.md) and [ADR 0012](../../../adr/0012-wayland-host-transport.md) name the crate and the closed symbol list. `gaia.transport` connects, reads, writes, and closes; it sends one descriptor and closes descriptors it receives; it maps a pool it creates and a read-only keymap. `gaia.theia` stays `caps: []` and does not depend on it. A window is still [STORY-003](../stories/STORY-003-window-and-input.md). This is not [GAP-032](GAP-032-gamepad-reads-need-a-host-service.md).
