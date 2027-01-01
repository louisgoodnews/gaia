# Blood rules

Blood rules apply on top of [code.md](code.md) and [principles.md](principles.md). Where a Blood rule
and a core principle disagree, the principle wins. The language reference is `blood guide language`,
and the rules below name the parts of Blood the project relies on.

## Toolchain

- The compiler version is pinned with `toolchain: "X.Y.Z"` in `workspace.blood`. Change the pin only in
  a pull request that says why, and that passes the full gate. *(review)*
- Blood is pre-alpha and has no backward compatibility before 1.0. A compiler upgrade goes through
  `blood rewrite --to X.Y.Z` (preview first, then `--apply`) in a pull request of its own. *(review)*
- Code MUST pass `blood lint`. *(script)*
- Code MUST pass `blood check`, which covers types and ownership. *(script)*
- The standard library's cryptography and TLS, and the `pkg/` packages built on them, are unaudited.
  They MUST NOT be used in a shipped build until an ADR records an audit. *(review)*

## Language

- Functions that can fail declare `fails { E }` and pass the failure on with `?`. Handle it with
  `catch` or `??`. A failure MUST NOT be dropped silently. *(review)*
- Library code MUST NOT trap on input it does not control. Indexing with `[i]` traps on a miss, so use
  `get_view` or `get_cloned` and handle the `None`. *(review)*
- A function that uses a host service declares it in `needs { ... }`, and its caller provides the
  service with `provide { ... }`. Behaviour that may vary is passed in this way, not read from a global. *(review)*
- Every package declares `caps` in its `package.blood`. A package with no host access uses `caps: []`. *(review)*
- FFI (`ffi`, `allow_ffi`, `allow_callbacks`) MUST NOT be added without an ADR. *(review)*
- Every `match` names every variant of the project's own enums. A `_` arm MUST NOT hide new variants. *(review)*
- Use `if x is .Some(v)` or `let .Some(v) = x else { return }` for early returns, rather than nesting. *(review)*
- Structs hold data and enums hold variants. Behaviour is a function over that data (principle 4). *(review)*
- Every top-level item is marked `pub` (exported) or `priv` (hidden). Leave no item unmarked. *(review)*

## Documentation and comments

- Every `.blood` file starts, after any blank lines, with a `//` comment that says what the file is
  for. *(script)*
- Every top-level item outside tests has a `///` comment. The comment says what the item does, what it
  returns, and when it fails. `blood show --docs` reads these comments. *(script, review)*
- Comments are `//` and `///` only. Block comments (`/* */`) are refused by the compiler. *(compiler)*
- Inline comments explain why a step is taken, not what it does (code.md). *(review)*

## Packages and workspace

- Each package has a `package.blood`. The root `workspace.blood` lists the members. *(review)*
- The app package is named as the project, lives in `app/`, and has the entry point `<project>.main`.
  Each library lives in `crates/<part>/` and is named `<project>.<part>`. `scripts/project/project.py check`
  enforces the names. *(script)*
- Every `.blood` file lies inside a package. *(script)*
- A namespace line matches the package it belongs to. *(compiler, review)*
- A dependency is a Blood package added with `blood pkg add`. Each new dependency, and each `caps` or
  `grants` entry it needs, is justified in the pull request description. *(review)*
- Dependencies are pinned in `package.lock`, which is committed. *(review)*

## Modules and files

- Every `.blood` file MUST NOT exceed 150 lines, counting comments, blank lines and tests. Split the file
  when it does. *(script)*
- Packages have no line limit. They grow by adding files, each within the limit. *(review)*
- Nesting: a function MUST NOT nest control blocks deeper than two levels (principle 1). *(review)*

The layout of a package is:

```text
workspace.blood          the members of the workspace
app/
├── package.blood        name, entry, deps and caps of the app
├── main.blood           the entry point
└── main_tests.blood     tests for main.blood
crates/
└── core/
    ├── package.blood    name "<project>.core", caps
    ├── lib.blood        the library's public items
    └── lib_tests.blood  tests for lib.blood
```

## Tests

- Tests for `foo.blood` live in `foo_tests.blood`, in the same package. *(review)*
- Test files are exempt from the `///` rule. *(script)*
- Tests that touch files, the clock or the environment use the test layers: `provide { std.sys.MemFs }`,
  `std.sys.Clock.Test` and `std.sys.Env.Test`. *(review)*
- Invariants that hold for many inputs use a property test, with `(seed: u64)` or `verify.property`. *(review)*
- Tests of the package from outside it live in the package's `tests/` folder. *(review)*

## Naming

- Types are `CamelCase`. Functions, variables and namespaces are `snake_case`. Constants are `SCREAMING_SNAKE_CASE`. *(review)*
- Conversions follow the `as_*` (borrow cheaply), `to_*` (allocate) and `into_*` (consume) pattern. *(review)*
- Getters do not use a `get_` prefix. Name the field instead. *(review)*

## Performance

- The compiler's own settings (`BLOOD_JOBS` for compiler workers, `BLOOD_THREADS` for task width) are
  recorded in [BUILDS.md](../agents/BUILDS.md) when a machine is shared. *(review)*
- A change to a hot path comes with `blood bench` results, or with a profile from `blood profile`. *(review)*
