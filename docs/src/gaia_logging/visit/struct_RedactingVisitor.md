# `RedactingVisitor`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/visit.rs:10`
- **Visibility:** `pub(crate)`

## Purpose

Forwards each recorded field to the formatter's visitor, with a sensitive value replaced by the placeholder.

## Notes

Every formatter in this crate records fields through this type, so no sink sees a plain sensitive value.
