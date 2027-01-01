"""The protocol files Gaia binds, and the release each file was taken from (TASK-007)."""

from __future__ import annotations

# None selects every interface in the file. A set selects only those names.
SELECTION: dict[str, frozenset[str] | None] = {
    "wayland.xml": frozenset({"wl_keyboard", "wl_seat"}),
    "xdg-shell.xml": None,
    "relative-pointer-unstable-v1.xml": None,
    "pointer-constraints-unstable-v1.xml": None,
}

RELEASE = {
    "wayland.xml": "Wayland 1.26.0",
    "xdg-shell.xml": "wayland-protocols 1.50",
    "relative-pointer-unstable-v1.xml": "wayland-protocols 1.50",
    "pointer-constraints-unstable-v1.xml": "wayland-protocols 1.50",
}

WAYLAND_RELEASE = "1.26.0"
PROTOCOLS_RELEASE = "1.50"

# Every interface the task requires. The core file contributes only keyboard and seat.
REQUIRED = (
    "wl_keyboard",
    "wl_seat",
    "xdg_popup",
    "xdg_positioner",
    "xdg_surface",
    "xdg_toplevel",
    "xdg_wm_base",
    "zwp_confined_pointer_v1",
    "zwp_locked_pointer_v1",
    "zwp_pointer_constraints_v1",
    "zwp_relative_pointer_manager_v1",
    "zwp_relative_pointer_v1",
)
