---
id: EPIC-022
type: epic
title: "Control protocol and versioning"
status: done
resolution: completed
priority: medium
milestone: MS-008
blocked_by: []
blocks: []
relates_to: [STORY-026]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-018-the-agent-control-milestone-has-draft-criteria-and-no-protoc.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-022: Control protocol and versioning

## Summary

Every command of the control protocol has a versioned request and response schema, and the schemas are checked in the gate. A client speaking an unknown version is refused, not guessed at. This is the base the other M8 epics build on.

## Acceptance criteria

- [x] Every protocol command has a version and a request and response schema.
- [x] The gate checks every schema, and fails when a command changes without a version bump.
- [x] A request with an unknown version is refused with an error, and the refusal is tested.
