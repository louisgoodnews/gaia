---
id: EPIC-028
type: epic
title: "Causal fact stream in the ledger"
status: backlog
resolution: null
priority: medium
milestone: MS-009
blocked_by: [EPIC-027]
blocks: [EPIC-029]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/FRAME-LEDGER.md, docs/planning/milestones/MS-008-m8-agent-control.md]
commits: []
pull_requests: []
labels: [events, ledger, agents]
created: 2027-01-01
updated: 2027-01-01
---

# EPIC-028: Causal fact stream in the ledger

## Summary

Unify event dispatch outcome notifications (inspired by `DispatcherEventNotification`) with `gaia.ledger` by recording deterministic `fact_id`, optional `causal_parent` links, typed errors, and non-hashed `cost_ns` summaries, and exposing causal-lineage queries over `gaia.protocol`.

## Acceptance criteria

- [ ] Every emitted fact in a simulation step carries a deterministic `fact_id` and optional `causal_parent`.
- [ ] `gaia.ledger` records outcome summaries (counts, typed errors, non-hashed `cost_ns`) without leaking wall-clock timestamps into state hashes.
- [ ] `gaia.protocol` exposes a causal-lineage query that traces `Input -> System -> Fact -> StateHash` in one lookup.

## Resolution

When closed: what was delivered. When dropped: why the work is no longer wanted.

## Notes

Implements Proposal B of `docs/vision/REPORT-004-causal-event-streams.md`.
