---
id: EPIC-023
type: epic
title: "Observe and step over the protocol"
status: done
resolution: completed
priority: medium
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [STORY-027]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-018-the-agent-control-milestone-has-draft-criteria-and-no-protoc.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-023: Observe and step over the protocol

## Summary

An agent lists a running scene's systems and their manifests, steps the scene, and reads the frame ledger, using only the protocol and no engine internals.

## Acceptance criteria

- [x] An agent lists the systems and manifests of a running scene through the protocol.
- [x] An agent steps the scene through the protocol, and the result matches a direct run.
- [x] An agent reads frame ledger records through the protocol, and the result matches the ledger's own read.
