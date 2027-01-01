# Changelog

Changes to gaia. Add an entry under `[Unreleased]` for each user-visible change.

## [Unreleased]

### Added

- `docs/vision/VISION.md`: the proposed vision for Gaia, a 3D game engine written in Blood, with its
  architecture sketch, proposed approaches, risks, research basis and milestones.
- The Blood workspace: the `gaia` app (`app/`) and the `gaia.core` library (`crates/core/`), with tests.
- `docs/rules/blood.md`, the rules for Blood code, and ADR 0001 and DEC-001 for the change to Blood.

### Changed

- The local gate runs `blood lint`, `blood check`, `blood test` (debug and release) and a debug
  `blood build` in place of the Cargo steps. The changed-file check runs the Blood commands over the
  changed files.
- The source checks apply to `.blood` files: the 150-line limit, a `//` comment at the top of each file,
  and a `///` comment on each top-level item outside tests.
- The project name check reads the `package.blood` files.
- The rules, README, contributing guide, welcome page and agent build notes describe Blood.

### Removed

- The Rust scaffolding from the template: Cargo manifests and lock file, the toolchain and rustfmt files,
  `src/`, `tests/`, `benches/`, `examples/`, the `cli`, `logging` and `debugging` crates, and the
  per-item pages under `docs/src/`.
- `docs/rules/rust.md`, the standard-crates prompt, the new-project guide and the item-page template.
