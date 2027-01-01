# `__invariants_enabled`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/invariant.rs:8`
- **Visibility:** `pub` (hidden from rustdoc; used by the `invariant!` macro)

## Purpose

Reports whether invariant checks are active for this build of the debugging crate.

## Notes

The value is `true` in debug builds, and in release builds when this crate's `invariants` feature
is on. It is evaluated when this crate is compiled, not in the crate that calls `invariant!`, so
enabling the feature on this crate is what turns the checks on for every caller. It is not part of
the supported API and may change.
