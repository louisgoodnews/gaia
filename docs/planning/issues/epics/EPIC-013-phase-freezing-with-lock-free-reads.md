---
id: EPIC-013
type: epic
title: "Phase freezing with lock-free reads"
status: backlog
resolution: null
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

A read-only phase freezes the store, so its read path takes no locks.

## Acceptance criteria

- [ ] A read-only phase performs no locking on its read path (vision 6.2, success test (b)).
