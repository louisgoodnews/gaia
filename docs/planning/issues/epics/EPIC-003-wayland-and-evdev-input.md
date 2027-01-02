---
id: EPIC-003
type: epic
title: "Wayland and evdev input"
status: ready
resolution: null
priority: medium
milestone: MS-005
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/adr/0012-wayland-host-transport.md, docs/adr/0013-wayland-transport-address.md, docs/adr/0014-app-transport-allow-ffi.md, docs/decisions/DEC-018-wayland-window-needs-a-host-transport.md, docs/decisions/DEC-019-wayland-host-transport.md, docs/decisions/DEC-020-wayland-transport-address.md, docs/decisions/DEC-021-wayland-role-codecs.md, docs/decisions/DEC-022-wayland-configure-serial.md, docs/decisions/DEC-023-wayland-buffer-requests.md, docs/decisions/DEC-024-wayland-toplevel-configure.md, docs/decisions/DEC-025-wayland-damage-buffer.md, docs/decisions/DEC-026-wayland-mapping-commit.md, docs/decisions/DEC-027-wayland-pool-descriptor.md, docs/decisions/DEC-028-wayland-pool-fd-getter.md, docs/decisions/DEC-029-wayland-app-allow-ffi.md, docs/decisions/DEC-030-wayland-pool-send.md, docs/decisions/DEC-031-wayland-ping-pong.md, docs/decisions/DEC-032-wayland-sync.md, docs/decisions/DEC-033-wayland-frame.md, docs/decisions/DEC-034-wayland-buffer-release.md, docs/decisions/DEC-035-wayland-delete-id.md, docs/decisions/DEC-036-wayland-shm-format.md, docs/decisions/DEC-037-wayland-scale-stops.md, docs/planning/issues/gaps/GAP-033-wayland-window-needs-a-host-transport.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# EPIC-003: Wayland and evdev input

## Summary

Gaia opens a Wayland window and reads keyboard, pointer and gamepad input without an external library.

## Acceptance criteria

- [ ] A window opens under Wayland, relative mouse motion works when pointer-locked, and a gamepad hot-plugs.
