---
id: TASK-002
type: task
title: "Implement Q32.32 fixed-point"
status: in-progress
resolution: null
priority: high
story: STORY-001
milestone: MS-001
blocked_by: []
blocks: [TASK-003]
relates_to: []
duplicate_of: null
references: [docs/adr/0009-q32-product-and-overflow.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-002: Implement Q32.32 fixed-point

## Description

Implement the fixed type in crates/core with add, subtract, multiply (128-bit intermediate), divide and square root. Test against a reference model with property tests.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Done: add, sub, neg, mul, div, from_int, from_raw and to_raw, in `crates/core/fixed.blood`. 106 cases in three test files, generated from an independent Python reference model. Overflow and division by zero are typed `FixedError` failures, per ADR 0009.

Open: `sqrt` is not written yet, and the task stays in progress until it is. The signed product uses magnitudes and a sign, which gives the same result as the sign correction in ADR 0009, and is tested the same way.

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
