# DEC-016: Gamepad code parses bytes and does not open the device

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH TASK-009` from AGT-018, 2027-01-01T21:46:49+01:00
- **Items affected:** TASK-009, GAP-032, STORY-003
- **ADR:** none. A host-service ADR is future work, not this decision.

## Question

Can `gaia.theia` read a live gamepad and a udev hot-plug socket while its capability list stays empty?

## Options

1. **Bind libc now.** `std.os.Libc` would issue `EVIOCGBIT` and open `AF_NETLINK`. `docs/rules/blood.md` forbids new ffi without an ADR, and ADR 0005 does not add one.
2. **Parse bytes only.** The package stays `caps: []`. Tests feed `input_event` records and uevent messages. A later host service reads a device node and returns one uevent at a time. That service is a new gap, not a silent ffi binding.
3. **Declare `Fs` and `Net`.** `std.sys.Fs` reads until EOF, and an evdev node does not signal EOF. It also cannot ioctl. `std.sys.Net` is IP. Neither call reads a pad or a kobject uevent.

## Decision

Option 2.

## Rationale

ADR 0005 already chooses evdev and udev. Blood 0.0.24 cannot express those calls inside `caps: []`, and option 3 does not reach them either. Option 1 would be a new foreign binding. The parsers and the slot table are testable without a device, so they can land. Opening the device waits for a host service.

## Consequences

- TASK-009's committed code parses Linux x86-64 `input_event` bytes and kernel or libudev uevent messages, and updates a pad table in place. It does not open `/dev/input` or a netlink socket.
- GAP-032 tracks the missing host service: an evdev reader for a caller-supplied device node, and a uevent source that returns one message at a time.
- TASK-009 stays in progress until that service exists. The parsers are not a substitute for reading a real pad.
