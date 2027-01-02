# DEC-041: gaia.evdev declares its five symbols and calls none of them

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-032` from AGT-067, 2027-01-02T07:11:12+01:00
- **Items affected:** GAP-032, TASK-009, STORY-003
- **ADR:** [0016](../adr/0016-gamepad-host-symbols.md)

## Question

What is the smallest next pull request after the `gaia.evdev` refusals, still inside ADR 0016, with no device opened and no physical gamepad?

## Options

1. **Declare the externs.** One public extern service for `open`, `read`, `close`, `socket`, and `bind`. No call. Tests stay on the refusals.
2. **Call them on the success path.** Tests still only hit the refusals, so the calls are untested.
3. **Stop.** Wait until a machine can test a real read without a physical gamepad.

## Decision

Option 1. The declaration follows in the next pull request. This record adds no Blood code.

## Rationale

AGT-067 showed that the gate runs `blood lint` without `--dead`, and that command has no unused-extern rule. `unwired_export` applies to a public function in the binary package `gaia`, not to an extern service in `gaia.evdev`. Wave 72 already accepted the `ffi` list with no extern binding. Option 2 would call the symbols. A passing check opens a device node or a netlink socket, and this machine cannot test that. Option 3 drops a declaration that stays inside the grant. The fact that would swap this is false on Blood 0.0.24: a public extern service that nothing calls fails the gate's `blood lint` as dead code. The risk is real if a later gate adds `--dead`. This pull request does not add that flag.

## Consequences

- The next pull request adds one public extern service in `crates/evdev`. The symbols are `open`, `read`, `close`, `socket`, and `bind`. It calls none of them.
- `open` takes a `str` path and flags. `read` takes a descriptor and a byte buffer. `close` takes a descriptor. `socket` takes domain, type, and protocol. `bind` takes a descriptor, one flat `sockaddr_nl` record, and a length. The record is family, pad, pid, and groups. No field is a pointer. `memmove` is not added. `ioctl` is not added.
- Tests stay on `path_refused`, `buffer_refused`, and `group_refused`. No test calls the service. No device is opened. A test must not need a physical gamepad.
- `gaia.theia` stays `caps: []`. `gaia.transport` stays unchanged. Package `gaia` gains no dependency.
- GAP-032 and TASK-009 stay open. STORY-003 stays in progress. A window is not opened, and a gamepad is not read.
