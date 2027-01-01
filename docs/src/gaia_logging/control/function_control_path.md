# `control_path`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/control.rs:26`
- **Visibility:** `pub`

## Purpose

Returns the path of the control file inside a log directory.

## Parameters or fields

- `directory`: the log directory, which is the `directory` of the file sink.

## Returns

The path `<directory>/log-control.json`.

## Notes

Used by the cli through `write_control`, and by the poller in `spawn`.
