# gaia.theia: Wayland client bindings

Gaia's client bindings for the Wayland protocols it uses for windows and keyboard input (ADR 0005).
Nothing here links `libwayland`. The package does not open a display, an evdev device, or a netlink socket. `caps` is empty.

## Files

| File | Written by | Contents |
|---|---|---|
| `wl_*.blood`, `xdg_*.blood`, `zwp_*.blood` | `tools/wlgen` (generated) | One interface: name, version, request and event opcodes, wire signatures, enum values |
| `spec_release.blood` | `tools/wlgen` (generated) | The spec releases and the interface count |
| `lib.blood` | hand-written | `spec_releases`, the two release strings joined |
| `evdev_*.blood`, `uevent*.blood`, `hotplug*.blood` | hand-written | Evdev `input_event` records, kernel and libudev hot-plug messages, and the pad table (TASK-009) |
| `binding_tests.blood` | hand-written | Each required protocol has a binding. No display is opened |

A long interface is split into `*_enums.blood` or `*_events.blood` so each file stays within 150 lines.
Generated files say so in their first line. Do not edit them. Change `tools/wlgen` and regenerate.

## Regenerate

    python3 tools/wlgen/main.py

The gate's `wayland` step checks that the files are current: `python3 tools/wlgen/main.py --check` fails on any difference.

## The subset

From Wayland 1.26.0, only `wl_seat` and `wl_keyboard`. From wayland-protocols 1.50, every interface in
xdg-shell, relative-pointer-unstable-v1 and pointer-constraints-unstable-v1. `wl_pointer` is not generated.
Pointer arguments are object ids on the requests that use them.

## Gamepads

TASK-009 reads pads from bytes, not from a device. `read_events` parses Linux x86-64 `input_event` records (24 bytes: two time fields, then type, code and value). `frames_of` folds those records into button and axis frames on `SYN_REPORT`. Button bits stay down until a later event releases them.

`parse_uevent` reads one kernel kobject uevent (NUL-separated fields, the first of which may be `ACTION@DEVPATH`) or one libudev monitor message (the 8-byte `libudev` prefix, magic `0xfeedcafe`, and a property buffer). A pad is an `input` event node with `ID_INPUT_JOYSTICK=1` or with `BTN_GAMEPAD` set in the kernel `KEY=` bitmap. `PadTable.apply` adds, updates and removes slots in place. A remove keeps the slot so the index stays stable. `apply_sequence` plays a test sequence: each message is a little-endian `u32` length, then that many bytes, at most 8192.

Opening `/dev/input/eventN` and a `NETLINK_KOBJECT_UEVENT` socket is not done. `std.sys.Fs` cannot issue the evdev ioctls, and Blood has no host service for `AF_NETLINK`. Adding either would need a capability this package does not have, and a new host service. The tests feed bytes only.

Wire signatures use the Wayland scanner letters: `i` `u` `f` `s` `o` `n` `a` `h`, with `?` before a nullable
argument. A `new_id` with no interface is `sun`. A request whose opcode doc says it destroys the object is a destructor.

## Spec

The XML is vendored whole, because the generator reads it. Each file's copyright is the MIT licence, also
copied beside it.

| File | Release | SHA-256 |
|---|---|---|
| `spec/wayland.xml` | Wayland 1.26.0 | `cc860987e54f8d85c940e97fa1270c69b6e4ad31fbcf5a7f00107ce1157f5e07` |
| `spec/xdg-shell.xml` | wayland-protocols 1.50 | `8cd3980d0783e1f55d12901ac51533204af71487cc4dc69ee00bb7096647d9de` |
| `spec/relative-pointer-unstable-v1.xml` | wayland-protocols 1.50 | `ab4930dd3084f732b6fdd12ee6dbd0a112a758ed8a57b170366391dbeb1a22ff` |
| `spec/pointer-constraints-unstable-v1.xml` | wayland-protocols 1.50 | `5c536b05d8d8ac6c57ce04593c2308364d33620de5db917f9dc5bf55bb1245f7` |
| `spec/wayland-COPYING` | Wayland 1.26.0 | `6eefcb023622a463168a5c20add95fd24a38c7482622a9254a23b99b7c153061` |
| `spec/wayland-protocols-COPYING` | wayland-protocols 1.50 | `f1a2b233e8a9a71c40f4aa885be08a0842ac85bb8588703c1dd7e6e6502e3124` |

Upstream: `wayland/wayland` tag `1.26.0` (`protocol/wayland.xml`) and `wayland/wayland-protocols` tag `1.50`,
fetched from gitlab.freedesktop.org on 2027-01-01.
