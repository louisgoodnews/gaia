# Testing rules

## What must be tested

- New public behaviour MUST have a test in the same PR. *(review)*
- Every bug fix MUST include a regression test that fails before the fix and passes after it. The bug item links to that test in its `## Resolution` section. *(review)*
- Planning tooling (`scripts/planning/`) MUST have unit tests for its parsing and validation rules. *(script)*

## Where tests live

- Unit tests live in `foo_tests.blood` beside `foo.blood`, never inline in the source file. See [blood.md](blood.md#tests). *(review)*
- Integration tests of a package's public API live in the package's `tests/` folder. *(review)*
- Benchmarks are measured with `blood bench`, and a performance claim cites its result. *(review)*

## How to run them

- `scripts/check.sh` runs the full local gate: lint, check, tests in debug and release, the app build, and the script checks. It MUST pass before every commit. It is not run during work. *(review)*
- While working, run `scripts/check-changed.sh`. It lints, checks and tests only the Blood files that changed, and the tests that reach them, and runs the script checks their changes need. *(review)*
- Checks MUST be run over what was edited or changed, not over the whole workspace, until the commit. A change to a manifest widens the check to the workspace. *(review)*
- Tests MUST NOT depend on network access, wall-clock time, or the order in which they run. *(review)*
- Tests that write files MUST use a temporary directory and clean up after themselves. *(review)*
