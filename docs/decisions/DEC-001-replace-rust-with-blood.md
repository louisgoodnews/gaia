# DEC-001: Write Gaia in Blood, and remove the Rust scaffolding

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** the project owner, in the session that made this change
- **Research:** the Blood language and engine searches recorded in [docs/vision/VISION.md](../vision/VISION.md),
  section 9; the Blood repository's README and its agent guide, read with the `blood guide` command of
  Blood 0.0.24; and the gate and script inventory of this repository
- **Items affected:** none; the planning system has no items yet
- **ADR:** [docs/adr/0001-replace-rust-with-blood.md](../adr/0001-replace-rust-with-blood.md)

## Question

Should Gaia keep the Rust scaffolding from the template, or be written in Blood now?

## Options

1. **Keep Rust and add Blood later.** The template's crates and gate keep working, at the cost of two
   languages and a migration later.
2. **Replace the Rust scaffolding with Blood now.** One language from the start, at the cost of a
   pre-alpha compiler and the loss of the template's standard crates.

## Decision

Option 2. Gaia is written in Blood 0.0.24, and the Rust code is removed. The full decision and its
consequences are in [ADR 0001](../adr/0001-replace-rust-with-blood.md).

## Rationale

The vision for Gaia depends on Blood's mechanisms: `needs` and `provide` for services, ownership for phase
borrows, and code generation for hashing. Those mechanisms are confirmed in Blood's own guide. The owner
accepted the language's pre-alpha status and its unaudited cryptography as risks, with the mitigations in
[ADR 0001](../adr/0001-replace-rust-with-blood.md). The template stays in Rust, so other projects built from it
are unaffected.

## Consequences

- The gate, the rules and the agent docs describe Blood. See the changes in `scripts/ci/`, `scripts/source/`,
  `scripts/project/`, `scripts/check-changed.sh` and `docs/rules/blood.md`.
- Per-item documentation pages are no longer required. The `///` comments are the reference.
- The template's standard crates are not recreated. Any logging, crash-report or command-line support is
  planned as new work.
