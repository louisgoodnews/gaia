---
id: STORY-032
type: story
title: "Causal lineage in the frame ledger"
status: backlog
resolution: null
priority: medium
epic: EPIC-028
milestone: MS-009
blocked_by: [STORY-031]
blocks: [STORY-033]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: [events, ledger, agents]
created: 2027-01-01
updated: 2027-01-01
---

# STORY-032: Causal lineage in the frame ledger

## User story

As an AI agent using `gaia.protocol`, I want every emitted event linked by `causal_parent` and summarized in `gaia.ledger`, so that I can trace why a simulation state diverged in one query.

## Acceptance criteria

- [ ] Given a multi-step causal chain (`Input -> Kick -> Velocity -> StateHash`), when queried through `gaia.protocol`, then the ledger returns the full ordered chain with outcome counts and any typed errors.
- [ ] Given two identical runs with different wall-clock timings, when their ledger state hashes are compared, then the hashes match byte-for-byte.

## Resolution

When closed: what was delivered. When dropped: why the story is no longer wanted.

## Notes

Part of `EPIC-028` (`MS-009`).
