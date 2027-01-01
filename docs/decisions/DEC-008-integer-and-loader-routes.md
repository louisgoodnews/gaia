# DEC-008: Integer product and Vulkan loader routes

- **Status:** accepted, with conditions
- **Date:** 2027-01-01
- **Decided by:** a decision agent, delegated by the project owner, who asked for the decision to be recorded as accepted at once
- **Research:** [GAP-002](../planning/issues/gaps/GAP-002-blood-i128-and-ffi-linking.md) and the probes recorded in
  [ADR 0003](../adr/0003-fixed-point-numerics.md) and [ADR 0004](../adr/0004-vulkan-through-owned-bindings.md)
- **Items affected:** GAP-002, TASK-001, TASK-004, TASK-005, TASK-006
- **ADR:** [ADR 0003](../adr/0003-fixed-point-numerics.md) and [ADR 0004](../adr/0004-vulkan-through-owned-bindings.md)

## Question

Which 64×64→128 product does Q32.32 use, given that Blood has no `i128`? And does Gaia load the Vulkan loader at
link time or at run time?

## Decision

1. **Product:** accepted with conditions. Gaia wraps `std.u64.mul_wide` (`hi` and `lo` fields). Blood has no `i128`.
2. **Loader:** accepted with conditions, as the permanent default route and not a stopgap. Gaia loads `libvulkan.so.1`
   with `dlopen` and `dlsym` from libc, and calls through `@indirect` services inside `provide { std.Unsafe }`.

## Conditions

1. All raw addresses and `@indirect` calls stay in one module of `crates/prometheus` (the loader). Each resolved
   pointer is wrapped in a typed, generated function before it leaves that module. The `std.Unsafe` grant is scoped to
   that crate.
2. A `dlsym` result of 0 is a typed missing-symbol error. `dlerror` is drained on every miss.
3. The generator emits every `@indirect` signature from `vk.xml`, with one test per entry point that checks the
   signature against the registry.
4. Before acceptance is final, re-probe the loader inside a non-entry function. The probe used `main`, and the
   `std/ffi` rule on non-`@indirect` declarations in `needs` must be checked for this shape.
5. The signed Q32.32 product is the unsigned wide product with sign corrections: subtract the other operand from `hi`
   when an operand is negative. It is tested against a reference model, including min×min, max×max, 0, ±1 and values near
   2^31. Overflow behaviour (trap or saturate) is defined in ADR 0003.
6. Runtime tests use a loader. CI runs them under lavapipe, and on the Arch Mesa and NVIDIA matrix in ADR 0004. The
   missing-loader and missing-symbol paths have GPU-free tests.

## Still unverified

- The signed 128-bit product wrapper. Only the unsigned 2^32 × 2^32 case is probed.
- Native backend versus LLVM output for `mul_hi`.
- Whether condition 4's rule allows the planned loader structure.
- Arch packaging: whether the NVIDIA driver installs its own `libvulkan.so.1` or only ICD JSON. Arch's
  `vulkan-icd-loader` is the expected provider, and this is unchecked on a machine.
- Which Arch package provides the unversioned `libvulkan.so` symlink. This decides whether a `-dev` link is ever available.
