# `report_arguments`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/hook.rs:68`
- **Visibility:** `pub(crate)`

## Purpose

Returns the command-line arguments that a crash report records, with secret values redacted.

## Parameters or fields

- `settings`: the hook settings that hold the process arguments.

## Notes

Used by `report_of`. A test in `src/hook/tests/mod.rs` checks that a written report does not contain a secret passed on the command line.
