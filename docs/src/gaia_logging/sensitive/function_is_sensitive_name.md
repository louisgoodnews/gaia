# `is_sensitive_name`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/sensitive.rs:21`
- **Visibility:** `pub`

## Purpose

Returns true when a field name is sensitive, using the built-in words and the extra words.

## Notes

Used by the redacting visitor and by the debugging crate's argument redaction.
