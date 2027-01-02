# 0016. The gamepad host service is gaia.evdev

- **Status:** accepted. Does not supersede [ADR 0005](0005-wayland-and-evdev-input.md), [ADR 0012](0012-wayland-host-transport.md), [ADR 0013](0013-wayland-transport-address.md), [ADR 0014](0014-app-transport-allow-ffi.md), or [ADR 0015](0015-gamepad-host-service.md). Decision record: [DEC-039](../decisions/DEC-039-gamepad-host-symbols.md).

## Context

ADR 0015 places the gamepad host service in a later package and grants no libc symbol. That record requires a later ADR to name the package and the symbols before any `ffi` is added. `docs/rules/blood.md` still forbids new `ffi` without an ADR. No Titan in the vision module map is free for this job. ADR 0012 is the existing naming-rule exception, and it is the Wayland socket, not this service.

## Decision

1. The package is `gaia.evdev`, later in `crates/evdev`. This record does not create it. It is a naming-rule exception, not a Titan. The name is the device-node half. The same package owns the one uevent socket. `gaia.uevent` would omit the device node. `gaia.gamepad` would name the frame parser, which stays in `gaia.theia`. `gaia.host` does not name this boundary.
2. The closed libc symbol list is `open`, `read`, `close`, `socket`, and `bind`. `open` opens a caller-supplied device node and does not invent a path. `read` returns the next bytes from a descriptor this package opened: `input_event` bytes from the node, or one datagram from the netlink socket. `close` releases a descriptor this package opened. `socket` creates one `AF_NETLINK` socket for `NETLINK_KOBJECT_UEVENT`. It is not an IP socket and it is not the Unix socket in `gaia.transport`. `bind` joins one multicast group. Group 1 is a kernel uevent. Group 2 is a libudev monitor message. One `bind` joins one group.
3. `ioctl`, including `EVIOCGBIT`, is not granted. The caller supplies the node, and the parsers already classify a pad from the uevent. `poll`, `recv`, `recvmsg`, `memmove`, `mmap`, and every other libc symbol are not granted. `memmove` stays the zero-length address-of in `gaia.transport` and `gaia.prometheus`. This job does not store a pointer in a message header. If a later implementation cannot form an argument of these five symbols without that pattern, that needs a new ADR.
4. This record adds no `ffi` field, no package, and no code. It does not call the symbols and does not open a device. A test must not need a physical gamepad.
5. `gaia.theia` stays `caps: []`. It gains no `ffi` field and no dependency on `gaia.evdev` or `gaia.transport`. `gaia.transport` keeps the four operations and its closed symbol list. `ioctl`, `AF_NETLINK`, and `/dev/input` are not added there. Package `gaia` does not gain a dependency on `gaia.evdev` in this record.
6. GAP-032 and TASK-009 stay open.

## Consequences

Easier: the next pull request can add `gaia.evdev` only inside this name and this symbol list. It cannot put the read in `gaia.theia` or `gaia.transport`.

Harder: the package is not in the tree. Opening a device node and a netlink socket stay impossible until a later pull request adds the `ffi` field under this grant. A reviewer rejects any other libc symbol, an `ffi` field, and a live device test in the pull request that accepts this record. `ioctl` still cannot identify a node that has no uevent.
