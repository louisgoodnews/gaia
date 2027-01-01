---
id: TASK-022
type: task
title: "Frame ledger format"
status: done
resolution: completed
priority: high
story: STORY-009
milestone: MS-002
blocked_by: []
blocks: [TASK-023]
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-022: Frame ledger format

## Description

Define and implement the batched, hash-chained frame ledger record, with a query interface.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered in `crates/ledger` (gaia.ledger): a hash-chained record per batch of 60 frames with a query interface and chain verification that reports the first broken link (gap, previous hash or record hash). Format in `docs/engine/FRAME-LEDGER.md`. Measured: about 69 bytes a frame, about 4.1 KB a second at 60 fps, on the 4096-entity M1 scene. The 5 percent budget is a share of frame time and is not yet measured.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
