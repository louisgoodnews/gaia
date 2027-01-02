# DEC-034: The next Wayland slice decodes the buffer release

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-056, 2027-01-02T05:29:12+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that frame is on main?

## Options

1. **Decode the buffer release.** Decode `wl_buffer.release` as a byte fixture. The interface is not generated, so the opcode is handwritten. The body is empty.
2. **Send the pool pair.** Call `send_bytes_with_descriptor` with the bytes and the descriptor from `pool_send`.
3. **Generate `wl_buffer`.** Emit that one interface through `tools/wlgen` and stop. This writes constants only. It does not write a decoder.

## Decision

Option 1.

## Rationale

AGT-056 showed that `wl_buffer.release` is the only event of `wl_buffer`, opcode 0, signature `""`. The vendored text says the compositor sends it when it no longer uses the buffer, and that a release before the frame callback from the same commit frees the buffer immediately. `wl_surface.attach` says the client may reuse the buffer only after that event. The body has no argument, so it is smaller than `delete_id` and `global_remove`, which are each one uint, and smaller than `wl_surface.get_release`, which a simple client is not required to send before mapping. None of `set_opaque_region`, `set_input_region`, `set_buffer_transform`, `set_buffer_scale`, or `offset` is required before that map. An unset window geometry is still the full surface bounds. Generating `wl_buffer` renders at 19 lines and writes no decoder. `send_bytes_with_descriptor` still takes a `Connection`, and the only constructor is `connect`, which calls libc `socket` and `connect`. The send would be `sendmsg`. The recorded fact that would swap this is false today: a hermetic test still cannot call that sender without those calls.

## Consequences

- The next pull request adds public `decode_release` in `gaia.theia`, in a new file `crates/theia/buffer_release.blood`. The header says it is `wl_buffer.release`, not `release_pool` and not `wl_buffer.destroy`. It does not edit `tools/wlgen`, the generated bindings, `crates/theia/buffer.blood`, `crates/theia/frame.blood`, or `crates/theia/sync.blood`.
- `BUFFER_RELEASE` is `u16` 0. The comment says it is the only event of `wl_buffer`. Requests and events number opcodes separately, so this is not the `destroy` request, and it is not `SHM_CREATE_POOL`. Both of those are also 0. The test asserts `BUFFER_RELEASE` is 0. It does not assert inequality with `SHM_CREATE_POOL`.
- `decode_release(body) -> Option<bool>` returns `.None` unless `body.len()` is 0, and otherwise `.Some(true)`. There is no uint to read.
- The tests use an empty `[u8; 0]` and refuse a one-byte body. They do not pass the `commit(4)` message to `decode_release`. That message stays `04 00 00 00 06 00 08 00`. They do not call `sendmsg` and do not open a socket.
- It does not edit `gaia.transport`, package `gaia`'s `caps` or `ffi`, or the vendored protocol XML. `gaia.theia` does not depend on `gaia.transport`. The no-argument path still prints `gaia.core.banner()`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating `wl_buffer` and the other core interfaces, `wl_shm`, `wl_pointer`, `delete_id`, `global_remove`, `set_window_geometry`, `get_release`, `format`, `connect`, and the `sendmsg` of the pool pair wait.
