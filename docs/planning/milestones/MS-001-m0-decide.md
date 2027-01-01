---
id: MS-001
type: milestone
title: "M0: Decide"
status: released
target_date: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
created: 2027-01-01
updated: 2027-01-01
---
# MS-001: M0: Decide

## Goal

Every open decision in the engine contract is resolved, the Blood features the vision relies on are confirmed, and Blood has a measured speed baseline.

## Exit criteria

- [x] The decisions in ADRs 0002 to 0007 are implemented or explicitly rescheduled.
  - ADR 0002 is implemented by the dependency check (TASK-015).
  - ADR 0003 is superseded by ADR 0009, which is implemented (TASK-002).
  - ADR 0004 is implemented on lavapipe (TASK-005, TASK-006). The NVIDIA run is still open in TASK-006.
  - ADR 0005 (EPIC-003, Wayland and evdev input) is rescheduled to M4 Render (MS-005).
  - ADR 0006 (EPIC-004, gaia shader path) is rescheduled to M4 Render (MS-005).
  - ADR 0007 (EPIC-005, gpak container) is rescheduled to M3 Build (MS-004).
- [ ] The open questions in the contract (section 14) are closed.
- [ ] The Blood baseline is measured on one small scene and recorded.

## Out of scope

- Graphics, rendering and networking work (M2 onward).

## Risks

- Blood is pre-alpha and its i128 and FFI support are unverified until TASK-001 and TASK-004 finish.
