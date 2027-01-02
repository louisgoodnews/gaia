# DEC-025: The next Wayland slice encodes damage_buffer

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-038, 2027-01-02T03:00:14+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-024 is on main?

## Options

1. **Encode `wl_surface.damage_buffer`.** Opcode 9, four ints, using `push_int`. Do not encode `wl_surface.damage`. One byte fixture.
2. **Encode the ping and pong.** Decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong`. Both are one uint. Use the generated opcodes through `.to_u16()`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-038 showed that `wl_surface.damage_buffer` is request opcode 9, since version 4, with four ints: x, y, width, and height. Pending damage starts empty. `wl_surface.commit` assigns that pending damage as the current damage, and the vendored protocol tells new clients to post `damage_buffer` rather than `wl_surface.damage`. The configure size and states are already decoded, and ack, the pool and buffer requests, attach, and commit are already encoded. A commit with empty pending damage does not name a region to repaint. A pong answers an unresponsive client and does not commit a buffer. Generating the core interfaces writes no new message. `wl_surface` is not generated, so opcode 9 stays handwritten. `wl_shm` still cannot be generated.

## Consequences

- The next pull request encodes `wl_surface.damage_buffer` and tests the whole message against a hand-written byte fixture. It does not open `wayland-0`.
- It does not encode `wl_surface.damage`. It does not edit `crates/transport`, either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The ping and pong, and generating the core interfaces, wait. `set_window_geometry` waits, because an unset geometry is already the full surface bounds.
