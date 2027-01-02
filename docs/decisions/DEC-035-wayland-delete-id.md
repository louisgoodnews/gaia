# DEC-035: The next Wayland slice decodes the deleted object id

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-058, 2027-01-02T05:48:07+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that buffer release is on main?

## Options

1. **Decode the deleted object id.** Decode `wl_display.delete_id` as a byte fixture. The interface is not generated, so the opcode is handwritten. The body is one uint.
2. **Send the pool pair.** Call `send_bytes_with_descriptor` with the bytes and the descriptor from `pool_send`.
3. **Generate `wl_display`.** Emit that one interface through `tools/wlgen` and stop. This writes constants only. It does not write a decoder.

## Decision

Option 1.

## Rationale

AGT-058 showed that `wl_display.delete_id` is event opcode 1, signature `"u"`. The vendored text says that when the server stops using an object the client created, the client can reuse that object id. `wl_display.sync` and `wl_surface.frame`, both already encoded, say the compositor destroys the returned `wl_callback` after it fires. This event is how the client learns that id. The body is the same one uint as `decode_done`. Requests and events number opcodes separately, so this is not `DISPLAY_GET_REGISTRY`, which is also 1. `wl_registry.global_remove` and `wl_shm.format` are the same size and do not change the first map. `create_buffer` already passes format 1, which is `xrgb8888`. No leftover `wl_surface` request is both smaller and required before a simple map. An unset window geometry is still the full surface bounds. Generating `wl_display` renders at 39 lines and writes no decoder. `send_bytes_with_descriptor` still takes a `Connection`, and the only constructor is `connect`, which calls libc `socket` and `connect`. The send would be `sendmsg`. The recorded fact that would swap this is false today: a hermetic test still cannot call that sender without those calls.

## Consequences

- The next pull request adds public `decode_delete_id` in `gaia.theia`, in a new file `crates/theia/delete_id.blood`. It does not edit `tools/wlgen`, the generated bindings, `crates/theia/registry.blood`, `crates/theia/sync.blood`, or `crates/theia/buffer_release.blood`.
- `DISPLAY_DELETE_ID` is `u16` 1. The comment says it is the `delete_id` event. `error` is event opcode 0. Requests and events number opcodes separately, so this is not `DISPLAY_GET_REGISTRY`, which is also 1. The test asserts `DISPLAY_DELETE_ID` is 1. It does not assert inequality with `DISPLAY_GET_REGISTRY`.
- `decode_delete_id(body) -> Option<u32>` reads one uint, the same shape as `decode_done`. It returns `None` when the body is not exactly four bytes.
- The tests use body `09 00 00 00`, which is 9, and refuse a 3-byte body and an 8-byte body. They do not call `sendmsg` and do not open a socket.
- It does not edit `gaia.transport`, package `gaia`'s `caps` or `ffi`, or the vendored protocol XML. `gaia.theia` does not depend on `gaia.transport`. The no-argument path still prints `gaia.core.banner()`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating `wl_display` and the other core interfaces, `wl_shm`, `wl_pointer`, `global_remove`, `format`, `set_window_geometry`, `get_release`, `connect`, and the `sendmsg` of the pool pair wait.
