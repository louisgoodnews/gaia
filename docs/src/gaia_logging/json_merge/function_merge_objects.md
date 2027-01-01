# `merge_objects`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/json_merge.rs:15`
- **Visibility:** `pub(crate)`

## Purpose

Merges two stored JSON objects, as the stock formatter does when a span records more fields.

## Notes

Keys are compared as written, so escaped keys may order differently.
