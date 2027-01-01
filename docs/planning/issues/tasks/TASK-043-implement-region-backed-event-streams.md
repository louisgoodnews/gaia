---
id: TASK-043
type: task
title: "Implement region-backed event streams"
status: done
resolution: completed
priority: medium
story: STORY-031
milestone: MS-009
blocked_by: []
blocks: [TASK-044, TASK-045]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, crates/region/region.blood, crates/phoebe/world.blood]
commits: [c6860fe, 90e6a03]
pull_requests: []
labels: [events, region]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-043: Implement region-backed event streams

## Description

Implement typed, append-only `EventStream<T>` buffers backed by `gaia.region` so emission appends plain-data structs in write phases and consumers observe frozen, read-only slices in subsequent read phases with zero heap allocations and no re-entrant callbacks. Keep every `.blood` file within the 150-line rule.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `gaia.region` has typed append-only `EventStream<T>` buffers: emit in a write phase, canonicalize in place by `(frame, namespace_id, system_id, sequence)`, and freeze a read-only slice for the next read phase. `FrozenStream.with_slice` keeps that slice inside the callback. `Frame` resets at `end_frame`; `Persistent` keeps its entries. Overflow is `Error` or `RingDrop`. The full check passed on 90e6a03.

`gaia.themis`, `tools/manifest`, `gaia.ledger`, and `query_lineage` are unchanged. Those are later tasks. `bash crates/region/compile_fail/run.sh` checks the frozen borrow the same way the store freeze does, and it is not part of the gate.

## Notes

Follows the ADR produced in `TASK-042`.
