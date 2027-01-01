---
id: TASK-036
type: task
title: "Correct the documents that still describe the position-writer fallback"
status: done
resolution: completed
priority: medium
story: STORY-022
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-026, GAP-021]
duplicate_of: null
references: [docs/engine/FAULT-PROCEDURE.md, docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: [7fcbad0315337bb8015757c6e58e901e1ee84fce]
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
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Acceptance criteria

- [x] The GAP-021 decision no longer describes the fallback, and records that GAP-026 dropped it.
- [x] docs/engine/LEDGER-FAULT-LOCALISATION.md no longer describes the fallback as current behaviour.
- [x] No other document describes the fallback as current behaviour.

## Resolution

Completed. The documents no longer describe the Position-writer fallback as the procedure. When a frame differs and no system digest does, the query returns that frame and names no system. GAP-026 is recorded as the decision that dropped it.

Files corrected:

- `docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md`
- `docs/engine/LEDGER-FAULT-LOCALISATION.md`
- `CHANGELOG.md`

`scripts/check.sh --fast` passed (374 tests). No code and no tests were changed. Option B's prototype note still records that its own query named the Position writer; that is not the procedure.
