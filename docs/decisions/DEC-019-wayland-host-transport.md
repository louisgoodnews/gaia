# DEC-019: The Wayland host transport is a closed libc grant in gaia.transport

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-033` from AGT-029, 2027-01-02T00:40:21+01:00
- **Items affected:** GAP-033, EPIC-003, STORY-003
- **ADR:** [ADR 0012](../adr/0012-wayland-host-transport.md)

## Question

What ADR names the Wayland host transport that DEC-018 requires, and does the next pull request contain code?

## Options

1. **A new crate with a closed libc grant.** `gaia.transport` connects to the one display socket, passes file descriptors on that connection, and maps only a shared-memory pool or a read-only keymap. `gaia.theia` stays `caps: []` and does not depend on it. The next pull request is the ADR text only.
2. **The same grant inside `gaia.theia`.** The symbol list is the same, but the libc surface lands in the package DEC-018 kept empty.
3. **`dlopen` of `libwayland-client`.** Copy ADR 0010's loader pattern. The socket and the marshaling stay inside that library.

## Decision

Option 1. The next pull request is ADR 0012 and this record. It adds no Blood code.

## Rationale

Option 2 puts the unreviewed surface in `gaia.theia`. Option 3 hides the transport in `libwayland` and reuses the Vulkan loader grant. `std.sys.Fs`, `std.sys.Net`, and `std.os` name no call that opens this socket. `gaia.transport` is not a Titan. No Titan in the module map is this closed boundary, and `gaia.theia` must not hold it, so ADR 0012 is the naming exception for this one package.

## Consequences

- No pull request may open the display socket, pass a file descriptor, or map memory until it implements ADR 0012 and no wider grant.
- GAP-033 stays open until that implementation exists. EPIC-003 and STORY-003 stay open.
- GAP-032, TASK-009, and ADR 0010 are unchanged.
