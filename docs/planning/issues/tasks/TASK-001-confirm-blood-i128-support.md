---
id: TASK-001
type: task
title: "Confirm Blood i128 support"
status: ready
resolution: null
priority: high
story: STORY-001
milestone: MS-001
blocked_by: []
blocks: [TASK-002]
relates_to: []
duplicate_of: null
references: [docs/adr/0003-fixed-point-numerics.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-001: Confirm Blood i128 support

## Description

Write a probe package that multiplies two 64-bit values into a 128-bit result. If Blood has no i128, write the 64×64→128 routine from 32-bit halves and test it. Record the result in ADR 0003 and in the contract section 14.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
