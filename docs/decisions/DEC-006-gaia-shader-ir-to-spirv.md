# DEC-006: A Gaia shader IR that compiles to SPIR-V

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** the project owner, who approved the research recommendations in the session that made this record
- **Research:** the core decisions research report (numerics, graphics, windowing, shaders, assets) and the
  Blood FFI, std and package checks recorded in [docs/vision/VISION.md](../vision/VISION.md), section 9
- **Items affected:** see the planning items linked from the ADR's milestone and the engine contract
- **ADR:** [docs/adr/0006-gaia-shader-ir-to-spirv.md](../adr/0006-gaia-shader-ir-to-spirv.md)

## Question

Shaders are part of the render path, and every shader the GPU runs must be reproducible and readable by agents.

## Decision

Accepted as written in the ADR. The full rationale, options and consequences are in the ADR, and the binding rules
are in [docs/engine/CONTRACT.md](../engine/CONTRACT.md).
