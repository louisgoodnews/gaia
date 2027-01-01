# `render_config`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/config.rs:11`
- **Visibility:** `pub(crate)`

## Purpose

Renders the logging configuration as `name: value` lines for a crash report, one line per field
in a fixed order.

## Parameters or fields

- `config`: the logging configuration in effect when the hook was installed.

## Returns

The text that `CrashReport::configuration` holds. A missing file sink is written as `file: none`,
so every report has the same set of lines.

## Notes

No field of `LogConfig` is secret today, so the values are written as they are. A field that holds a
secret must be redacted here before it is rendered, for sensitive field names.
