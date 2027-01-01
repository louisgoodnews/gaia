# 0005. Wayland for windows and keyboard; evdev for gamepads

- **Status:** accepted. Decision record: [DEC-005](../decisions/DEC-005-wayland-and-evdev-input.md).

## Context

GNOME 50 removes its native X11 session, and KDE is moving to Wayland-only. X11 applications run through XWayland.
Raw mouse motion, pointer locking and gamepads need different interfaces. Keyboard keymaps arrive as XKB text, which
is hard to parse correctly without a library.

## Decision

Gaia uses Wayland for windows, focus, keyboard and pointer, and Linux evdev (`/dev/input`) for gamepads and
high-rate raw input.

- Mouse look uses `wp_relative_pointer` with `wp_pointer_constraints`. Gaia generates its client bindings from the
  `wayland-protocols` XML.
- Gaia does not target X11 directly.
- Hotplug for gamepads uses udev or netlink.
- Keymap parsing is NOT decided. The options are a Gaia-owned XKB subset or a `libxkbcommon` binding as a named
  system interface. TASK-008 records the decision in a new ADR. Until then keyboard text input is not implemented.

## Consequences

Easier: modern compositors are supported without legacy code; raw input stays low-latency.

Harder: compositors differ in cursor hiding, confinement and relative-motion timing, so GNOME and KDE are both tested.
Gamepad access needs udev permissions. Raw-motion protocol support across compositors is not verified for 2026.
