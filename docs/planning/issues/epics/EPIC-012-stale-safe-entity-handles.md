---
id: EPIC-012
type: epic
title: "Stale-safe entity handles"
status: done
resolution: completed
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

Entities are generational handles: an index plus a generation. A handle to a removed entity is detected at use and returns an error, never another entity's data. This is a library pattern checked at run time, because the language's ownership model does not track handle validity (vision 6.2). Delivered by STORY-012.

## Acceptance criteria

- [x] A stale handle returns an error in a debug build (vision 6.2, success test a).
- [x] A stale handle returns an error in a release build (vision 6.2, success test a).
- [x] A reused index gets a new generation, so the old handle cannot reach the new entity.
- [x] The check costs a measured amount per lookup, recorded in the story.
