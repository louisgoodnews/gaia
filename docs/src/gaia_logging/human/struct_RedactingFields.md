# `RedactingFields`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/human.rs:15`
- **Visibility:** `pub(crate)`

## Purpose

The field formatter of the human sinks, for event and span fields.

## Notes

Non-sensitive fields go through the stock default visitor, so the output is unchanged.
