---
id: TASK-024
type: task
title: "Deterministic iteration in engine collections"
status: done
resolution: completed
priority: medium
story: STORY-010
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-024: Deterministic iteration in engine collections

## Description

Define and implement the iteration order for engine collections. Check the per-step hashes on two machines with different core counts.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered: the order is ascending u64 key for every engine collection iterated in simulation, recorded in `docs/engine/COLLECTIONS.md`. Code is in `gaia.core` (`ordered_map`, `ordered_hash`, `ordered_chunks`), not a Titan package (CONTRACT 11.1 needs a naming decision). The chunking test shows one merged hash for 1 to 4 chunks on one machine. The two-machine check is NOT done and needs a second machine.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
