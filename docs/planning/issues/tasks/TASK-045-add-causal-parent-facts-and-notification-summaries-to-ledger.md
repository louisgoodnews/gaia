---
id: TASK-045
type: task
title: "Add causal parent facts and notification summaries to ledger"
status: done
resolution: completed
priority: medium
story: STORY-032
milestone: MS-009
blocked_by: []
blocks: [TASK-046, TASK-047]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/FRAME-LEDGER.md, crates/ledger/record.blood]
commits: [12f914e]
pull_requests: []
labels: [events, ledger]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-045: Add causal parent facts and notification summaries to ledger

## Description

Extend `crates/ledger` so emitted event facts carry deterministic `fact_id: u64` and optional `causal_parent: u64` fields, and each dispatch phase appends a `DispatcherEventNotification`-style outcome summary (event count, consumer list, typed error variants, and non-hashed `cost_ns`). Ensure wall-clock timing never enters the hashed state bytes.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `gaia.ledger` writes a causal fact stream beside format 3. `CAUSAL_FORMAT_VERSION` is 1. Each fact has a `fact_id` from `gaia.region.derive_fact_id` and an optional `causal_parent`. A dispatch summary records the outcome, and `cost_ns` and `budget_ns` are not written into the hashed bytes. Format 3 record sizes are unchanged. `query_lineage` is not part of this task. The full check passed on 12f914e.

## Notes

Preserves the structured outcome-tracking strength of `louisgoodnews/Dispatcher` inside `gaia.ledger`.
