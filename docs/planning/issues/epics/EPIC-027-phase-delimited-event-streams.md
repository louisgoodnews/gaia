---
id: EPIC-027
type: epic
title: "Phase-delimited event streams"
status: done
resolution: completed
priority: medium
milestone: MS-009
blocked_by: []
blocks: [EPIC-028, EPIC-029]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/SYSTEM-MANIFEST.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: [events, determinism]
created: 2027-01-01
updated: 2027-01-02
---

# EPIC-027: Phase-delimited event streams

## Summary

Deliver typed, append-only `EventStream<T>` buffers backed by `gaia.region` whose producers and consumers are declared in `gaia.themis` manifests, with deterministic topological ordering and zero heap allocations in the simulation loop.

## Acceptance criteria

- [x] An ADR specifies the `EventStream<T>` contract, lifetime rules (`frame` vs. `persistent`), and total tie-breaking order. (`TASK-042`)
- [x] `EventStream<T>` supports append during a write phase and frozen read-only slices during later read phases. (`TASK-043`)
- [x] `tools/manifest` rejects undeclared reads or writes on event streams. (`TASK-044`)

## Resolution

Completed on `main` (`STORY-031`, `TASK-042`, `TASK-043`, `TASK-044`).

## Notes

Implements Proposal A of `docs/vision/REPORT-004-causal-event-streams.md`.
