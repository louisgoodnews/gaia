---
id: EPIC-028
type: epic
title: "Causal fact stream in the ledger"
status: done
resolution: completed
priority: medium
milestone: MS-009
blocked_by: []
blocks: [EPIC-029]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/FRAME-LEDGER.md, docs/planning/milestones/MS-008-m8-agent-control.md]
commits: []
pull_requests: []
labels: [events, ledger, agents]
created: 2027-01-01
updated: 2027-01-02
---

# EPIC-028: Causal fact stream in the ledger

## Summary

Unify event dispatch outcome notifications (inspired by `DispatcherEventNotification`) with `gaia.ledger` by recording deterministic `fact_id`, optional `causal_parent` links, typed errors, and non-hashed `cost_ns` summaries, and exposing causal-lineage queries over `gaia.protocol`.

## Acceptance criteria

- [x] Every emitted fact in a simulation step carries a deterministic `fact_id` and optional `causal_parent`. (`TASK-045`)
- [x] `gaia.ledger` records outcome summaries (counts, typed errors, non-hashed `cost_ns`) without leaking wall-clock timestamps into state hashes. (`TASK-045`)
- [x] `gaia.protocol` exposes a causal-lineage query that traces `Input -> System -> Fact -> StateHash` in one lookup. (`TASK-046`)

## Resolution

Completed on `main` (`STORY-032`, `TASK-045`, `TASK-046`).

## Notes

Implements Proposal B of `docs/vision/REPORT-004-causal-event-streams.md`.
