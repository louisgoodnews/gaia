---
id: TASK-013
type: task
title: "Implement BLAKE3-256 in crates/core"
status: done
resolution: completed
priority: high
story: STORY-005
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0007-gpak-content-addressed-container.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-013: Implement BLAKE3-256 in crates/core

## Description

Implement BLAKE3-256 in Gaia, and pass the official BLAKE3 test vectors.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered in `crates/core`: `blake3_compress.blood` (the compression function), `blake3_hash.blood` (chunks, the tree of parent nodes, the root and the output), and `blake3_tests.blood`, which checks all 35 official BLAKE3 test vectors. Eighteen of them are multi-chunk inputs, up to 102,400 bytes, so the tree is exercised. A planted wrong hash fails the tests.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

TASK-014 no longer lists this task as a blocker. The hash it needs is in `crates/core`.
