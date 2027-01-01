# DEC-010: Q32.32 products through std.u64.mul_wide, and a defined overflow

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** the project owner's delegated decision process, recorded at the owner's request. The overflow choice (trap to a typed error) is the decision agent's and may be overruled.
- **Research:** [GAP-002](../planning/issues/gaps/GAP-002-blood-i128-and-ffi-linking.md), [DEC-008](DEC-008-integer-and-loader-routes.md), the TASK-001 probe
- **Items affected:** TASK-001, TASK-002
- **ADR:** [ADR 0009](../adr/0009-q32-product-and-overflow.md), which supersedes [ADR 0003](../adr/0003-fixed-point-numerics.md)

## Question

How is the 64×64→128 product built, since Blood has no `i128`, and what happens when a Q32.32 product overflows?

## Decision

Wrap `std.u64.mul_wide`. Correct the sign for signed operands. Overflow traps to a typed `Overflow` error, which the simulation records as a fault. Details and the unverified items are in ADR 0009.
