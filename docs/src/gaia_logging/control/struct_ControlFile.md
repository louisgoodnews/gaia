# `ControlFile`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/control.rs:19`
- **Visibility:** private

## Purpose

The JSON contents of the control file. It is one object with a `directives` string, in the same form as `LogConfig::directives`.

## Parameters or fields

- `directives`: scope directives such as `info,my_crate=debug`. Unknown fields are refused.

## Notes

Private: only `control` reads and writes it. `deny_unknown_fields` turns a misspelt key into a format error, so it is logged and ignored instead of silently doing nothing.
