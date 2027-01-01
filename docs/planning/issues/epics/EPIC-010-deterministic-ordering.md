---
id: EPIC-010
type: epic
title: "Deterministic ordering"
status: ready
resolution: null
priority: medium
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-010: Deterministic ordering

## Summary

Engine collections have a defined iteration order, so output does not depend on the machine.

## Acceptance criteria

- [ ] Two machines with different core counts produce matching per-step hashes.
