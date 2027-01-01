---
id: TASK-019
type: task
title: "Fixed-step loop in gaia.phoebe"
status: done
resolution: completed
priority: high
story: STORY-008
milestone: MS-002
blocked_by: []
blocks: [TASK-020]
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-019: Fixed-step loop in gaia.phoebe

## Description

Implement the fixed-step loop, the input log and a hash after each step.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered in `crates/phoebe` (gaia.phoebe): `World` (Q32.32 integer state), `Input`/`InputLog`, and a generic `step`/`run`/`replay` loop over a system function. The per-step hash is BLAKE3 over the whole world (not yet the incremental Merkle root of vision 6.3). `first_divergence` reports the first differing step. Tests cover determinism, replay from the recorded log, and divergence at step k.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
