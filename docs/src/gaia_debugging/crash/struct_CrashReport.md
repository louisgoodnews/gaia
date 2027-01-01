# `CrashReport`

- **Kind:** struct
- **Crate:** `gaia_debugging`
- **Source:** `src/crash.rs:11`
- **Visibility:** `pub`

## Purpose

Everything a crash report records about one panic: the version, time, arguments, message,
location, logging configuration, recent log lines and backtrace.

## Parameters or fields

- `configuration`: the logging configuration, one `name: value` line per field.
- `recent_lines`: the last log lines, oldest first, with sensitive values already redacted by the
  logging sinks. The report writes them after the configuration and before the backtrace.
