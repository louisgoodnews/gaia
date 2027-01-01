---
id: TASK-045
type: task
title: "Add causal parent facts and notification summaries to ledger"
status: backlog
resolution: null
priority: medium
story: STORY-032
milestone: MS-009
blocked_by: [TASK-043]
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

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

When closed: what was delivered, with links to commits or PRs. When dropped: why.

## Notes

Preserves the structured outcome-tracking strength of `louisgoodnews/Dispatcher` inside `gaia.ledger`.
