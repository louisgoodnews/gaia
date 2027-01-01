---
id: GAP-002
type: gap
title: "Confirm Blood integer width and FFI loading route"
status: resolved
resolution: delivered
priority: high
area: docs
epic: null
story: null
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [TASK-001, TASK-004]
duplicate_of: null
references: [docs/adr/0009-q32-product-and-overflow.md, docs/adr/0004-vulkan-through-owned-bindings.md, docs/adr/0010-runtime-vulkan-loader.md, docs/engine/CONTRACT.md, docs/decisions/DEC-008-integer-and-loader-routes.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-002: Confirm Blood integer width and FFI loading route

## Current state

ADR 0009, since replaced by ADR 0009, assumed Blood may lack `i128`. ADR 0010, whose loader decision ADR 0010 replaces, assumed the Vulkan loader links by name. Probes on Blood 0.0.24 found:
- No `i128` or `u128` type. `std.u64.mul_wide` gives a tested 64×64→128 product (2^32 × 2^32 gives hi=1, lo=0).
- Linking `libvulkan` by name fails here: only `libvulkan.so.1` is installed, and `libs` and `ld_flags` refuse `-l:` and versioned names.
- `dlopen` and `dlsym` from libc work with no link flags, and resolve `vkEnumerateInstanceVersion`.
- Calling a resolved address needs an `@indirect` extern service. That probe was in progress when this gap was opened.

## Desired state

A confirmed integer route (Gaia wraps `std.u64.mul_wide`), and a confirmed loader route, recorded in ADRs 0009 and 0010 and the contract section 14. The Vulkan bindings must then load through the route that works on Arch.

## Notes

The probes are in the scratchpad and are not committed. TASK-001 and TASK-004 hold the work; a verified result closes this gap.
