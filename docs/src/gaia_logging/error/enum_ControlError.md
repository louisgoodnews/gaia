# `ControlError`

- **Kind:** enum
- **Crate:** `gaia_logging`
- **Source:** `src/error.rs:59`
- **Visibility:** `pub`

## Purpose

A failure to read or write the control file that changes directives at runtime.

## Parameters or fields

- `Format(String)`: not a JSON object with a `directives` string, or it could not be encoded.
- `Directive(DirectiveError)`: the directives do not parse.
- `Io(std::io::Error)`: the file could not be read or written.

## Notes

Returned by `write_control` and `parse_control`.
