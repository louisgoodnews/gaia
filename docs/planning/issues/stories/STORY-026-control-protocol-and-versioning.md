---
id: STORY-026
type: story
title: "Control protocol and versioning"
status: backlog
resolution: null
priority: medium
epic: EPIC-022
milestone: MS-008
blocked_by: []
blocks: []
relates_to: [EPIC-022]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-026: Control protocol and versioning

## Summary

Versioned protocol schemas and the gate check.

## Acceptance criteria

- [ ] Every protocol command has a version and a request and response schema.
- [ ] The gate checks every schema, and fails when a command changes without a version bump.
- [ ] A request with an unknown version is refused with an error, and the refusal is tested.
