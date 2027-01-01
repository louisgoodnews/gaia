---
id: EPIC-005
type: epic
title: "gpak asset container"
status: ready
resolution: null
priority: medium
milestone: MS-004
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0007-gpak-content-addressed-container.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-005: gpak asset container

## Summary

Assets are stored in a streamable, content-addressed container that agents can inspect.

## Acceptance criteria

- [ ] A pack is written, read and inspected, and its chunks are named by BLAKE3-256 from Gaia's own implementation.
