# DEC-027: The next Wayland slice sends the pool bytes with the descriptor

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-042, 2027-01-02T03:28:13+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-026 is on main?

## Options

1. **Send the pool bytes with the descriptor.** `gaia.transport` sends caller-supplied bytes and one `SCM_RIGHTS` descriptor in one `sendmsg`, reusing the existing control header. The file descriptor stays out of the body. The test checks that header and the iovec length, and does not call `sendmsg`.
2. **Encode the ping and pong.** Decode `xdg_wm_base.ping` and encode `xdg_wm_base.pong`. Both are one uint. Use the generated opcodes through `.to_u16()`.
3. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes. Stop before `wl_shm` and `wl_pointer`.

## Decision

Option 1.

## Rationale

AGT-042 showed that `send_descriptor` sends one `SCM_RIGHTS` descriptor with a single zero byte, and `write_bytes` sends a body with no ancillary data. `wl_shm.create_pool` needs both in one `sendmsg`: the message bytes, and the pool file descriptor. An empty iovec drops the rights. The compositor cannot map the pool until those travel together. ADR 0012 already allows `sendmsg`. A pong does not deliver the descriptor. Generating the core interfaces writes no new message. `gaia.theia` stays independent of `gaia.transport`.

## Consequences

- The next pull request adds one function in `gaia.transport` that sendmsgs caller bytes together with one descriptor. It reuses the 24-byte `SCM_RIGHTS` header. It does not close the caller's descriptor. An empty payload is refused before `sendmsg`.
- The test checks that header and that the iovec length is the payload length. It does not call `sendmsg` and does not open a socket.
- It does not edit `gaia.theia`, either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML. It adds no libc symbol.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- The ping and pong, and generating the core interfaces, wait.
