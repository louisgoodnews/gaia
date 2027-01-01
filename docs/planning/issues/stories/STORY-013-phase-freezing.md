---
id: STORY-013
type: story
title: "Phase freezing"
status: backlog
resolution: null
epic: EPIC-013
priority: medium
milestone: MS-003
blocked_by: [STORY-012]
blocks: []
relates_to: []
duplicate_of: null
references: []
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-013: Phase freezing

## Summary

The freeze of a read-only phase: the store is borrowed read-only for the phase, parallel readers take no locks, and a write inside the phase does not compile.

## Acceptance criteria

- [ ] A read-only phase performs no locking on its read path.
- [ ] A write inside a frozen phase fails to compile, with a compile-fail test.
- [ ] Parallel readers match a serial run over the M2 scene.
