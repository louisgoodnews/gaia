# DEC-021: The next Wayland slice encodes the role requests

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-031, 2027-01-02T01:55:07+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that GAP-033 is delivered?

## Options

1. **Encode the role requests.** `wl_registry.bind`, `wl_compositor.create_surface`, `xdg_wm_base.get_xdg_surface`, `xdg_surface.get_toplevel`, and the empty `wl_surface.commit`. Byte fixtures only.
2. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Stop before `wl_shm` and `wl_pointer`.
3. **Encode the map path.** Decode configure, encode `ack_configure`, and encode `create_pool`, `create_buffer`, `attach`, and a buffer commit. Still no live socket in `blood test`.

## Decision

Option 1.

## Rationale

AGT-031 showed that `push_uint` and `push_string` already encode every argument of those five requests. Option 2 writes no request, so it does not bind a compositor or assign a role. Option 3 needs this slice first, plus an integer writer and the pool file descriptor. `wl_shm.format` has 151 entries, and the binding emitter rejects a file over 150 lines, so generating `wl_shm` is not this pull request.

## Consequences

- The next pull request encodes the five requests and tests the bytes. It does not open `wayland-0`.
- It does not edit `crates/transport`, either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating the core interfaces waits until a later pull request replaces the three opcodes that are not generated today.
- The map path waits until these codecs exist.
