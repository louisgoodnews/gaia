# DEC-023: The next Wayland slice encodes the buffer requests

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH STORY-003` from AGT-033, 2027-01-02T02:13:49+01:00
- **Items affected:** STORY-003, EPIC-003
- **ADR:** none

## Question

What is the smallest next pull request that advances a Wayland window, now that DEC-022 is on main?

## Options

1. **Encode the buffer requests.** Add `push_int`. Encode `wl_shm.create_pool` with the file descriptor left out of the body, `wl_shm_pool.create_buffer`, and `wl_surface.attach`. Reuse the existing `wl_surface.commit`. Byte fixtures only.
2. **Generate the small core interfaces.** `wl_display`, `wl_registry`, `wl_callback`, `wl_compositor`, and `wl_surface`. Replace the handwritten opcodes for bind, `create_surface`, and commit. Stop before `wl_shm` and `wl_pointer`.
3. **Add only `push_int`.** No request uses it yet.

## Decision

Option 1.

## Rationale

AGT-033's option 2 was the buffer-request slice. It waited because a buffer commit before `ack_configure` is illegal, and because those arguments need a signed writer. DEC-022 delivered the configure serial, and PR 57 merged it. `push_uint` still has no signed partner. `wl_shm.create_pool` is request opcode 0: a typed new id, a file descriptor that is not in the byte body, and an int size. `wl_shm_pool.create_buffer` is request opcode 0: a typed new id, four ints, and a uint format. `wl_surface.attach` is request opcode 1: an object id and two ints. `wl_shm` still cannot be generated, because its enums do not fit in one file of at most 150 lines, so those two opcodes stay handwritten. Generating `wl_surface` writes no buffer request. A writer with no request does not move the window.

## Consequences

- The next pull request adds `push_int` and encodes the three requests above. Tests compare each message with a hand-written byte fixture, including a negative int. It does not open `wayland-0`.
- The pool file descriptor stays out of the byte body. This pull request does not call `sendmsg` and does not edit `crates/transport`, either package's `caps` or `ffi`, generated bindings, `tools/wlgen`, or the vendored protocol XML.
- It does not mark STORY-003 or EPIC-003 done. A window is still not opened.
- Generating the core interfaces waits until a later pull request replaces the handwritten opcodes. `xdg_toplevel.configure` waits until an array reader exists.
