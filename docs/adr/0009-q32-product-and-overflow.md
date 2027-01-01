# 0009. Q32.32 products through std.u64.mul_wide, and a defined overflow

- **Status:** accepted. Supersedes [ADR 0003](0003-fixed-point-numerics.md). Decision record: [DEC-010](../decisions/DEC-010-q32-product-and-overflow.md).

## Context

ADR 0003 chose Q32.32 fixed-point in `i64` for simulation state, and assumed a 128-bit intermediate might have to be
written by hand. TASK-001 checked Blood 0.0.24. It has no `i128` or `u128`. Its standard library has `std.u64.mul_wide`,
which returns a two-word `std.u64.Wide { hi, lo }` with no allocation. On 2^32 × 2^32 it returns `hi=1, lo=0`, which is
correct. GAP-002 and DEC-008 accepted this route, with conditions.

## Decision

1. Simulation state remains Q32.32 in `i64`, as ADR 0003 decided. Floats stay out of simulation state.
2. The 64×64→128 product is a Gaia routine in `crates/core` that wraps `std.u64.mul_wide`. It is the only place that
   widens an integer product.
3. The signed product is the unsigned wide product with sign corrections: if `a` is negative, subtract `b` from `hi`;
   if `b` is negative, subtract `a` from `hi`. The result is then shifted right by 32 bits.
4. **Overflow traps to a typed error.** If the Q32.32 result does not fit in `i64`, the operation fails with a named
   `Overflow` error. It never wraps or saturates silently. The simulation treats the error as a fault and records it in
   the frame ledger. This choice is made in this ADR, and the owner may overrule it.
5. Tests compare against a reference model, including min×min, max×max, 0, ±1, and values near 2^31.

## Consequences

Easier: no hand-written 128-bit type, and a well-defined overflow behaviour that agents can test and reproduce.

Harder: the sign correction and the overflow check are on the hot path, and both need measurement on the reference machine
against the speed budget. Until the signed wrapper has tests against the reference model, the signed path is unverified.

Not yet verified: the signed 128-bit wrapper (only the unsigned 2^32 × 2^32 case has been probed), and whether the native
backend or LLVM lowers `mul_hi` to a single instruction.
