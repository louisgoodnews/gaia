# DEC-032: The next Wayland slice encodes the registry roundtrip

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-052, 2027-01-02T04:49:55+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that ping and pong are on main?

## Options

1. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.
2. **Encode the registry roundtrip.** Encode `wl_display.sync` and decode `wl_callback.done` as byte fixtures. The interfaces are not generated, so the opcodes are handwritten.
3. **Send the pool pair.** Call `send_bytes_with_descriptor` with the bytes and the descriptor from `pool_send`.

## Decision

Option 2.

## Rationale

AGT-052 showed that `get_registry` is already encoded and that the vendored `wl_registry` text says the client uses `wl_display.sync` to mark the end of the initial global burst. `wl_callback.done` is the event that completes that barrier. Neither is encoded. `sync` is the first request of `wl_display`, opcode 0, signature `"n"`, a typed `new_id` of `wl_callback`, so the body is one uint. `done` is the only event of `wl_callback`, opcode 0, signature `"u"`. Those interfaces are not generated. Handwritten opcodes are already how `get_registry`, `attach`, `commit`, and `damage_buffer` are encoded. Generating the five core interfaces writes no new message. `send_bytes_with_descriptor` still takes a `Connection`, and the only constructor is `connect`, which calls libc `socket` and `connect`. The send would be `sendmsg`. The recorded fact that would swap this is not a project rule: a new opcode may be handwritten while the generator can emit the interface. That is the pattern already on main.

## Consequences

- The next pull request adds public `sync` and `decode_done` in `gaia.theia`, in a new file. It does not edit `tools/wlgen`, the generated bindings, or `crates/theia/registry.blood`.
- `DISPLAY_SYNC` is `u16` 0. The comment says it is not `DISPLAY_GET_REGISTRY`, which is 1. `sync` encodes on `DISPLAY_ID` with that opcode and one uint, the new callback id. It is the same shape as `get_registry` with opcode 0.
- `CALLBACK_DONE` is `u16` 0. The comment says it is the only event of `wl_callback`. `decode_done` reads one uint from the event body, the same shape as `decode_ping`. It returns `None` when the body is not exactly four bytes. The uint is returned even though a sync callback's data is undefined.
- The tests are byte fixtures. `sync(3)` is `01 00 00 00 00 00 0c 00 03 00 00 00`. Body `09 00 00 00` decodes to 9. A 3-byte body and an 8-byte body are refused. The tests assert `DISPLAY_SYNC` is 0 and is not `DISPLAY_GET_REGISTRY`. They do not call `sendmsg` and do not open a socket.
- It does not edit `gaia.transport`, package `gaia`'s `caps` or `ffi`, or the vendored protocol XML. `gaia.theia` does not depend on `gaia.transport`. The no-argument path still prints `gaia.core.banner()`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating the core interfaces, `wl_shm`, `wl_pointer`, `delete_id`, `global_remove`, `set_window_geometry`, `connect`, and the `sendmsg` of the pool pair wait.
