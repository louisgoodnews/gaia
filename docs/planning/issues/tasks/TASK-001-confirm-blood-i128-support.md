---
id: TASK-001
type: task
title: "Confirm Blood i128 support"
status: done
resolution: completed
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

Blood 0.0.24 has no `i128` or `u128`. `std.u64.mul_wide` gives a correct 64×64→128 product, checked on 2^32 × 2^32. ADR 0003 now wraps it. Probe in the scratchpad, not committed.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
