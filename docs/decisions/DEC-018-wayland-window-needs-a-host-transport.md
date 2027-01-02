# DEC-018: A Wayland window waits for a host transport

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH EPIC-003` from AGT-028, 2027-01-02T00:28:16+01:00
- **Items affected:** EPIC-003, STORY-003, GAP-033
- **ADR:** none. A host-transport ADR is future work, not this decision.

## Question

What is the next slice of EPIC-003 on a machine that already has a Wayland compositor?

## Options

1. **No code slice yet.** Record that a window, a pointer lock, and a live gamepad hot-plug need a host transport. Blood 0.0.24 cannot express a Unix socket, `sendmsg` with file descriptors, or `mmap` while `gaia.theia` stays `caps: []`. That transport needs its own ADR. Do not add ffi before the ADR exists.
2. **More offline messages.** Generate the missing core Wayland interfaces and encode bind, surface, toplevel, and lock requests. Tests stay byte fixtures. `caps` stays `[]`. This does not open a window.
3. **A first owned XKB slice.** Parse one bounded keymap section from caller-supplied bytes, under ADR 0008. This does not open a window, and no task owns the parser.

## Decision

Option 1.

## Rationale

The compositor on this machine advertises `xdg_wm_base`, relative pointer, and pointer constraints. The missing piece is the language boundary, not a missing display and not NVIDIA. Options 2 and 3 are testable here and do not move the epic's three acceptance lines. DEC-016 and GAP-032 stay the gamepad host service. ADR 0010 stays the Vulkan loader. Neither covers this socket.

## Consequences

- No pull request may open `$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY`, pass a file descriptor, or map a keymap or a pool until an ADR names that host transport.
- `gaia.theia` stays `caps: []`. New ffi is still forbidden without an ADR.
- GAP-033 tracks the missing transport. It is not GAP-032.
- EPIC-003 and STORY-003 stay open. TASK-009 stays in progress. The generated Wayland bindings and the byte parsers stay as they are.
- A later client can be tested on this machine without NVIDIA and without a gamepad. This machine has no gamepad, no `input` group membership, and no usable `/dev/uinput`.
