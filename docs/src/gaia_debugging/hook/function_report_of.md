# `report_of`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/hook.rs:50`
- **Visibility:** `pub`

## Purpose

Builds the crash report for one panic from the information the hook receives.

## Notes

The backtrace is captured here, inside the hook, so it shows the frames of the panic.

The arguments come from `report_arguments`, so secret values never reach the report file.

The recent lines are a snapshot of the logging buffer, taken when the report is built. They hold
only redacted text, because the logging sinks redact before the buffer receives a line.
