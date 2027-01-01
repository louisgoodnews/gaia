---
id: TASK-036
type: task
title: "Correct the documents that still describe the position-writer fallback"
status: ready
resolution: null
priority: medium
story: STORY-022
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-026, GAP-021]
duplicate_of: null
references: [docs/engine/FAULT-PROCEDURE.md, docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-036: Correct the documents that still describe the position-writer fallback

## Description

GAP-026 dropped the position-writer fallback, but the GAP-021 decision and the ledger fault-localisation note still describe it.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] The GAP-021 decision no longer describes the fallback, and records that GAP-026 dropped it.
- [ ] docs/engine/LEDGER-FAULT-LOCALISATION.md no longer describes the fallback as current behaviour.
- [ ] No other document describes the fallback as current behaviour.

## Resolution

Not started.
