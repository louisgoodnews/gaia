---
id: MS-003
type: milestone
title: "M3: Store"
status: done
target_date: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
created: 2027-01-01
updated: 2027-01-01
---
# MS-003: M3: Store

## Goal

The entity store with phase freezing passes the success tests in vision section 6.2.

## Exit criteria

- [x] The success tests in vision 6.2 pass: (a) stale handles error in debug and release (STORY-012); (b) a read-only phase takes no locks, and a write inside it is refused (STORY-013, with the compile-refusal check run by hand, not in the gate); (c) the frame-region reset is independent of object count against its matched control (STORY-014; absolute time still rises from about 28 ns to 36 to 53 ns at a million objects).

## Out of scope

- Neural passes.

## Risks

- Phase freezing may need changes to the ownership model.
