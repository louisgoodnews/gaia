# `redact_arguments`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/redact.rs:41`
- **Visibility:** `pub(crate)`

## Purpose

Returns a copy of the command-line arguments in which the values of sensitive flags are replaced by the logging crate's placeholder, `<redacted>`.

## Parameters or fields

- `arguments`: the process arguments, in order.

## Notes

Handles `--name value`, where the next argument is the value, and `--name=value`, where the text after the first `=` is the value. Flag names stay visible. The exact short flag `-p` is treated as sensitive too. Positional arguments are copied unchanged. A sensitive flag at the end of the list has no value and is copied unchanged.
