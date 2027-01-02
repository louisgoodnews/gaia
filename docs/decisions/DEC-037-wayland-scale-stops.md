# DEC-037: The next Wayland slice does not decode the preferred scale

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-062, 2027-01-02T06:19:50+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that shared-memory format is on main?

## Options

1. **Decode the preferred scale.** Decode `wl_surface.preferred_buffer_scale` as a byte fixture. The opcode is handwritten. The body is one int.
2. **Send the pool pair.** Call `send_bytes_with_descriptor` with the bytes and the descriptor from `pool_send`.
3. **Generate `wl_callback`.** Emit that one interface through `tools/wlgen` and stop. This writes constants only. It does not write a decoder.

## Decision

None of the three. No pull request follows.

## Rationale

AGT-062 showed that `wl_surface.preferred_buffer_scale` is event opcode 2, since version 6, signature `"i"`. The vendored text says that before this event the preferred scale is 1, and that the event is for a scaling-aware client. A newly created surface already has scale 1. The role, the initial commit, the configure, the ack, the format advertisement, and the buffer commit are already byte fixtures. This event does not change that first buffer. `wl_registry.global_remove` and `preferred_buffer_transform` are the same size and do not advance a first map. `xdg_toplevel.close` is empty, and the text says the client may ignore it. Generating `wl_callback` writes constants and no message. `decode_done` already reads that event. The pull request that would advance a window is the pool send. `send_bytes_with_descriptor` still takes a `Connection`, and the only constructor is `connect`, which calls libc `socket` and `connect`. The send would be `sendmsg`. A hermetic test still cannot do that.

## Consequences

- Do not add a `preferred_buffer_scale` decoder. Do not generate `wl_callback` as the next pull request. Do not call `sendmsg`.
- The pool send stays waiting until a hermetic test can call `send_bytes_with_descriptor` without libc `socket`, libc `connect`, and `sendmsg`.
- It does not edit `gaia.theia`, `gaia.transport`, package `gaia`, or the vendored protocol XML. The no-argument path still prints `gaia.core.banner()`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- `set_window_geometry`, `global_remove`, `preferred_buffer_transform`, and `wl_display.error` stay waiting with the pool send.
