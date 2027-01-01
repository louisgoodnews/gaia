# gaia.shader

The Gaia shader compiler (ADR 0006, DEC-006, CONTRACT section 7). Shaders are written in Gaia's shader IR and compiled
directly to SPIR-V. Gaia's own validator checks every module it emits. The Khronos validator is not linked; it runs
only as a test oracle (`spirv-val`).

## The IR subset

One stage per source: `vertex main { ... }` or `fragment main { ... }`. Statements:

- `let NAME: f32|i32|vec4 = RHS`, where RHS is one operand, `A OP B` with OP one of `+ - * & <<`, `f32(A)` or `i32(A)`,
  or `vec4(A, B, C, D)`.
- `out position = NAME` (vertex stage, once) or `out INT = NAME` (fragment stage, at least one).
- An operand is a name, an integer literal (fits in i32) or a float literal such as `2.0`.
- The vertex stage has the builtin `vertex_index: i32`.

`samples.blood` holds the fullscreen triangle (vertex) and a solid colour (fragment) as examples.

## Pipeline

`lex` -> `parse` -> `check` -> `emit` gives the words of a module. `validate` checks any module, compiled or not,
against the subset: header, opcodes and word counts, section order, the types of every operand, the entry point,
the interface and the decorations.

## Files

- `lexer.blood`, `cursor.blood`, `parse.blood`, `parse_expr.blood`: source to `Program` (`ir.blood`).
- `check.blood`: names, types, literal ranges and stage outputs.
- `gen.blood`, `emit.blood`, `emit_body.blood`, `words.blood`, `spirv_ops.blood`: `Program` to words.
- `validate*.blood`: the validator, in four parts (walk and header, definitions, instructions, module and decorations).
- `*_tests.blood`: unit tests; the compiled samples are checked by `validate` and by `spirv-val`.
