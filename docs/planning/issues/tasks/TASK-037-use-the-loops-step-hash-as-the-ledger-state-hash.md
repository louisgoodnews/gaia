---
id: TASK-037
type: task
title: "Use the loop's step hash as the ledger state hash"
status: ready
resolution: null
priority: medium
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-027]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-037: Use the loop's step hash as the ledger state hash

## Description

GAP-027 decided to adopt the loop's step hash as the ledger's state hash. The prototype cut the ledger cost from about 85 microseconds to about 0.5 per frame. Not yet in the code.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] The ledger's state hash is the loop's step hash, FORMAT_VERSION is bumped, and the layout doc is updated.
- [ ] The TASK-023 fault score stays at 20 of 20.
- [ ] The trace and hash equality tests are updated with a recorded reason, not weakened.

## Resolution

Not started.
