---
id: TASK-046
type: task
title: "Expose causal lineage query over the protocol"
status: done
resolution: completed
priority: medium
story: STORY-032
milestone: MS-009
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, crates/protocol/dispatch.blood, crates/ledger/query.blood]
commits: [3bb283e]
pull_requests: []
labels: [events, protocol, agents]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-046: Expose causal lineage query over the protocol

## Description

Add a causal-lineage query function in `gaia.ledger` and a versioned command (with TOML schema and `lock.toml` update) in `gaia.protocol` so an agent can reconstruct the full `Input -> System -> Fact -> StateHash` chain from a single `fact_id` or diverging frame lookup.

## Definition of done

- [x] Code implemented and protocol schema locked
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes (including `protocol` gate step)
- [x] Docs updated if behaviour changed

## Resolution

Completed. `gaia.ledger` walks stored causal parents: `find_fact`, `lineage_of` (root first), `frame_lineage`, and `first_causal_divergence` on sealed causal hashes. A missing fact, a missing parent, or a repeated `fact_id` stops the walk. `cost_ns` and `budget_ns` are not read. `gaia.protocol` serves `query_lineage` version 1 under the existing `read_frames` right. `fact_id` 0 selects a sealed frame. Any other id walks that fact. The response is one link at `index`, including that frame's state hash. Format 3 is unchanged. The ledger package passed 90 tests and the protocol package passed 39 on 3bb283e. The full check is recorded on the close commit.

## Notes

Follows the versioned schema conventions established in `EPIC-022` and `EPIC-023`.
