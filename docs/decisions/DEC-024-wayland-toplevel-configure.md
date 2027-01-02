# DEC-024: The next Wayland slice decodes the toplevel configure

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-036, 2027-01-02T02:41:02+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-023 is on main?

## Options

1. **Decode the toplevel configure.** Add an array reader and decode the body of `xdg_toplevel.configure`: int width, int height, and an array of state uints. Use the generated opcode. Byte fixtures only.
2. **Encode `wl_surface.damage_buffer`.** Opcode 9, four ints, reusing `push_int` and the existing commit. Do not encode `wl_surface.damage`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes for bind, `create_surface`, commit, and attach. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-036 showed that `xdg_toplevel.configure` is event opcode 0, signature `iia`, and `XDG_TOPLEVEL_EVT_CONFIGURE` is already generated. The role event arrives before `xdg_surface.configure`, which ends the sequence, and the client needs that size and those states before the buffer commit the existing codecs can encode. A zero width or height means the client chooses the dimension. The array length counts bytes and may be zero. `read_int` exists and an array reader does not, so the reader and the decoder land together. Option 2 is a later repaint hint and would add another handwritten `wl_surface` opcode. Option 3 writes no new message. `wl_shm` still cannot be generated.

## Consequences

- The next pull request adds the array reader and decodes `xdg_toplevel.configure`. Tests use hand-written bodies: one with a zero dimension and an empty state array, one with at least one state, and one that is refused. It does not open `wayland-0`.
- The opcode stays `XDG_TOPLEVEL_EVT_CONFIGURE`. The pull request does not hardcode it and does not edit the generated file. Where a `u16` is required, the call is `.to_u16()`.
- The array reader takes a length in bytes, then those bytes, then padding to four. A length of zero is an empty array. A state array whose length is not a multiple of four, or a body with bytes left over, is refused. Values are little-endian, as every other integer in `gaia.theia` is.
- It does not encode `damage` or `damage_buffer`, pass the pool file descriptor, or edit `crates/transport`, either package's `caps` or `ffi`, `tools/wlgen`, or the vendored protocol XML.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- `wl_surface.damage_buffer` and generating the core interfaces wait.
