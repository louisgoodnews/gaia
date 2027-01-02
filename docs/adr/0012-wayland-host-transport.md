# 0012. Wayland host transport

- **Status:** accepted. The symbol list in decision 2 is superseded by [ADR 0013](0013-wayland-transport-address.md). The rest stands. Decision record: [DEC-019](../decisions/DEC-019-wayland-host-transport.md).

## Context

DEC-018 forbids opening the compositor socket, passing a file descriptor, or mapping memory until an ADR names that
transport. Blood 0.0.24 cannot express a Unix socket, `sendmsg` with file descriptors, or `mmap` through `std.sys.Fs`
or `std.sys.Net`. `gaia.theia` stays `caps: []` and holds the codecs. ADR 0005 chooses the Wayland protocols. ADR 0002
reaches the Linux kernel ABI through bindings Gaia owns, and forbids a third-party library. ADR 0010's `dlopen` grant
is the Vulkan loader only. GAP-032 is the gamepad and uevent service.

The module map has no Titan for a closed libc boundary. `gaia.theia` is the window adapter and must not hold this
surface. This record is the naming exception for one package.

## Decision

1. One new library, `gaia.transport` in `crates/transport`, and no other package, may perform four operations: connect
   only to `$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY` as a Unix stream; read and write that connection's bytes; pass file
   descriptors on that connection; and map or unmap memory in two cases only, a shared-memory pool this crate created
   for `wl_shm`, and a keymap fd the compositor already sent, read-only and bounded by the event's size. The keymap
   bytes are not parsed here.
2. The `ffi` list is closed: `socket`, `connect`, `sendmsg`, `recvmsg`, `poll`, `close`, `mmap`, `munmap`,
   `memfd_create`, `ftruncate`. Raw extern calls stay in one module. Typed functions that move bytes, and a bounded
   map, are what leaves that module. If those calls require `std.Unsafe`, the `provide` block stays in that module.
3. `gaia.transport` declares `caps: []`. The `ffi` list is its only host grant. `gaia.theia` stays `caps: []`, gains
   no `ffi` field, and does not depend on `gaia.transport`.
4. The grant forbids every other libc symbol. It forbids `dlopen`, `dlsym`, `dlerror`, `@indirect`, `ioctl`, `bind`,
   `listen`, `accept`, `AF_NETLINK`, IP sockets, and opening `/dev/input`. It forbids linking or loading
   `libwayland` and `libxkbcommon`. Gamepad and uevent reads stay GAP-032. XKB parsing stays ADR 0008. Generated
   Wayland bindings stay in `gaia.theia` and are not changed by this grant.
5. This record adds no code. A later pull request implements the crate. GAP-033 stays open until that pull request
   lands.

## Consequences

Easier: the libc surface has one name, four operations, and a symbol list a review can check. Codec tests in
`gaia.theia` stay hermetic. A later display-socket test can run on this machine without NVIDIA and without a gamepad.

Harder: the app, not `gaia.theia`, must wire the codecs to the transport. `gaia.transport` is a naming exception, not
a Titan. The `std.Unsafe` surface, if the compiler requires it, must stay inside the one module.
