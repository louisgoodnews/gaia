# `value_text`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/event_fields.rs:60`
- **Visibility:** private

## Purpose

Returns the JSON text of one value, as the stock visitor writes it.

## Notes

The stock visitor writes a one-member object, and the text after the quoted name and colon is taken as the value. This keeps the value text identical to the stock output without a direct dependency on `serde_json`.
