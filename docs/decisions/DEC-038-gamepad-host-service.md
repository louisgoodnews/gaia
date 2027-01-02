# DEC-038: The gamepad host service is a later package

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-032` from AGT-063, 2027-01-02T06:27:42+01:00
- **Items affected:** GAP-032, TASK-009, STORY-003
- **ADR:** [0015](../adr/0015-gamepad-host-service.md)

## Question

What is the smallest next pull request for GAP-032, now that the Wayland byte fixtures have stopped?

## Options

1. **Write the host-service ADR.** An ADR only, no code. It names a later package and grants no symbol. This pull request does not open a device.
2. **Read the device now.** Add the evdev read and the uevent source in this pull request.
3. **Leave the parsers.** Do not write an ADR yet.

## Decision

Option 1. The ADR is [0015](../adr/0015-gamepad-host-service.md).

## Rationale

AGT-063 showed that `gaia.theia` parses `input_event` bytes and uevent messages and cannot open `/dev/input` or a netlink socket. `caps: []` and no `ffi` still cannot return those bytes from a device node. DEC-016 rejected binding libc then, and it said a host-service ADR was future work. Option 2 would add `ffi` without an ADR, or would put `ioctl`, `AF_NETLINK`, or `/dev/input` on `gaia.transport`, which ADR 0012 forbids. `std.sys.Fs` cannot ioctl an evdev node, and `std.sys.Net` is IP. This machine has no gamepad. Option 3 leaves the service unnamed. The recorded fact that would swap this is false: `gaia.theia` cannot already return those bytes with `caps: []` and no `ffi`.

## Consequences

- This pull request adds the ADR and this decision. It adds no Blood code, no `ffi` field, and no libc symbol. It does not open a device.
- The host service is a later package, not `gaia.theia` and not `gaia.transport`. This record does not name that package. A later ADR names the package and the symbols before any `ffi` is added.
- `gaia.theia` stays `caps: []`. `gaia.transport` keeps its closed symbol list. ADR 0012, ADR 0013, and ADR 0014 are not superseded.
- GAP-032 and TASK-009 stay open. STORY-003 stays in progress. A window is not opened, and a gamepad is not read.
- The Wayland pool send stays blocked. This decision does not add a Wayland codec.
