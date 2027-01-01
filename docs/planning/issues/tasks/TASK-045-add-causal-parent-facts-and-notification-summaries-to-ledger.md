---
id: TASK-045
type: task
title: "Add causal parent facts and notification summaries to ledger"
status: in-progress
resolution: null
priority: medium
story: STORY-032
milestone: MS-009
blocked_by: []
blocks: [TASK-046, TASK-047]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/FRAME-LEDGER.md, crates/ledger/record.blood]
commits: []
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
- [ ] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Code is committed and waiting for a wave. The gate has not been run. Causal fact stream only: `fact_id`, optional `causal_parent`, and a dispatch summary whose `cost_ns` and `budget_ns` are not hashed. Format 3 record sizes are unchanged. Not pushed.

## Notes

Preserves the structured outcome-tracking strength of `louisgoodnews/Dispatcher` inside `gaia.ledger`.
