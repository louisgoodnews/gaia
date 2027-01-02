# DEC-031: The next Wayland slice encodes the ping and the pong

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-050, 2027-01-02T04:35:43+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that `pool_send` is on main?

## Options

1. **Encode the ping and pong.** Decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong`. Both are one uint. Use the generated opcodes through `.to_u16()`.
2. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.
3. **Build the send arguments again.** A private helper for the bytes and the descriptor, without a `Connection` and without calling `sendmsg`.

## Decision

Option 1.

## Rationale

AGT-050 showed that `pool_send` already holds the `create_pool` bytes and the descriptor, and that it does not call `sendmsg`. `send_bytes_with_descriptor` sends both, and nothing calls it. It takes a `Connection`. The only constructor is `connect`, which calls libc `connect`. A test cannot build a `Connection` without that call, and the send would be `sendmsg`. The helper in option 3 is already `pool_send`. Generating the core interfaces writes no new message. `xdg_wm_base.ping` and `xdg_wm_base.pong` are generated, both signature `"u"`, and no codec uses them. The xdg-shell text says a client must answer ping with pong. Public codecs that only tests call already exist in `gaia.theia`, which is a library. A public function in package `gaia` fails `unwired_export` when only a test calls it. The recorded fact that would swap this is false: `send_bytes_with_descriptor` does take a `Connection` and does call `sendmsg`.

## Consequences

- The next pull request adds public `decode_ping` and `pong` in `gaia.theia`, in a new file. It does not edit generated `xdg_wm_base.blood`. It does not edit `app/main.blood`. The no-argument path still prints `gaia.core.banner()`.
- `decode_ping` reads one uint serial from the event body, the same shape as `decode_configure`. It returns `None` when the body is not exactly four bytes. The opcode is `XDG_WM_BASE_EVT_PING.to_u16()`, which is 0. It is not hardcoded.
- `pong` encodes `xdg_wm_base.pong` for a serial, the same shape as `ack_configure`. The opcode is `XDG_WM_BASE_REQ_PONG.to_u16()`, which is 3. It is not hardcoded.
- The tests are byte fixtures. Body `09 00 00 00` decodes to serial 9. A 3-byte body and an 8-byte body are refused. `pong(5, 9)` is `05 00 00 00 03 00 0c 00 09 00 00 00`. The tests do not call `sendmsg` and do not open a socket.
- It does not edit `gaia.transport`, package `gaia`'s `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML. `gaia.theia` does not depend on `gaia.transport`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating the core interfaces, `wl_shm`, `wl_pointer`, `sync`, `callback.done`, `set_window_geometry`, `connect`, and the `sendmsg` of the pool pair wait.
