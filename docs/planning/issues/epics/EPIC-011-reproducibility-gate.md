---
id: EPIC-011
type: epic
title: "Reproducibility gate"
status: done
resolution: completed
priority: medium
milestone: MS-004
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md]
commits: [f8d8849]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-011: Reproducibility gate

## Summary

Every build product is built twice and compared, and a difference names the differing input.

## Acceptance criteria

- [x] A build with an injected timestamp fails and names it; a clean build passes.
