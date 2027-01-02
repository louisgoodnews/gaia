# DEC-040: The first gaia.evdev slice refuses bad input before libc

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-032` from AGT-065, 2027-01-02T06:51:44+01:00
- **Items affected:** GAP-032, TASK-009, STORY-003
- **ADR:** [0016](../adr/0016-gamepad-host-symbols.md)

## Question

What is the smallest next pull request after ADR 0016? It must stay inside the grant, open no device, and need no physical gamepad.

## Options

1. **Create the package on the refusals.** `crates/evdev` is `gaia.evdev`, `caps: []`, with the five-symbol `ffi` list. Public checks refuse a bad path, an empty read buffer, and a netlink group other than 1 or 2 before any libc call. Tests call only those refusals. No test calls `open`, `read`, `socket`, `bind`, or `close`.
2. **Grant `memmove` first.** A new ADR adds `memmove` and still creates no package, because the five symbols cannot form their pointer arguments without it.
3. **Read a live device.** Call the symbols on a real node or a real netlink socket.

## Decision

Option 1. The package follows in the next pull request. This record adds no Blood code.

## Rationale

AGT-065 showed that `open`, `read`, and `bind` can be declared the way `connect` is declared. Blood 0.0.24 lowers a flat struct argument to a pointer. `std.os` already declares `open` on a `str` or `CStr`, `read` on a byte slice, and `bind` on a flat address struct. `memmove` is only the zero-length store into a pointer field such as `iov_base`. These five calls do not do that, so option 2 is not this pull request. The same note showed the existing refusals: an empty path fails before `socket`, an empty payload fails before `sendmsg`, and a bad size fails before `mmap`. A group other than 1 or 2 is the same kind of check. Option 3 opens a device. This machine has no gamepad, and the user is not in group input. The fact that would swap this is false: `open`, `read`, or `bind` cannot form its pointer argument without the zero-length `memmove` pattern.

## Consequences

- The next pull request creates `crates/evdev` as `gaia.evdev` with `caps: []` and `ffi` symbols `open`, `read`, `close`, `socket`, and `bind`. `workspace.blood` already includes `crates/*`, so it is not edited.
- A path is refused when it is empty, contains a NUL, or is longer than 4096 bytes. A read buffer is refused when its length is 0. A netlink group is refused when it is not 1 and not 2. Each refusal happens before any libc call. Group 1 is a kernel uevent. Group 2 is a libudev monitor message.
- That pull request does not call `open`, `read`, `socket`, `bind`, or `close`. It does not add `memmove` or `ioctl`. It does not open a device. A test must not need a physical gamepad.
- `gaia.theia` stays `caps: []` and gains no dependency. `gaia.transport` stays unchanged. Package `gaia` gains no dependency and no public function.
- GAP-032 and TASK-009 stay open. STORY-003 stays in progress. A window is not opened, and a gamepad is not read.
- The Wayland pool send stays blocked. This decision does not add a Wayland codec.
