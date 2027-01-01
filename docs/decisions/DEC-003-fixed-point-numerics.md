# DEC-003: Integer fixed-point for simulation state

- **Status:** superseded by [DEC-010](DEC-010-q32-product-and-overflow.md)
- **Date:** 2027-01-01
- **Decided by:** the project owner, who approved the research recommendations in the session that made this record
- **Research:** the core decisions research report (numerics, graphics, windowing, shaders, assets) and the
  Blood FFI, std and package checks recorded in [docs/vision/VISION.md](../vision/VISION.md), section 9
- **Items affected:** see the planning items linked from the ADR's milestone and the engine contract
- **ADR:** [docs/adr/0003-fixed-point-numerics.md](../adr/0003-fixed-point-numerics.md)

## Question

Deterministic simulation and rollback need bit-identical results on every machine.

## Decision

Accepted as written in the ADR. The full rationale, options and consequences are in the ADR, and the binding rules
are in [docs/engine/CONTRACT.md](../engine/CONTRACT.md).
