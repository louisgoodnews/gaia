# DEC-028: The next Wayland slice names the pool descriptor

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-044, 2027-01-02T03:50:17+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-027 is on main and `send_bytes_with_descriptor` exists?

## Options

1. **Name the pool descriptor.** `gaia.transport` returns `Pool.fd` and does not close it. `gaia.theia` does not call `gaia.transport`, and `gaia.transport` does not call `create_pool`. The app holds the create_pool bytes beside that int. The test does not call `sendmsg`.
2. **Encode the ping and pong.** Decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong`. Both are one uint. Use the generated opcodes through `.to_u16()`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-044 showed that `send_bytes_with_descriptor` can send caller bytes with one descriptor, and that nothing calls it. `open_pool` stores the memfd in private `Pool.fd`. The only read is inside `gaia.transport`, where a test passes that field to `map_keymap`. There is no getter, so no caller outside the package can name the descriptor. `create_pool` writes `new_id` and size only. The fixture is 16 bytes and has no descriptor slot. ADR 0012 is not wrong: `gaia.theia` stays independent of `gaia.transport`, and the app wires the codecs. The app package depends only on `gaia.core` and `gaia.atlas`. A pong does not export the descriptor. Generating the core interfaces writes no new message.

## Consequences

- The next pull request adds `pool_fd` in `gaia.transport`. It returns `Pool.fd` and does not close it. It does not call `sendmsg`, `send_descriptor`, `send_bytes_with_descriptor`, `write_bytes`, or `connect`.
- `gaia.theia` does not depend on `gaia.transport`. `gaia.transport` does not call `create_pool`. The app, package `gaia`, gains dependencies on `gaia.theia` and `gaia.transport`. Its `caps` stay `[.Stdio, .Fs, .Env]`. `run` and `main` stay the inspect command.
- The app test calls `create_pool(8, 9, 64)` and `pool_fd` on a pool from `open_pool`. The body is the known 16-byte fixture `08 00 00 00 00 00 10 00 09 00 00 00 40 00 00 00`, which has no descriptor field. `pool_fd` returns the int `open_pool` stored. The test does not search the body for that int, because a memfd number can equal 8, 9, or 64. It does not call `send_bytes_with_descriptor`, `write_bytes`, `connect`, or `send_descriptor`.
- The test consumes the pool with public `close_pool` as the only move. It does not call private `release_pool`. It does not use `?` while the pool is live except on the `close_pool` call that moves it.
- It adds no libc symbol and does not edit either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML. `open_pool` keeps using `memfd_create`, `ftruncate`, and `mmap`.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The ping and pong, generating the core interfaces, the `sendmsg` of these bytes, `connect`, and `set_window_geometry` wait.
