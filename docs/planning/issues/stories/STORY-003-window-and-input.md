---
id: STORY-003
type: story
title: "Window and input"
status: in-progress
resolution: null
priority: medium
epic: EPIC-003
milestone: MS-001
blocked_by: []
blocks: [STORY-044, STORY-045]
relates_to: []
duplicate_of: null
references: [docs/adr/0012-wayland-host-transport.md, docs/adr/0013-wayland-transport-address.md, docs/adr/0014-app-transport-allow-ffi.md, docs/decisions/DEC-018-wayland-window-needs-a-host-transport.md, docs/decisions/DEC-019-wayland-host-transport.md, docs/decisions/DEC-020-wayland-transport-address.md, docs/decisions/DEC-021-wayland-role-codecs.md, docs/decisions/DEC-022-wayland-configure-serial.md, docs/decisions/DEC-023-wayland-buffer-requests.md, docs/decisions/DEC-024-wayland-toplevel-configure.md, docs/decisions/DEC-025-wayland-damage-buffer.md, docs/decisions/DEC-026-wayland-mapping-commit.md, docs/decisions/DEC-027-wayland-pool-descriptor.md, docs/decisions/DEC-028-wayland-pool-fd-getter.md, docs/decisions/DEC-029-wayland-app-allow-ffi.md, docs/decisions/DEC-030-wayland-pool-send.md, docs/decisions/DEC-031-wayland-ping-pong.md, docs/decisions/DEC-032-wayland-sync.md, docs/decisions/DEC-033-wayland-frame.md, docs/decisions/DEC-034-wayland-buffer-release.md, docs/decisions/DEC-035-wayland-delete-id.md, docs/decisions/DEC-036-wayland-shm-format.md, docs/decisions/DEC-037-wayland-scale-stops.md, docs/decisions/DEC-038-gamepad-host-service.md, docs/adr/0015-gamepad-host-service.md, docs/decisions/DEC-039-gamepad-host-symbols.md, docs/adr/0016-gamepad-host-symbols.md, docs/decisions/DEC-040-evdev-refuse-before-libc.md, docs/decisions/DEC-041-evdev-externs-uncalled.md, docs/decisions/DEC-042-evdev-open-missing.md, docs/decisions/DEC-043-evdev-calls-stop.md, docs/planning/issues/gaps/GAP-033-wayland-window-needs-a-host-transport.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# STORY-003: Window and input

## Summary

Wayland client, keymap decision, gamepads.

## Acceptance criteria

- [ ] The epic's acceptance criteria for this part are met.

## Progress

Done in `crates/theia` (package `gaia.theia`, no caps, no FFI). The pure-Blood layer only: it reads and writes bytes and
opens no socket or device.

- Wayland wire header (`lib.blood`): read with size and opcode checks.
- Message encoder and argument writers (`wire_write.blood`): `uint`, `int`, `string`, and the request `wl_display.get_registry`
  (`registry.blood`).
- Role requests (`registry.blood`, `surface.blood`): `wl_registry.bind`, `wl_compositor.create_surface`,
  `xdg_wm_base.get_xdg_surface`, `xdg_surface.get_toplevel`, and the empty `wl_surface.commit`. They are byte fixtures.
  A window is not opened.
- Configure serial (`surface.blood`): `xdg_surface.configure` is decoded and `xdg_surface.ack_configure` is encoded.
  They are byte fixtures. A window is not opened.
- Buffer requests (`buffer.blood`): `wl_shm.create_pool`, `wl_shm_pool.create_buffer`, and `wl_surface.attach`. The
  pool file descriptor stays out of the body. They are byte fixtures. A window is not opened.
- Toplevel configure (`wire_read.blood`, `toplevel.blood`): an array reader and the `xdg_toplevel.configure` decoder.
  The tests are hand-written bodies, including a zero dimension and an empty state array. This is a byte fixture. A
  window is not opened.
- Damage buffer (`surface.blood`): `wl_surface.damage_buffer` is four ints. This request is a byte fixture and a
  window is not opened. `wl_surface.damage` is not encoded.
- Mapping commit (`map_commit.blood`): `xdg_surface.ack_configure`, `wl_surface.attach` at (0, 0),
  `wl_surface.damage_buffer`, and `wl_surface.commit` are emitted in that order. This ordered commit is a byte
  fixture and a window is not opened.
- Ping and pong (`ping.blood`): `xdg_wm_base.ping` is decoded and `xdg_wm_base.pong` is encoded as byte fixtures.
  The tests do not call `sendmsg`. A window is not opened.
- Sync and done (`sync.blood`): `wl_display.sync` is encoded and `wl_callback.done` is decoded as byte fixtures.
  The opcodes are handwritten. The tests do not call `sendmsg`. A window is not opened.
- Frame (`frame.blood`): `wl_surface.frame` is encoded as a byte fixture. The opcode is handwritten.
  The completion event is `wl_callback.done`, which is already decoded. The tests do not call `sendmsg`.
  A window is not opened.
- Buffer release (`buffer_release.blood`): `wl_buffer.release` is decoded as a byte fixture.
  The opcode is handwritten. The body is empty. The tests do not call `sendmsg`.
  A window is not opened.
- Delete id (`delete_id.blood`): `wl_display.delete_id` is decoded as a byte fixture.
  The opcode is handwritten. The body is one uint. The tests do not call `sendmsg`.
  A window is not opened.
- Shared-memory format (`shm_format.blood`): `wl_shm.format` is decoded as a byte fixture.
  The opcode is handwritten. The body is one uint. The tests do not call `sendmsg`.
  A window is not opened.
- Argument readers (`wire_read.blood`) and the `wl_registry.global` decoder (`registry.blood`).
- `zwp_relative_pointer_v1.relative_motion` decoder and fixed-point conversion (`pointer.blood`).
- evdev `input_event` decoder, key states, stream decoder (`evdev.blood`, `evdev_stream.blood`).
- Gamepad key-bitmap check for BTN_SOUTH (`gamepad.blood`).

`gaia.transport` can send the pool bytes with the descriptor (`send_rights.blood`). The test does not call `sendmsg`.
A window is not opened. `pool_fd` returns the descriptor and does not close it. The app depends on `gaia.transport`
with `allow_ffi: true` and gains no `ffi` block. An app test holds that int beside the `create_pool` bytes. The
test does not call `sendmsg`. A window is not opened. `pool_send` holds the `create_pool` bytes and the
descriptor as separate fields. An empty payload is refused before any host call. The test does not call
`sendmsg`. A window is not opened.

## Evidence

- `BLOOD_NO_VERDICT_CACHE=1 blood test crates/theia`: 20 of 20 pass. Fixtures are byte sequences written out by hand
  from the wire format and the kernel's 64-bit `input_event` layout. They were not recorded from a live compositor or
  device.
- `blood lint crates/theia`: 0 findings. Every file is at most 150 lines.

## Criteria not met

The epic's criterion is not met. Each part below is listed with the reason.

- A window opens under Wayland: not done. [GAP-033](../gaps/GAP-033-wayland-window-needs-a-host-transport.md) is resolved:
  `gaia.transport` connects, passes one descriptor, and maps a pool and a read-only keymap. The five role requests are
  encoded as byte fixtures. `xdg_surface.configure` and `xdg_surface.ack_configure` are byte fixtures too.
  `wl_shm.create_pool`, `wl_shm_pool.create_buffer`, and `wl_surface.attach` are byte fixtures as well, and the pool
  file descriptor stays out of the body. `xdg_toplevel.configure` is decoded as a byte fixture, including a zero
  dimension and an empty state array. `wl_surface.damage_buffer` is a byte fixture. `wl_surface.damage` is not
  encoded. The ordered commit of `xdg_surface.ack_configure`, `wl_surface.attach` at (0, 0),
  `wl_surface.damage_buffer`, and `wl_surface.commit` is a byte fixture. The transport can send the pool bytes
  with the descriptor. The test does not call `sendmsg`. A window is not opened. `pool_fd` returns the
  descriptor and does not close it. The app depends on `gaia.transport` with `allow_ffi: true` and gains no
  `ffi` block. An app test holds that int beside the `create_pool` bytes. The test does not call `sendmsg`.
  A window is not opened. `pool_send` holds the `create_pool` bytes and the descriptor as separate fields.
  An empty payload is refused before any host call. The test does not call `sendmsg`. A window is not opened.
  `xdg_wm_base.ping` is decoded and `xdg_wm_base.pong` is encoded as byte fixtures. The tests do not call
  `sendmsg`. A window is not opened. `wl_display.sync` is encoded and `wl_callback.done` is decoded as byte
  fixtures. The opcodes are handwritten. The tests do not call `sendmsg`. A window is not opened.
  `wl_surface.frame` is encoded as a byte fixture. The opcode is handwritten. The completion event is
  `wl_callback.done`, which is already decoded. The tests do not call `sendmsg`. A window is not opened.
  `wl_buffer.release` is decoded as a byte fixture. The opcode is handwritten. The body is empty. The
  tests do not call `sendmsg`. A window is not opened.
  `wl_display.delete_id` is decoded as a byte fixture. The opcode is handwritten. The body is one uint.
  The tests do not call `sendmsg`. A window is not opened.
  `wl_shm.format` is decoded as a byte fixture. The opcode is handwritten. The body is one uint.
  The tests do not call `sendmsg`. A window is not opened.
  TASK-007's bindings do not include `wl_compositor` or `wl_surface`. A Wayland compositor is present on
  this machine.
- Relative mouse motion works when pointer-locked: not done. The decoder for `relative_motion` is tested from bytes
  only. The `wp_pointer_constraints` and `wp_relative_pointer` requests need a live compositor and the socket above.
- A gamepad hot-plugs: not done. Reading `/dev/input` and the EVIOCGBIT bitmap need FFI (ioctl). Hot-plug needs udev or
  netlink, which also need FFI. No input device exists here. The capability check is in place; the hot-plug source is not.
- Keyboard keymap (TASK-008 decided on an owned XKB v1 parser): the parser is not written, so keyboard text input is not
  implemented.

Not run here: a live window, pointer lock, gamepad hot-plug, and any `wl_keyboard` keymap.
