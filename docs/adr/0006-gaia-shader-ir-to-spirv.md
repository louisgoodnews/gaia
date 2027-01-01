# 0006. A Gaia shader IR that compiles to SPIR-V

- **Status:** accepted. Decision record: [DEC-006](../decisions/DEC-006-gaia-shader-ir-to-spirv.md).

## Context

Shaders are part of the render path, and every shader the GPU runs must be reproducible and readable by agents.
SPIR-V is the stable artifact Vulkan consumes. Slang is a strong option, but it is a large external C++ compiler,
which conflicts with ADR 0002.

## Decision

Gaia defines a small typed shader IR with a regular text syntax, and compiles it directly to SPIR-V.

- The IR starts with vertex, fragment and compute. Mesh shaders follow after the subset is stable.
- Gaia writes a validator for the SPIR-V subset it emits. The Khronos validator may run in CI only as an external
  oracle, never as a shipped dependency. This use is a choice made in this ADR, and the owner may overrule it.
- A shader blob is content-addressed by the hash of the normalised IR, the compiler version, the target and the
  feature set, so the same input always produces the same output.
- Slang is not adopted. If the IR effort stalls, adopting Slang is a new ADR that names the dependency
  exception, and needs the owner's approval.

## Consequences

Easier: shaders are readable and diffable at the IR level, and caches are reproducible.

Harder: a correct SPIR-V backend is significant work; the narrow subset keeps it bounded. Driver bugs on emitted patterns
are possible, so a conformance corpus runs on Mesa and NVIDIA.
