# DEC-022: The next Wayland slice encodes the configure serial

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-033, 2027-01-02T02:13:49+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-021 option 1 is on main?

## Options

1. **Encode the configure serial.** Decode `xdg_surface.configure` and encode `xdg_surface.ack_configure` as byte fixtures. Both arguments are one uint. Use the generated opcodes through `.to_u16()`.
2. **Encode the buffer requests.** Add `push_int`. Encode `wl_shm.create_pool` with the file descriptor left out of the body, `wl_shm_pool.create_buffer`, and `wl_surface.attach`, and reuse the existing `wl_surface.commit`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes for bind, `create_surface`, and commit. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-033 showed that `xdg_surface.configure` is event opcode 0 and `xdg_surface.ack_configure` is request opcode 4, each with signature `u`. Those constants already exist. `push_uint` and the uint reader encode them, so this slice adds no writer and no handwritten opcode. The protocol requires `ack_configure` with that serial before the commit that applies the configure, and attaching a buffer to an unconfigured surface is `unconfigured_buffer`. Option 2 needs `push_int`, and the pool file descriptor stays out of band. Option 3 writes no new message. `xdg_toplevel.configure` waits as well: its states array has no reader. `wl_shm` still cannot be generated, because its enums do not fit in one file of at most 150 lines.

## Consequences

- The next pull request decodes `xdg_surface.configure` and encodes `xdg_surface.ack_configure`, and tests both against hand-written bytes. It does not open `wayland-0`.
- It uses `XDG_SURFACE_EVT_CONFIGURE` and `XDG_SURFACE_REQ_ACK_CONFIGURE` through `.to_u16()`. It does not edit generated bindings, `tools/wlgen`, or the vendored protocol XML.
- It does not add `push_int` or an array reader. It does not edit `crates/transport`, either package's `caps` or `ffi`, or call `sendmsg`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The buffer requests wait until a later pull request adds `push_int`. Generating the core interfaces waits until a later pull request replaces the three handwritten opcodes.
