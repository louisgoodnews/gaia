# `format_of`

- **Kind:** function
- **Crate:** `gaia_cli`
- **Source:** `src/settings.rs:84`
- **Visibility:** private

## Purpose

Maps the command-line `LogFormat` to the logging crate's `Format`. The two enums are kept apart so
that the logging crate does not depend on `clap`.

## Parameters or fields

- `format`: the format the operator named.

## Returns

The matching `Format`, one for one.
