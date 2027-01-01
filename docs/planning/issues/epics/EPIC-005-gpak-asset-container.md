---
id: EPIC-005
type: epic
title: "gpak asset container"
status: done
resolution: completed
priority: medium
milestone: MS-004
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0007-gpak-content-addressed-container.md]
commits: [cc77765, 2b033ec, 019f10c]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# EPIC-005: gpak asset container

## Summary

Assets are stored in a streamable, content-addressed container that agents can inspect.

## Acceptance criteria

- [x] A pack is written, read and inspected, and its chunks are named by BLAKE3-256 from Gaia's own implementation.

## Resolution

Completed. `gaia.core.blake3_256` names each chunk. `write_pack` writes a version-0 pack, `read_pack` reads it, and `gaia inspect` prints the index. Version 0 defines a chunk as one buffer per asset payload. Content-defined chunking remains GAP-014. Hot reload and the two-machine build hash stay on MS-004.
