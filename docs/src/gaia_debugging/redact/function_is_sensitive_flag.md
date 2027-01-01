# `is_sensitive_flag`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/redact.rs:30`
- **Visibility:** private

## Purpose

Returns true when a command-line flag carries a secret value and its value must be redacted.

## Parameters or fields

- `head`: the flag as written, with its leading dashes and without any `=value` part.

## Notes

The short flag `-p` is sensitive only by exact match, so `-p secret` is redacted. Other flags are checked with `is_sensitive` on their name without dashes.
