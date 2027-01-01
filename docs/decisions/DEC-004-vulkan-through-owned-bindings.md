# DEC-004: Vulkan through bindings Gaia generates and owns

- **Status:** superseded in its loader decision by [DEC-011](DEC-011-runtime-vulkan-loader.md)
- **Date:** 2027-01-01
- **Decided by:** the project owner, who approved the research recommendations in the session that made this record
- **Research:** the core decisions research report (numerics, graphics, windowing, shaders, assets) and the
  Blood FFI, std and package checks recorded in [docs/vision/VISION.md](../vision/VISION.md), section 9
- **Items affected:** see the planning items linked from the ADR's milestone and the engine contract
- **ADR:** [docs/adr/0004-vulkan-through-owned-bindings.md](../adr/0004-vulkan-through-owned-bindings.md)

## Question

Linux has one open graphics stack that every target driver implements: Vulkan, through the Khronos loader.

## Decision

Accepted as written in the ADR. The full rationale, options and consequences are in the ADR, and the binding rules
are in [docs/engine/CONTRACT.md](../engine/CONTRACT.md).
