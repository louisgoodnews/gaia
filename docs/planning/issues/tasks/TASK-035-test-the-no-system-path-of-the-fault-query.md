---
id: TASK-035
type: task
title: "Test the no-system path of the fault query"
status: ready
resolution: null
priority: medium
story: STORY-022
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-026]
duplicate_of: null
references: [docs/engine/FAULT-PROCEDURE.md, docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-035: Test the no-system path of the fault query

## Description

GAP-026 dropped the position-writer fallback. When a frame differs but no system digest does, the query returns that frame with no system named. That path was checked by reading the code, not by running it.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] A test runs the fault query on a frame where no system digest differs, and asserts the result names no system and the correct frame.
- [ ] The test is part of the scene's test suite and runs in the gate.
- [ ] The procedure record (docs/engine/FAULT-PROCEDURE.md) is checked against the tested behaviour.

## Resolution

Not started.
