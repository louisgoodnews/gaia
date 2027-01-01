---
id: TASK-040
type: task
title: "Correct the STORY-024 measurement text"
status: done
resolution: completed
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

- [x] LEDGER-FAULT-LOCALISATION.md describes the merged harness, or says which harness each number came from.

## Resolution

The STORY-024 section of LEDGER-FAULT-LOCALISATION.md now says which harness each number came from. The ledger run, its
base, the control and the digest costs were measured on the pre-merge harness (one hash buffer per step, STORY-023 not yet
merged). The 190.6 µs loop frame is the TASK-029 loop form, before STORY-023's loop-owned digests. No figure was changed.
The merged harness on origin/main (`step_into` with one buffer, loop-owned digests) has not been measured, so the ledger
cost, the share and the pass on that code are marked pending re-measurement. No code changed.
