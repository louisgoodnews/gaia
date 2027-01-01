---
id: TASK-035
type: task
title: "Test the no-system path of the fault query"
status: done
resolution: completed
priority: medium
story: STORY-022
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-026]
duplicate_of: null
references: [docs/engine/FAULT-PROCEDURE.md, docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: [3bee569]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-035: Test the no-system path of the fault query

## Description

GAP-026 dropped the position-writer fallback. When a frame differs but no system digest does, the query returns that frame with no system named. That path was checked by reading the code, not by running it.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Acceptance criteria

- [x] A test runs the fault query on a frame where no system digest differs, and asserts the result names no system and the correct frame.
- [x] The test is part of the scene's test suite and runs in the gate.
- [x] The procedure record (docs/engine/FAULT-PROCEDURE.md) is checked against the tested behaviour.

## Resolution

Done in `3bee569`. `scripts/check.sh --fast` passed: lint, check, and 375 debug tests, including the new one. Behaviour did not change, so the fault-procedure documents were left for TASK-036. Not pushed.

`a frame whose state differs while no system digest does names that frame and no system` in `crates/scene/fault_tests.blood` builds two short ledgers whose kick and motion digests match, changes the state hash of frame 11 and of the later frame 12, and asserts `localise` names frame 11, names no system, and makes 3 calls. That matches sections 4 and 5 of `docs/engine/FAULT-PROCEDURE.md`: the first differing state hash, and no system when no digest differs. The position-writer fallback is not used.
