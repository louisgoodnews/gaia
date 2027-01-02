# DEC-039: The gamepad host service is gaia.evdev

- **Status:** accepted
- **Date:** 2027-01-02
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-032` from AGT-064, 2027-01-02T06:41:24+01:00
- **Items affected:** GAP-032, TASK-009, STORY-003
- **ADR:** [0016](../adr/0016-gamepad-host-symbols.md)

## Question

What is the smallest next ADR for GAP-032, now that ADR 0015 is accepted? It must name the later package and the closed libc symbol list, add no code, and open no device.

## Options

1. **Name the package and the symbols.** An ADR only, no Blood code. The package is `gaia.evdev`. The closed list is `open`, `read`, `close`, `socket`, and `bind`. This pull request adds no `ffi` field and opens no device.
2. **Add the read now.** Add the `ffi` field and the read in this pull request.
3. **Name the package only.** Name `gaia.evdev` and still grant no symbols.

## Decision

Option 1. The ADR is [0016](../adr/0016-gamepad-host-symbols.md).

## Rationale

AGT-064 showed that no Titan is free for this job, so the package is a naming-rule exception in the same form as `gaia.transport`. The five symbols are the minimum for a caller-supplied device node and one uevent datagram. `bind` is required because `connect` does not join a netlink multicast group. `ioctl` can wait: the parsers already classify a pad from the uevent, and the caller supplies the node. Option 2 would add `ffi` in the same pull request that names the grant, and it would call or ship a read this machine cannot test. This machine has no gamepad, and the user is not in group input. Option 3 leaves the list unnamed, which is the state ADR 0015 already recorded. The fact that would swap this is false: this pull request may not add the `ffi` field and the read without opening `/dev/input` and without calling the new symbols.

## Consequences

- This pull request adds the ADR and this decision. It adds no Blood code, no `ffi` field, and no package. It does not open a device.
- The host service is `gaia.evdev`, later in `crates/evdev`. The closed symbol list is `open`, `read`, `close`, `socket`, and `bind`. `ioctl` is not granted. `memmove` is not granted.
- `gaia.theia` stays `caps: []`. `gaia.transport` keeps its closed symbol list. ADR 0005, ADR 0012, ADR 0013, ADR 0014, and ADR 0015 are not superseded.
- GAP-032 and TASK-009 stay open. STORY-003 stays in progress. A window is not opened, and a gamepad is not read.
- The Wayland pool send stays blocked. This decision does not add a Wayland codec.
