# `parse_control`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/control.rs:36`
- **Visibility:** `pub`

## Purpose

Reads the rules that the text of a control file holds.

## Parameters or fields

- `text`: the contents of the control file.

## Returns

The rules, in the order the directives were written.

## Errors

Returns `ControlError::Format` for text that is not a JSON object with a `directives` string, and `ControlError::Directive` for directives that do not parse. The poller logs either one and keeps the last good directives.

## Notes

Accepts only the `directives` key.
