# `render`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/crash.rs:33`
- **Visibility:** `pub`

## Purpose

Renders a report as plain text with a fixed layout.

## Notes

The fixed layout keeps reports easy to read and to diff. The sections are, in order: the header
lines, `configuration:`, `recent lines:`, and `backtrace:`. The recent-lines heading is written
even when there are no lines.
