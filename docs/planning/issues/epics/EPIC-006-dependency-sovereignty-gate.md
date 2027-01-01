---
id: EPIC-006
type: epic
title: "Dependency sovereignty gate"
status: done
resolution: completed
priority: high
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0002-dependency-sovereignty.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-006: Dependency sovereignty gate

## Summary

The gate rejects any workspace dependency that is not Gaia code or Blood's std.

## Acceptance criteria

- [x] The gate fails on a seeded third-party dependency and passes on the current workspace.
