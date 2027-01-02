# DEC-020: gaia.transport may take a buffer address with memmove

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `BLOCKER GAP-033` from AGT-030, 2027-01-02T00:53:46+01:00
- **Items affected:** GAP-033, EPIC-003, STORY-003
- **ADR:** [ADR 0013](../adr/0013-wayland-transport-address.md), which supersedes the symbol list in [ADR 0012](../adr/0012-wayland-host-transport.md)

## Question

How does `gaia.transport` obtain the address of a caller buffer for `sendmsg` and `recvmsg`?

## Options

1. **Add `memmove` to the closed list.** Use the zero-length pattern already in `gaia.prometheus`: the call returns the destination address and copies nothing. No other symbol is added.
2. **Wait for a standard-library address function.** The slice stays blocked on a compiler or `std` change this repo does not control.
3. **Reuse `gaia.prometheus`'s `ffi` block.** The socket calls would sit in the Vulkan loader crate.

## Decision

Option 1.

## Rationale

AGT-030 showed that `sendmsg` and `recvmsg` typecheck, and that `@intrinsic("rt_slice_ptr")` and `@intrinsic("atomic_addr")` are rejected outside `std`. The address pattern already reviewed for Vulkan is `memmove` of zero bytes. Option 2 waits on Blood. Option 3 mixes the display socket into the loader grant that DEC-018 kept separate.

## Consequences

- The display-socket slice may declare `memmove` and must pass a length of 0.
- Mapping symbols stay unused until the later slice. GAP-033 stays open.
- `gaia.theia` stays `caps: []` and does not depend on `gaia.transport`.
