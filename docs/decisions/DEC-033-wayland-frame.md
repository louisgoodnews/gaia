# DEC-033: The next Wayland slice encodes the frame callback

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-054, 2027-01-02T05:10:09+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that sync and done are on main?

## Options

1. **Encode the frame request.** Encode `wl_surface.frame` as a byte fixture. The interface is not generated, so the opcode is handwritten. The completion event is `wl_callback.done`, which `decode_done` already returns.
2. **Send the pool pair.** Call `send_bytes_with_descriptor` with the bytes and the descriptor from `pool_send`.
3. **Generate `wl_surface`.** Emit that one interface through `tools/wlgen` and stop. This writes constants only. It does not write an encoder.

## Decision

Option 1.

## Rationale

AGT-054 showed that `wl_surface.frame` is request opcode 3, signature `"n"`, a typed `new_id` of `wl_callback`. The vendored text says the client uses it to learn when to draw the next frame, that it takes effect on the next `wl_surface.commit`, and that `callback_data` is the current time in milliseconds with an undefined base. That event is the same `wl_callback.done` that `decode_done` already returns, so the pull request is one encoder and no new decoder. The body is one uint, the same shape as `sync`. Handwritten opcodes are already how `attach`, `commit`, `damage_buffer`, and `sync` are encoded. Generating `wl_surface` renders at 115 lines and writes no message. `send_bytes_with_descriptor` still takes a `Connection`, and the only constructor is `connect`, which calls libc `socket` and `connect`. The send would be `sendmsg`. The recorded fact that would swap this is not a project rule: a new opcode may be handwritten while the generator can emit the interface. DEC-032 already recorded that, and this decision does not replace it.

## Consequences

- The next pull request adds public `frame` in `gaia.theia`, in a new file `crates/theia/frame.blood`. The header says it is `wl_surface.frame`, not an evdev frame. It does not edit `tools/wlgen`, the generated bindings, `crates/theia/surface.blood`, `crates/theia/sync.blood`, or `crates/theia/registry.blood`.
- `SURFACE_FRAME` is `u16` 3. The comment says it is not `SURFACE_ATTACH` (1), `SURFACE_COMMIT` (6), or `SURFACE_DAMAGE_BUFFER` (9). `frame` encodes on the caller surface id with that opcode and one uint, the new callback id.
- There is no new decoder. `decode_done` stays the reader for the callback body. The test may call it on a four-byte body and must not add a second decoder.
- The tests are byte fixtures. `frame(4, 6)` is `04 00 00 00 03 00 0c 00 06 00 00 00`. They assert `SURFACE_FRAME` is 3 and is not `SURFACE_ATTACH`, `SURFACE_COMMIT`, or `SURFACE_DAMAGE_BUFFER`. They do not call `sendmsg` and do not open a socket.
- It does not edit `gaia.transport`, package `gaia`'s `caps` or `ffi`, or the vendored protocol XML. `gaia.theia` does not depend on `gaia.transport`. The no-argument path still prints `gaia.core.banner()`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating `wl_surface` and the other core interfaces, `wl_shm`, `wl_pointer`, `delete_id`, `global_remove`, `set_window_geometry`, `get_release`, `connect`, and the `sendmsg` of the pool pair wait.
