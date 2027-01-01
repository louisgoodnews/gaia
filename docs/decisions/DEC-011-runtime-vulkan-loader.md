# DEC-011: Load the Vulkan loader at run time

- **Status:** accepted, with conditions
- **Date:** 2027-01-01
- **Decided by:** the project owner's delegated decision process, recorded at the owner's request (see DEC-008)
- **Research:** [GAP-002](../planning/issues/gaps/GAP-002-blood-i128-and-ffi-linking.md), [DEC-008](DEC-008-integer-and-loader-routes.md), the TASK-004 probe
- **Items affected:** TASK-004, TASK-005, TASK-006
- **ADR:** [ADR 0010](../adr/0010-runtime-vulkan-loader.md), which supersedes the loader decision in [ADR 0004](../adr/0004-vulkan-through-owned-bindings.md)

## Question

Does Gaia link `libvulkan` at build time, or load it at run time?

## Decision

Load `libvulkan.so.1` at run time with `dlopen` and `dlsym` from libc, and call through `@indirect` services inside
`std.Unsafe`, confined to one module of `crates/prometheus`. Conditions, and the unverified items, are in DEC-008 and ADR 0010.
