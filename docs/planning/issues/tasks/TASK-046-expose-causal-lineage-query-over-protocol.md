---
id: TASK-046
type: task
title: "Expose causal lineage query over the protocol"
status: backlog
resolution: null
priority: medium
story: STORY-032
milestone: MS-009
blocked_by: [TASK-045]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, crates/protocol/dispatch.blood, crates/ledger/query.blood]
commits: []
pull_requests: []
labels: [events, protocol, agents]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-046: Expose causal lineage query over the protocol

## Description

Add a causal-lineage query function in `gaia.ledger` and a versioned command (with TOML schema and `lock.toml` update) in `gaia.protocol` so an agent can reconstruct the full `Input -> System -> Fact -> StateHash` chain from a single `fact_id` or diverging frame lookup.

## Definition of done

- [ ] Code implemented and protocol schema locked
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes (including `protocol` gate step)
- [ ] Docs updated if behaviour changed

## Resolution

When closed: what was delivered, with links to commits or PRs. When dropped: why.

## Notes

Follows the versioned schema conventions established in `EPIC-022` and `EPIC-023`.
