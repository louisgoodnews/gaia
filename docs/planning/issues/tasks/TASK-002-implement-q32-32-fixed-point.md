---
id: TASK-002
type: task
title: "Implement Q32.32 fixed-point"
status: done
resolution: completed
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

Delivered in `crates/core`: `fixed.blood` (add, sub, neg, mul, div, conversions), `fixed_sqrt.blood` (sqrt, an exact integer search over the 96-bit value raw × 2^32). Typed `FixedError` failures per ADR 0009. 168 cases in four test files, checked against an independent Python reference model (`math.isqrt` for sqrt). Commits: 38e872d, and the sqrt commit that follows it.

## Notes

Done: add, sub, neg, mul, div, from_int, from_raw and to_raw, in `crates/core/fixed.blood`. 106 cases in three test files, generated from an independent Python reference model. Overflow and division by zero are typed `FixedError` failures, per ADR 0009.

Sign handling: the signed product uses magnitudes and a sign, which gives the same result as the sign correction in ADR 0009. Square root fails with `NegativeRoot` for negative input.

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
