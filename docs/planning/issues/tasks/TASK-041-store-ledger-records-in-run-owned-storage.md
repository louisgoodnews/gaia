---
id: TASK-041
type: task
title: "Store ledger records in run-owned storage"
status: ready
resolution: null
priority: low
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-038, GAP-029]
duplicate_of: null
references: [docs/engine/FRAME-LEDGER.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-041: Store ledger records in run-owned storage

## Description

TASK-038 made the ledger's per-frame work allocate nothing: each frame's systems are stored inline. A full 600-frame run still makes about 134 allocations beyond setup, about 13 for each of its 10 sealed records, so the count grows with records. Store the records of a run in run-owned flat storage, so that a full run's allocations are the setup count only. Change the record storage, read_frame and records_in_range to read from it. The on-disk and hashed bytes must not change.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [ ] A full 600-frame ledger run allocates the setup count only, and the count does not grow with records.
- [ ] The record bytes and FORMAT_VERSION are unchanged; the trace digest and the fault score of 20 of 20 pass unchanged.
- [ ] Any change to the expected allocation count is recorded with its reason in the test.

## Resolution

Not started.
