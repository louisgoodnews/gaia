---
id: TASK-042
type: task
title: "Specify the event stream contract and ADR"
status: done
resolution: completed
priority: medium
story: STORY-031
milestone: MS-009
blocked_by: []
blocks: [TASK-043, TASK-048]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/adr/0011-causal-event-streams.md, docs/decisions/DEC-013-causal-event-streams.md, docs/engine/CONTRACT.md, docs/engine/SYSTEM-MANIFEST.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: [events, docs, adr]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-042: Specify the event stream contract and ADR

## Description

Write an ADR and companion specification defining `EventStream<T>` semantics: typed plain-data payloads, `frame` vs. `persistent` lifetimes, bounded capacity behavior (typed overflow error vs. ring drop), total deterministic tie-breaking order (`namespace_id`, `system_id`, `sequence`), and the boundary rule keeping classic dynamic `subscribe`/`dispatch` at cold edges (`gaia.theia`, hot-reload, `gaia.protocol`).

## Definition of done

- [x] ADR created under `docs/adr/` and matching DEC record under `docs/decisions/`
- [x] `EventStream<T>` manifest syntax documented in `docs/engine/SYSTEM-MANIFEST.md`
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. Created `docs/adr/0011-causal-event-streams.md` and `docs/decisions/DEC-013-causal-event-streams.md`, and updated `docs/engine/CONTRACT.md`, `docs/engine/SYSTEM-MANIFEST.md`, and `docs/engine/FRAME-LEDGER.md`.

## Notes

Prerequisite for implementing `EventStream<T>` (`TASK-043`) and writing its determinism/budget verification tests (`TASK-048`).
