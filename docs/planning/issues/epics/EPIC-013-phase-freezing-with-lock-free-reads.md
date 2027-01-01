---
id: EPIC-013
type: epic
title: "Phase freezing with lock-free reads"
status: done
resolution: completed
priority: high
milestone: MS-003
blocked_by: [EPIC-012]
blocks: []
relates_to: [EPIC-014]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-013: Phase freezing with lock-free reads

## Summary

A read-only phase freezes the store, so its read path takes no locks. Ownership makes the region read-only for the length of the phase, so parallel readers need no locks and the compiler enforces the rule (vision 6.2). Depends on EPIC-012 for the handles it reads. Delivered by STORY-013.

## Acceptance criteria

- [x] A read-only phase performs no locking on its read path (vision 6.2, success test b).
- [x] A write inside a frozen phase is refused by the compiler, with a test that fails to build.
- [x] Parallel readers of a frozen phase return the same values as a serial run, checked over the M2 scene.
