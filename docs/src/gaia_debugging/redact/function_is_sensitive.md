# `is_sensitive`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/redact.rs:14`
- **Visibility:** private

## Purpose

Returns true when a flag name, given without its leading dashes, contains a sensitive word.

## Parameters or fields

- `name`: the flag name without leading dashes.

## Notes

The comparison ignores ASCII case. A word inside a longer name also matches, so `--key-file` and `--credentials` are both treated as sensitive.
