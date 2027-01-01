# Testing rules

## What must be tested

- New public behaviour MUST have a test in the same PR. *(review)*
- Every bug fix MUST include a regression test that fails before the fix and passes after it. The bug item links to that test in its `## Resolution` section. *(review)*
- Planning tooling (`scripts/planning/`) MUST have unit tests for its parsing and validation rules. *(script)*

## Where tests live

- Unit tests live in the module's `tests/` directory, never inline in the source file. See [rust.md](rust.md#modules-and-tests). *(review)*
- Integration tests of the public API live in the crate's root `tests/`. *(review)*
- Runnable examples live in `examples/` and MUST compile under `cargo test`. *(script)*
- Benchmarks live in `benches/`. *(review)*

## How to run them

- `scripts/check.sh` runs the full workspace check. It MUST pass before every commit. It is not run during work. *(review)*
- While working, run `scripts/check-changed.sh`. It checks only the files that changed, and only the packages and scripts they belong to. *(review)*
- Checks MUST be run over what was edited or changed, not over the whole workspace, until the commit. *(review)*
- Tests MUST NOT depend on network access, wall-clock time, or the order in which they run. *(review)*
- Tests that write files MUST use a temporary directory and clean up after themselves. *(review)*
