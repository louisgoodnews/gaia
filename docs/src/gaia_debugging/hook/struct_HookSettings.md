# `HookSettings`

- **Kind:** struct
- **Crate:** `gaia_debugging`
- **Source:** `src/hook.rs:14`
- **Visibility:** `pub`

## Purpose

What the panic hook needs to know about the application.

## Parameters or fields

- `report_dir`: the directory for crash reports.
- `version`: the application version.
- `arguments`: the command-line arguments, stored with secret values redacted.
- `config`: the logging configuration, stored in full in each report. It must hold no secret values.
- `recent`: the recent log lines, copied into each report. It is the handle from the logging guard,
  so the lines are already redacted. A new, empty buffer records nothing.
