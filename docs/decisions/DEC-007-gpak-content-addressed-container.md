# DEC-007: A Gaia-owned streamable, content-addressed asset container

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** the project owner, who approved the research recommendations in the session that made this record
- **Research:** the core decisions research report (numerics, graphics, windowing, shaders, assets) and the
  Blood FFI, std and package checks recorded in [docs/vision/VISION.md](../vision/VISION.md), section 9
- **Items affected:** see the planning items linked from the ADR's milestone and the engine contract
- **ADR:** [docs/adr/0007-gpak-content-addressed-container.md](../adr/0007-gpak-content-addressed-container.md)

## Question

Assets must stream, deduplicate across packs, and be inspectable by agents without a binary viewer.

## Decision

Accepted as written in the ADR. The full rationale, options and consequences are in the ADR, and the binding rules
are in [docs/engine/CONTRACT.md](../engine/CONTRACT.md).
