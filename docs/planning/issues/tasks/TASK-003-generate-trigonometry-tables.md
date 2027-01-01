---
id: TASK-003
type: task
title: "Generate trigonometry tables"
status: done
resolution: completed
priority: medium
story: STORY-001
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0009-q32-product-and-overflow.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-003: Generate trigonometry tables

## Description

Write a build step that generates sine and cosine tables in integer form, commits them as data, and records their hash.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered: `scripts/trig/gen_trig.py` generates `crates/core/trig_table.blood`, a 1025-entry Q32.32 sine table for a quarter turn. It uses exact 256-bit integer arithmetic, and it matches the correctly rounded float sine at every entry. `crates/core/trig.blood` gives `sin_turn` and `cos_turn` for 4096 steps per turn, using quarter-wave symmetry. Tests in `trig_tests.blood` check exact points, symmetry, wrapping and sin²+cos²≈1. The gate runs `gen_trig.py --check`. The digest is SHA-256 by decision. The generator is Python build tooling, and it must not depend on engine code, so it stays on the standard library's SHA-256. The engine's own hashing is BLAKE3 (TASK-013).

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
