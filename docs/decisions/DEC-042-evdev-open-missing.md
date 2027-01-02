# DEC-042: gaia.evdev opens a missing path and expects ENOENT

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-032` from AGT-069, 2027-01-02T07:24:42+01:00
- **Items affected:** GAP-032, TASK-009, STORY-003
- **ADR:** [0016](../adr/0016-gamepad-host-symbols.md)

## Question

What is the smallest next pull request that calls one granted symbol, on this machine, with no gamepad and no open of a real device node?

## Options

1. **Open a missing path.** Call `open` only after `path_refused` is false, on `"/no/such/gaia/device"`, with `std.os.O_RDONLY`. Assert `std.os.ENOENT`.
2. **Call nothing.** Leave the declarations uncalled until a later ADR names a hermetic double.
3. **Open a netlink socket.** Call `socket` and `close` for real, with no `bind`.

## Decision

Option 1. The call follows in the next pull request. This record adds no Blood code.

## Rationale

AGT-069 showed that `"/no/such/gaia/device"` passes `path_refused`, and that `c"/no/such/gaia/device"` builds a `std.ffi.CStr` without opening the path. `std.os.O_RDONLY` is 0. `std.os.O_CREAT` is 64 on Linux and must not be set, so the call cannot create a file. The kernel returns `ENOENT`, and the extern failure returns no descriptor. `crates/transport/conn_tests.blood` already calls `connect` on a missing path and asserts `std.os.ENOENT`. Option 3 must succeed at `socket`, and nothing in this tree proves that this machine allows a netlink socket. The fact that would swap this is false: that open is not a live device test, and the `CStr` does not open the path.

## Consequences

- The next pull request adds one function. It fails `BadPath` before any libc call when `path_refused` is true. Otherwise it calls `open` with `std.os.O_RDONLY` only.
- The path argument crosses the C ABI as `std.ffi.CStr`. A bare `str` cannot. The test path is the literal `"/no/such/gaia/device"`.
- The test asserts the host code is `std.os.ENOENT`. It does not call `read`, `close`, `socket`, or `bind`. It does not open `/dev/input`. It does not set `O_CREAT`. A test must not need a physical gamepad.
- `gaia.theia` stays `caps: []`. `gaia.transport` stays unchanged. Package `gaia` gains no dependency. `memmove` and `ioctl` are not added.
- GAP-032 and TASK-009 stay open. STORY-003 stays in progress. A window is not opened, and a gamepad is not read.
