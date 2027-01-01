---
id: STORY-004
type: story
title: "Shader compiler"
status: done
resolution: completed
priority: medium
epic: EPIC-004
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: []
commits: [02dd479]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-004: Shader compiler

## Summary

IR subset, SPIR-V emission and validation.

## Acceptance criteria

- [x] The epic's acceptance criteria for this part are met.

## Resolution

Delivered the Gaia shader path in the new package `gaia.shader` (`crates/shader`, see its README):

- IR subset: `vertex` and `fragment` stages, `let` statements with `+ - * & <<`, casts between i32 and f32,
  a `vec4` constructor, and `out` statements. Sources are written in the IR, not GLSL, HLSL or WGSL.
- Compiler: lexer, parser, checker (names, types, literal ranges, stage outputs) and SPIR-V emitter, which returns
  a module of words.
- Gaia's validator for the emitted subset: header, opcodes and word counts, section order, operand types, the entry
  point, its interface and the decorations.

Evidence:

- The fullscreen triangle (`fullscreen_vertex_src` in `crates/shader/samples.blood`) compiles to a 143-word module.
  `validate` accepts it, and `spirv-val --target-env vulkan1.0` accepts it. The disassembly shows the expected
  vertices (-1,-1), (3,-1), (-1,3) from the vertex index.
- The solid fragment stage (`solid_fragment_src`) compiles to a module that `validate` and `spirv-val` accept.
- `BLOOD_NO_VERDICT_CACHE=1 blood test crates/shader`: 31 passed, 0 failed. The negative tests cover ten checker
  mistakes and seven validator corruptions (magic, short module, unknown opcode, truncated instruction, wrong storage
  class, entry point not named main, missing OriginUpperLeft). Compiling the same source twice gives the same words.
- `blood lint crates/shader`: 0 findings. `blood check`: ok. Every file is at most 150 lines, and every top-level
  item outside tests has a `///` comment.
- `scripts/check.sh --fast`: all local CI checks passed.

Toolchain:

- Blood 0.0.24: `blood check`, `blood test`, `blood lint`.
- SPIRV-Tools v2025.1 (`spirv-val`, `spirv-dis`), from the Ubuntu package archive, run by hand as an external oracle
  (ADR 0006). It is not linked, and it is not part of the gate.

Not verified:

- No GPU or driver run (Mesa or NVIDIA, the conformance corpus in ADR 0006). The stages have not been executed.
- Mesh and compute stages, and debug names, are not in the subset.
- The `spirv-val` check is manual. It is not yet a CI step.
