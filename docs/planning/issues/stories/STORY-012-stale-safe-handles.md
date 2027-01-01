---
id: STORY-012
type: story
title: "Stale-safe handles"
status: backlog
resolution: null
epic: EPIC-012
priority: medium
milestone: MS-003
blocked_by: []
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
# STORY-012: Stale-safe handles

## Summary

Generational handles in the store: an index plus a generation, a stale-handle error in debug and release builds, and generation reuse on index recycling.

## Acceptance criteria

- [ ] A stale handle returns an error in debug and release builds.
- [ ] A recycled index has a new generation, and the old handle is refused.
- [ ] The lookup cost is measured and recorded.
