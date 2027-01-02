# DEC-026: The next Wayland slice encodes the mapping commit

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-040, 2027-01-02T03:13:40+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-025 is on main?

## Options

1. **Encode the mapping commit.** One function emits, in order, `xdg_surface.ack_configure`, `wl_surface.attach` at (0, 0), `wl_surface.damage_buffer`, and `wl_surface.commit`. Reuse the codecs already on main. One fixture of that concatenation. No new opcode.
2. **Encode the ping and pong.** Decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong`. Both are one uint. Use the generated opcodes through `.to_u16()`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-040 showed that the four codecs already exist and nothing emits them as one ordered body. xdg-shell maps a surface only once it has a role, a committed role state, and a committed buffer, and `ack_configure` must come before that buffer commit. Pending damage starts empty, so the commit that can map the surface is the one that also posts `damage_buffer`. Another handwritten opcode would not change that commit. A pong answers an unresponsive client and does not attach, damage, or commit. Generating the core interfaces writes no new message. `wl_shm` still cannot be generated.

## Consequences

- The next pull request adds one function that concatenates those four messages, attaching at (0, 0), and tests the bytes against one hand-written fixture. It does not open `wayland-0`.
- It adds no opcode. The pool file descriptor stays out of the body. It does not encode ping, pong, `wl_surface.damage`, `wl_surface.frame`, or `wl_surface.offset`.
- It does not edit `crates/transport`, either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The ping and pong, and generating the core interfaces, wait. `set_window_geometry` waits, because an unset geometry is already the full surface bounds.
