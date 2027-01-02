# DEC-043: The next gaia.evdev slice does not call another symbol

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-032` from AGT-071, 2027-01-02T07:42:03+01:00
- **Items affected:** GAP-032, TASK-009, STORY-003
- **ADR:** [0016](../adr/0016-gamepad-host-symbols.md)

## Question

After `open` of `"/no/such/gaia/device"` with `std.os.O_RDONLY` returns `OpenError.Host` and no descriptor, what is the smallest next pull request?

## Options

1. **Call a socket that must fail.** Call `socket` with a `(domain, type, protocol)` triple that returns a named `std.os` errno and no descriptor.
2. **Stop.** Call no further symbol. `read`, `close`, and `bind` wait until this package holds a descriptor it opened.
3. **Use a guessed descriptor.** Call `read`, `close`, or `bind` on a descriptor this slice does not own.

## Decision

Option 2. No pull request follows. This record adds no Blood code.

## Rationale

AGT-071 showed that `read`, `close`, and `bind` need a descriptor this slice does not have. `open_node` returns no descriptor on the missing path, and `std.ffi.cstr_static` accepts only a string literal, so the only path that reaches `open` is `"/no/such/gaia/device"`. Any other path, including `"/dev/input/event0"`, fails `BadPath` before `open`. `std.os.Libc.socket` is `socket(domain: i32, ty: i32, proto: i32) -> i32 fails { std.os.Errno }`. `std.sig` names `EINVAL`, `EPROTONOSUPPORT`, `EAFNOSUPPORT`, `AF_UNSPEC`, `AF_UNIX`, `AF_INET`, `SOCK_STREAM`, and `SOCK_DGRAM`. It names no `AF_NETLINK` and no triple that must fail, so no errno can be asserted. A triple the kernel accepts would return a descriptor, which is a live socket. A guessed descriptor is not a test. The fact that would swap this is false: `std.sig` or this tree names a `socket` triple that must fail with a named `std.os` errno and returns no descriptor.

## Consequences

- Do not call `read`, `close`, `socket`, or `bind`. Do not invent a failing socket triple. Do not open `/dev/input`. Do not set `O_CREAT`. A test must not need a physical gamepad.
- The missing-path `open` in DEC-042 stays as it is. A surprise success still must not call `close`.
- `gaia.theia` stays `caps: []`. `gaia.transport` stays unchanged. Package `gaia` gains no dependency. `memmove` and `ioctl` are not added.
- GAP-032 and TASK-009 stay open. STORY-003 stays in progress. A window is not opened, and a gamepad is not read.
- A later call needs a new decision that names a proven hermetic call. This record does not grant a new symbol.
