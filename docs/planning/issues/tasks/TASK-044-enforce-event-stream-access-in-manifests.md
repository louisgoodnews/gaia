---
id: TASK-044
type: task
title: "Enforce event stream access in manifests"
status: done
resolution: completed
priority: medium
story: STORY-031
milestone: MS-009
blocked_by: []
blocks: [TASK-047]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/SYSTEM-MANIFEST.md, tools/manifest/check.blood]
commits: [5f12b24]
pull_requests: []
labels: [events, manifests, tooling]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-044: Enforce event stream access in manifests

## Description

Extend `tools/manifest` (and `gaia.themis` declarations where needed) so system manifests declare `reads` and `writes` on event streams, and CI rejects undeclared stream access as well as ambiguous equal-priority ordering without a deterministic tie-breaker.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated (clean and violation fixtures)
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `tools/manifest` enforces rules 8 to 12: a manifest must declare each `EventStream<T>` it observes, a malformed stream token is rejected without a cascading `no-owner` or `undeclared-stream-*` error, and equal priorities need a distinct `(namespace_id, system_id)` tie-break. Fixtures `events_clean/` and `events_violations/` cover those cases. Names in `observed_reads` and `observed_writes` are not scanned for `no-owner`. `gaia.themis` is unchanged, so `EventCtx` stays specified and is not in the tree. `gaia.ledger` and `query_lineage` are not part of this task. The full check passed on 5f12b24.

## Notes

Builds on `TASK-021` manifest checking and `TASK-043` stream types.
