# `write_control`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/control.rs:52`
- **Visibility:** `pub`

## Purpose

Writes directives to the control file inside a log directory. The running process applies them on its next poll.

## Parameters or fields

- `directory`: the log directory. It must exist.
- `directives`: scope directives, checked before anything is written.

## Returns

The path of the file written.

## Errors

Returns `ControlError::Directive` when the directives do not parse, and `ControlError::Io` when the directory is missing or the file cannot be written.

## Notes

The file is written under `log-control.json.tmp` and renamed over the old one, so a poll never reads half of it. The cli `log set` command calls this.
