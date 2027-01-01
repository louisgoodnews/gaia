# 0001. Write Gaia in Blood, and remove the Rust scaffolding

- **Status:** accepted. Decision record: [DEC-001](../decisions/DEC-001-replace-rust-with-blood.md).

## Context

Gaia was generated from the `agentic-starter-for-rust` template, which is a Rust project. Its code,
its rules, and its gate assumed Cargo, Clippy and rustfmt. Gaia is meant to be a 3D game engine written
in Blood, the systems language from Anomaly ([github.com/anomalyco/blood](https://github.com/anomalyco/blood)),
and its vision ([docs/vision/VISION.md](../vision/VISION.md)) depends on Blood's services, ownership and
code generation. Keeping Rust code beside Blood code would split the build, the rules and the reader's
attention, and the template's standard crates would have to be ported or maintained in two languages.

Blood is pre-alpha and has no backward compatibility before 1.0. Its release at the time of this decision
is 0.0.24. Its ownership checker has known gaps, and its cryptography and TLS are unaudited.

The template itself stays in Rust. This decision applies to Gaia only.

## Decision

1. Gaia is written in Blood. The compiler version is pinned to `0.0.24` in `workspace.blood`.
2. The Rust code from the template is removed: `Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`,
   `rustfmt.toml`, `src/`, `tests/`, `benches/`, `examples/`, the `cli`, `logging` and `debugging`
   crates, the per-item pages under `docs/src/`, the item-page template, `docs/rules/rust.md`, the
   standard-crates prompt and the new-project guide.
3. The layout is a Blood workspace: `workspace.blood` lists the members; `app/` holds the `gaia` app,
   with entry point `gaia.main`; `crates/core/` is the library `gaia.core`.
4. The gate (`scripts/check.sh`) runs `blood lint`, `blood check`, `blood test` (debug and release) and a
   debug `blood build` of the app, in place of the Cargo steps. The other steps stay: planning, project,
   template, merge, source, agents and the CI runner's own tests.
5. The source rules are kept where Blood can check them: a 150-line limit per `.blood` file, a `//` comment
   at the top of each file, and a `///` comment on each top-level item outside tests. The per-item Markdown
   pages and the `&mut self` check are removed. Blood's `blood show --docs` reads the `///` comments.
6. The Python scripts are kept. They do not depend on the language.
7. `docs/rules/blood.md` replaces `docs/rules/rust.md`.

## Consequences

Easier:

- One language for the engine, its tests and its tooling. The app and the library build with one command.
- Blood's incremental `check` and `test` keep the inner loop short, and `blood test` runs the tests that
  reach the files that changed.
- The capability mechanisms (`needs`, `provide`, `caps`) match the vision's module boundaries.

Harder:

- The compiler is pre-alpha. Each release may change the language, so the pin is updated in its own
  pull request through `blood rewrite`.
- The gate needs the `blood` command on the PATH. It fails with a message that says how to install it.
- The template's standard crates (`cli`, `logging`, `debugging`) are gone. The vision's modules replace
  them. If logging, crash reports or a command-line interface are needed, they are rebuilt as Blood
  packages under planning items, not ported.
- Cryptography and TLS from the standard library and `pkg/` are unaudited, so they are kept out of shipped
  builds until an ADR records an audit.
- The Rust habits that were checked by script, such as the ban on `&mut self` methods in inherent impls,
  are now review rules. They are in [docs/rules/blood.md](../rules/blood.md) and
  [docs/rules/principles.md](../rules/principles.md).
