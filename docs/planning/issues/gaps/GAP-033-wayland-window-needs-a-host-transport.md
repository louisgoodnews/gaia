---
id: GAP-033
type: gap
title: "A Wayland window needs a host transport"
status: open
resolution: null
priority: medium
area: engine
epic: EPIC-003
story: STORY-003
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [EPIC-003, STORY-003]
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/decisions/DEC-018-wayland-window-needs-a-host-transport.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-02
updated: 2027-01-02
---

# GAP-033: A Wayland window needs a host transport

## Current state

`gaia.theia` is `caps: []`. Generated bindings and hand-written codecs cover part of the Wayland wire. They do not connect to `$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY`. Blood 0.0.24 cannot express a Unix socket, `sendmsg` with file descriptors, or `mmap` through `std.sys.Fs` or `std.sys.Net`.

## Desired state

A host transport, named by an ADR, that connects to the compositor socket, reads and writes the byte stream, passes file descriptors, and maps memory. `gaia.theia` stays free of an unreviewed libc surface. No new ffi binding without that ADR.

## Notes

Recorded in [DEC-018](../../../decisions/DEC-018-wayland-window-needs-a-host-transport.md). This is not [GAP-032](GAP-032-gamepad-reads-need-a-host-service.md). EPIC-003 stays open until a window can open.
