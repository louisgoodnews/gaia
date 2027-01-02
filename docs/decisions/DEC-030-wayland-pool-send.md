# DEC-030: The next Wayland slice holds the pool bytes with the descriptor

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-048, 2027-01-02T04:19:50+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that `pool_fd` is on main?

## Options

1. **Hold the bytes with the descriptor.** One function in package `gaia` takes the `create_pool` bytes and the pool descriptor together and does not call `sendmsg`. The test has no `Connection`.
2. **Encode the ping and pong.** Decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong`. Both are one uint. Use the generated opcodes through `.to_u16()`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-048 showed that the app test already holds the 16-byte `create_pool` fixture and the int from `pool_fd`, and that those two are never arguments of one function. `send_bytes_with_descriptor` sends both in one `sendmsg`, and nothing calls it. It takes a `Connection`. The only constructor is `connect`, which calls libc `connect`. An app test cannot build a `Connection` without that call, and the send would be `sendmsg`. A pong does not carry the descriptor. Generating the core interfaces writes no new message. `gaia.theia` stays independent of `gaia.transport`. The recorded fact that would swap this is false: `send_bytes_with_descriptor` does take a `Connection` and does call `sendmsg`.

## Consequences

- The next pull request adds `pool_send` in package `gaia`, in a new file. It does not edit `app/main.blood` or `app/main_tests.blood`. `run` and `main` stay the inspect command.
- `pool_send` takes the message bytes and one `i32`. An empty payload returns `None` before any host call. Otherwise it returns those bytes and that `i32` as separate fields. It does not write the descriptor into the bytes. It does not close the descriptor.
- It does not take a `Connection`. It does not call `connect`, `sendmsg`, `send_bytes_with_descriptor`, `write_bytes`, `send_descriptor`, or `open_pool`.
- The test calls `create_pool(8, 9, 64)` and `pool_send` with descriptor 7. The bytes are the known fixture `08 00 00 00 00 00 10 00 09 00 00 00 40 00 00 00`. The descriptor field is 7. The test also refuses an empty payload. It does not search the bytes for 7. It does not call `sendmsg` and does not open a pool.
- It does not edit `gaia.theia`, `gaia.transport`, either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML. Package `gaia` gains no `ffi` block. Its caps stay `[.Stdio, .Fs, .Env]`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The ping and pong, generating the core interfaces, `wl_shm`, `sync`, `callback.done`, `connect`, the `sendmsg` of this pair, and `set_window_geometry` wait.
