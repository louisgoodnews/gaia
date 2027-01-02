# DEC-036: The next Wayland slice decodes the shared-memory format

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-060, 2027-01-02T06:05:10+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that delete_id is on main?

## Options

1. **Decode the shared-memory format.** Decode `wl_shm.format` as a byte fixture. The interface is not generated, so the opcode is handwritten. The body is one uint.
2. **Send the pool pair.** Call `send_bytes_with_descriptor` with the bytes and the descriptor from `pool_send`.
3. **Generate `wl_callback`.** Emit that one interface through `tools/wlgen` and stop. This writes constants only. It does not write a decoder.

## Decision

Option 1.

## Rationale

AGT-060 showed that `wl_shm.format` is the only event of `wl_shm`, opcode 0, signature `"u"`. Binding `wl_shm` emits one or more of these events, and `wl_shm_pool.create_buffer` says the format must be one advertised that way. The format enum says all renderers should support `argb8888` (0) and `xrgb8888` (1). `create_buffer(9, 10, 0, 4, 2, 16, 1)` already ends with `01 00 00 00`, which is `xrgb8888`. The body is the same one uint as `decode_delete_id`. Requests and events number opcodes separately, so this is not `SHM_CREATE_POOL`, which is also 0. `wl_registry.global_remove` is the same size and does not advertise a buffer format. `xdg_toplevel.close` is empty, and the text says the client may ignore it. Generating `wl_callback` renders at 13 lines and writes no message. `wl_shm` itself still does not render: the enum file is 305 lines. `send_bytes_with_descriptor` still takes a `Connection`, and the only constructor is `connect`, which calls libc `socket` and `connect`. The send would be `sendmsg`. The recorded fact that would swap this is false today: a hermetic test still cannot call that sender without those calls.

## Consequences

- The next pull request adds public `decode_format` in `gaia.theia`, in a new file `crates/theia/shm_format.blood`. It does not edit `tools/wlgen`, the generated bindings, `crates/theia/buffer.blood`, `crates/theia/delete_id.blood`, or `crates/theia/buffer_release.blood`.
- `SHM_FORMAT` is `u16` 0. The comment says it is the `format` event. Requests and events number opcodes separately, so this is not `SHM_CREATE_POOL`, which is also 0. The test asserts `SHM_FORMAT` is 0. It does not assert inequality with `SHM_CREATE_POOL`.
- `decode_format(body) -> Option<u32>` reads one uint, the same shape as `decode_delete_id`. It returns `None` when the body is not exactly four bytes.
- The tests use body `01 00 00 00`, which is 1, the `xrgb8888` value already in the `create_buffer` fixture. They refuse a 3-byte body and an 8-byte body. They do not call `sendmsg` and do not open a socket. They do not change `create_buffer`.
- It does not edit `gaia.transport`, package `gaia`'s `caps` or `ffi`, or the vendored protocol XML. `gaia.theia` does not depend on `gaia.transport`. The no-argument path still prints `gaia.core.banner()`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating `wl_callback` and the other core interfaces, `wl_shm`, `wl_pointer`, `global_remove`, `set_window_geometry`, `get_release`, `connect`, and the `sendmsg` of the pool pair wait.
