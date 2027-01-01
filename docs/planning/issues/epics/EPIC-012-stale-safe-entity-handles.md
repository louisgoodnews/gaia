---
id: EPIC-012
type: epic
title: "Stale-safe entity handles"
status: backlog
resolution: null
priority: high
milestone: MS-003
blocked_by: []
blocks: []
relates_to: [EPIC-013, EPIC-014]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-012: Stale-safe entity handles

## Summary

The store's handles are generational, so a stale handle is refused in every build.

## Acceptance criteria

- [ ] A stale handle returns an error in debug and release builds (vision 6.2, success test (a)).
