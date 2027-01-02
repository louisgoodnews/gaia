# 0015. The gamepad host service is a later package

- **Status:** accepted. Does not supersede [ADR 0005](0005-wayland-and-evdev-input.md), [ADR 0012](0012-wayland-host-transport.md), [ADR 0013](0013-wayland-transport-address.md), or [ADR 0014](0014-app-transport-allow-ffi.md). Decision record: [DEC-038](../decisions/DEC-038-gamepad-host-service.md).

## Context

ADR 0005 chooses Linux evdev for gamepads and udev or netlink for hot-plug. It does not grant libc. DEC-016 kept `gaia.theia` at `caps: []` and left the parsers on bytes a test supplies. GAP-032 tracks the missing host service: `input_event` bytes from a caller-supplied device node, and one kernel or libudev uevent at a time. `docs/rules/blood.md` forbids new `ffi` without an ADR. ADR 0012 decision 4 forbids `ioctl`, `AF_NETLINK`, and `/dev/input` in `gaia.transport`.

## Decision

1. The gamepad host service is a later package. It is not `gaia.theia` and it is not `gaia.transport`. This record does not name that package and does not create it.
2. This record grants no libc symbol and no `ffi` field. A later ADR names the package and the symbols before any `ffi` is added.
3. `gaia.theia` stays `caps: []`. It gains no `ffi` field and no dependency on `gaia.transport`.
4. `gaia.transport` keeps the four operations and the closed symbol list from ADR 0012, ADR 0013, and ADR 0014. `ioctl`, `AF_NETLINK`, and `/dev/input` are not added there.
5. This record adds no code and opens no device. A test must not need a physical gamepad. GAP-032 and TASK-009 stay open.

## Consequences

Easier: the host service has a place that is not the Wayland transport and not the byte parsers. The next pull request can name the package and the symbols, and it cannot put the read in `gaia.theia` or `gaia.transport`.

Harder: opening `/dev/input`, issuing `EVIOCGBIT`, and reading a netlink socket stay impossible until that later ADR. A reviewer rejects an `ffi` field, a new libc symbol, and a live device test in the pull request that accepts this record.
