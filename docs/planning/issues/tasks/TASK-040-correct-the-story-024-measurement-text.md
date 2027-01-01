---
id: TASK-040
type: task
title: "Correct the STORY-024 measurement text"
status: ready
resolution: null
priority: medium
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-029]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-040: Correct the STORY-024 measurement text

## Description

STORY-024's measurement describes the harness before the merge, which allocates a buffer per step. After the STORY-023 merge the loop reuses buffers.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] LEDGER-FAULT-LOCALISATION.md describes the merged harness, or says which harness each number came from.

## Resolution

Not started.
