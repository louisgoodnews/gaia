# `RedactingJsonEvent`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/json_event.rs:22`
- **Visibility:** `pub(crate)`

## Purpose

The JSON event formatter. It writes the stock line, with event fields redacted.

## Notes

Writes the keys timestamp, level, fields, target, span and spans, in the stock order.
