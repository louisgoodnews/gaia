---
id: TASK-007
type: task
title: "Generate Wayland bindings"
status: done
resolution: completed
priority: medium
story: STORY-003
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0005-wayland-and-evdev-input.md, docs/engine/CONTRACT.md]
commits: [dd8b42b]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# TASK-007: Generate Wayland bindings

## Description

Generate client bindings for xdg-shell, relative-pointer, pointer-constraints and the keyboard and seat protocols, from the wayland-protocols XML, into crates/theia.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `tools/wlgen` generates the client bindings from the vendored Wayland 1.26.0 and wayland-protocols 1.50 XML, and the `wayland` gate step checks they are current. The package stays `caps: []`. The bindings do not open a display. STORY-003 stays open: a window still needs the host transport in GAP-033.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

`tools/wlgen` is a checked-in Python generator, the same shape as `tools/vkgen`: vendored specification, generated bindings, and a gate step that fails when they drift. It is Python, like `scripts/trig/gen_trig.py`, so the drift check does not invoke blood. The package `caps` stay empty. The bindings are data (names, versions, opcodes, wire signatures, enum values) and the tests do not open a display.

Spec pins: Wayland 1.26.0 (`wayland.xml`, seat and keyboard only) and wayland-protocols 1.50 (xdg-shell, relative-pointer-unstable-v1, pointer-constraints-unstable-v1). Both texts are MIT; the notices are in `crates/theia/spec/`.

`wl_pointer`, `wl_touch` and the rest of `wayland.xml` are not generated. The task asks for the keyboard and seat protocols, plus the three wayland-protocols files. Pointer objects appear only as object-id arguments of those protocols.
