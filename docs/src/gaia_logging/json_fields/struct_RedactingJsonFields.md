# `RedactingJsonFields`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/json_fields.rs:19`
- **Visibility:** `pub(crate)`

## Purpose

The field formatter of the JSON sink for span fields, including fields recorded later.

## Notes

Span fields are stored as JSON text, so the stored text never holds a sensitive value.
