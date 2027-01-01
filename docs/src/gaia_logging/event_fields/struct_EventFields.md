# `EventFields`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/event_fields.rs:15`
- **Visibility:** `pub(crate)`

## Purpose

Collects the fields of one event as a JSON object, in the order they were recorded, as the stock JSON formatter does.

## Notes

Each value is written by the stock JSON visitor, so escaping and number formatting match the stock output. A field recorded twice keeps its first position and takes its last value.
