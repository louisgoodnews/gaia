---
id: TASK-039
type: task
title: "Merge the slow-scene-tests change and reduce repeated fault runs"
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
# TASK-039: Merge the slow-scene-tests change and reduce repeated fault runs

## Description

Branch task/slow-scene-tests (d7dd781) reuses one hash buffer in run_with_ledger and has not been merged. The three fault tests each repeat 21 full 600-frame ledger runs, about 55 seconds each, and the full scene suite takes about 3 minutes 20 seconds.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] The d7dd781 change is merged, with the gate passing.
- [ ] The three fault tests share one run, or the repetition is measured and kept, with every assertion preserved.
- [ ] The full scene suite time is recorded before and after.

## Resolution

Not started.
