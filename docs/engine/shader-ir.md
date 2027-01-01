# Shader IR subset

This page is the text syntax for [TASK-010](../planning/issues/tasks/TASK-010-specify-the-shader-ir-subset.md).
It is the shader source [ADR 0006](../adr/0006-gaia-shader-ir-to-spirv.md) requires: a small typed IR in text,
compiled directly to SPIR-V. A shader is this text and nothing else. GLSL, HLSL, WGSL, and Slang are not
shader source (contract section 7).

No package in this repository parses or emits the IR yet. The SPIR-V version, the binary layout, and the
emitter are [TASK-011](../planning/issues/tasks/TASK-011-emit-and-validate-spir-v.md). This page does not
choose them.

The grammar below is closed. A file that does not match it is not this subset. Mesh-shader syntax is not
specified: ADR 0006 defers mesh shaders until this subset is stable. Geometry, tessellation, and ray
tracing are not stages of this subset.

## Types

Shaders in this subset use IEEE-754 binary32 `f32` and two's-complement `i32`. Contract section 4 binds
Q32.32 to simulation state. It does not bind shader text, so this subset does not use it. Fixed-point
shaders are out of scope.

| Type | Meaning |
|---|---|
| `f32` | One IEEE-754 binary32 value. |
| `i32` | One two's-complement 32-bit integer. |
| `vec4` | Four `f32` values, in order `x`, `y`, `z`, `w`. |

`add` and `mul` on `f32` are IEEE-754 binary32 addition and multiplication (round-to-nearest, ties to
even). On `i32` they wrap modulo 2^32. On `vec4` they apply to each component. There is no other
arithmetic.

## Lexical grammar

Source is UTF-8 with no byte-order mark. These bytes are not tokens and are not allowed outside a
comment: any byte above U+007F, and the ASCII controls other than tab, line feed, and carriage return.
The allowed whitespace bytes are space (U+0020), tab (U+0009), line feed (U+000A), and carriage return
(U+000D).

A comment is `//` and then every following byte through, but not including, the next line feed or
carriage return. A comment separates tokens the way whitespace does. It has no nest and no block form.
`/*` is two ordinary characters and is not a comment.

Tokens are taken by longest match. Between tokens there is zero or more whitespace or comments. Two
tokens that are both a keyword, an identifier, or a literal need at least one whitespace byte or
comment between them. Punctuation does not.

Notation for both grammars: a quoted spelling is a terminal, a bare name is a rule, `|` separates
alternatives and binds less tightly than juxtaposition, `[ x ]` means `x` is optional, and `{ x }`
means zero or more copies of `x`. A range `"A"…"Z"` is those letters.

```text
keyword   = "shader" | "vertex" | "fragment" | "compute" | "in" | "out" | "local_size"
          | "add" | "mul" | "vec4" | "f32" | "i32"
ident     = letter { ( letter | digit | "_" ) }
letter    = "A"…"Z" | "a"…"z" | "_"
digit     = "0"…"9"
int-lit   = [ "-" ] digit { digit }
float-lit = [ "-" ] digit { digit } "." digit { digit }
punct     = "{" | "}" | "(" | ")" | ":" | ";" | "=" | "." | ","
```

An `ident` is not a keyword. The `.` in `float-lit` is a dot character, one token with the digits.

`float-lit` wins over `int-lit` when a dot and a digit follow the digits. `1.0` is one float token.
`1.` and `.5` are not literals. A leading `+` is not part of a literal. There is no hex literal and no
exponent. Digits are decimal, never octal: the token `01` has value one.

An `int-lit` is illegal when its decimal value is outside `-2147483648` … `2147483647`. A `float-lit`
is illegal when rounding to binary32 overflows to infinity. `-0` is integer zero. `-0.0` is binary32
negative zero.

An identifier has no maximum length. Keywords and punctuation are case-sensitive. `Vertex` is an
identifier, not a stage.

## Syntax

A file is one shader. Only whitespace and comments may sit before or after it. The identifier after
the stage is the shader's name and its entry point. Spaces between tokens in this grammar are not
source spaces; they mark token boundaries. The notation is the one above. `decl { decl }` and
`output-write { output-write }` each require at least one.

```text
file         = shader
shader       = "shader" stage ident "{" decl { decl } output-write { output-write } "}"
stage        = "vertex" | "fragment" | "compute"
decl         = local-size | input | output
local-size   = "local_size" int-lit "," int-lit "," int-lit ";"
input        = "in" ident ":" type ";"
output       = "out" ident ":" type ";"
type         = "f32" | "i32" | "vec4"
output-write = ident "=" expr ";"
expr         = primary [ swizzle ]
swizzle      = "." ident
primary      = ident
             | int-lit
             | float-lit
             | "add" "(" expr "," expr ")"
             | "mul" "(" expr "," expr ")"
             | "vec4" "(" expr "," expr "," expr "," expr ")"
```

The named operations are only these:

| Name | Form | Result |
|---|---|---|
| `add` | `add(a, b)` | Same type as `a` and `b`. |
| `mul` | `mul(a, b)` | Same type as `a` and `b`. |
| swizzle | `e.x`, `e.y`, `e.z`, `e.w`, or `e` and then four of those letters | One component is `f32`. Four are `vec4`, in the written order. |
| output write | `name = expr ;` | Writes the `out` named `name`. There is no `return`. |

`vec4(a, b, c, d)` builds a `vec4` from four `f32` values. It is the constructor for that type, not a
fifth arithmetic operation. A swizzle identifier must be exactly one of `x`, `y`, `z`, `w`, or exactly
four of those letters. `.xy` and `.xyz` are not swizzles. The base of a swizzle must already have type
`vec4`. There is no second swizzle: `e.x.y` does not match `expr`.

No other statement exists. There is no call except `add`, `mul`, and the `vec4` constructor, no branch,
no loop, no local name, and no texture or image load. A value that is not an `in` lives only inside the
expression that uses it.

## Name and type rules

Declarations come before output writes, as the grammar orders them. The rules that accept or reject a
parsed shader are:

1. Declaration names are unique. The shader's own name is not a declaration and may match one.
2. A vertex or fragment shader has no `local_size`. A compute shader has exactly one.
3. Each `local_size` number is an `int-lit` whose value is at least 1. Whether a device accepts that
   size is the emitter's check (TASK-011), not a second syntax.
4. A vertex shader has an `out` named `position` of type `vec4`. That out is the clip-space position.
5. A fragment shader has an `out` named `colour` of type `vec4`. That out is the colour of attachment 0.
6. Every `out` is the left-hand side of exactly one output write. The left-hand side is not an `in`.
7. An identifier in an expression names an `in`. It does not name an `out` or the shader.
8. The expression of an output write has the `out`'s type.
9. `add` and `mul` take two operands of one type, and that type is `f32`, `i32`, or `vec4`.
10. Each argument of `vec4(...)` is `f32`.
11. `in` locations are 0, 1, 2, … in declaration order. `out` locations are the same, skipping the
    vertex `position` out and the fragment `colour` out, which are the builtins above rather than
    numbered locations.
12. On a compute shader, each `in` and each `out` is a buffer of that type. The binding is its index
    among declarations of that direction, from 0. The invocation reads and writes the element at the
    linear global id `x + dx * (y + dy * z)`, where `(x, y, z)` is the invocation id and `(dx, dy, dz)`
    is the dispatch size. The dispatch size is not written in the shader.
13. A vertex `in` is a per-vertex attribute. A fragment `in` is interpolated with perspective
    correction. This subset has no flat or no-perspective qualifier.

## Examples

Each block is a whole shader file. All three match the grammar and the rules above.

### `copy_position`

A vertex shader that copies a position.

```gaia-ir
shader vertex copy_position {
  in position_in: vec4;
  out position: vec4;
  position = position_in.xyzw;
}
```

### `write_colour`

A fragment shader that writes a colour.

```gaia-ir
shader fragment write_colour {
  in tint: vec4;
  out colour: vec4;
  colour = mul(tint, vec4(1.0, 0.0, 0.0, 1.0));
}
```

### `add_one`

A compute shader that adds one to an element.

```gaia-ir
shader compute add_one {
  local_size 1, 1, 1;
  in element: i32;
  out element_out: i32;
  element_out = add(element, 1);
}
```

## Content hash

A compiled shader is content-addressed by the hash of the normalised IR, the compiler version, the
target, and the feature set, in that order (ADR 0006, contract 7.4). The hash is BLAKE3-256 from
`gaia.core.blake3_256` (`crates/core/blake3_hash.blood`, `blake3_256`). The algorithm is fixed.

Normalise the shader text before hashing it:

1. Reject the text if it is not UTF-8 or if it begins with U+FEFF.
2. Replace every CRLF pair with one LF, then replace every remaining CR with LF.
3. Delete every space or tab that is immediately before an LF, and every space or tab at the end of
   the text. Repeat until none remain. Spaces and tabs that are not at the end of a line stay.
   Comments and blank lines stay.
4. While the text ends with two LF bytes, delete one. If it does not end with LF, append one. The
   empty text becomes a single LF.

The other three inputs are UTF-8 strings, with no newline rule of their own. A compiler of this
specification uses these strings:

| Input | UTF-8 string |
|---|---|
| compiler version | `shader-ir-1` |
| target | `vulkan` |
| feature set | the empty string |

This subset has no selectable features, so the feature set is empty. Mesh is not encoded as a feature.
A grammar change changes the compiler version string.

Each input is length-prefixed with its byte length as an unsigned 64-bit little-endian integer, then
the bytes. Length 1 is the eight bytes `01 00 00 00 00 00 00 00`. The hashed message is those four
prefixed fields concatenated:

```text
u64le(len(normalised IR))  || normalised IR
u64le(len(version))        || version
u64le(len(target))         || target
u64le(len(feature set))    || feature set
```

`blake3_256` of that message is the shader's content id. The same four inputs always produce the same
32 bytes.

## Not in this subset

- Mesh-shader syntax. ADR 0006 defers it until this subset is stable. The renderer still needs a path
  without mesh shaders (contract 5.3).
- Geometry, tessellation, and ray tracing.
- The SPIR-V version, the words the validator accepts, and the emitter. Those are TASK-011. Gaia's
  validator checks what that emitter writes. The Khronos validator may run in CI only as an external
  oracle and is not shipped (ADR 0006, contract 7.3).
- Fixed-point shaders, as section Types says.
- A Blood package. This task is the text, not a parser.
