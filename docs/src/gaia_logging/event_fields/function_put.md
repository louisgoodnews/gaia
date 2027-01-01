# `put`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/event_fields.rs:110`
- **Visibility:** private

## Purpose

Stores the value that `write` produces under the name of `field`.

## Parameters or fields

- `fields`: the collection to store into.
- `field`: the field whose name is the key.
- `write`: writes the value through the stock JSON visitor.

## Returns

Nothing. When the value cannot be written, `fields` is marked as failed.

## Notes

A field recorded twice keeps its first position and takes its last value. This was a method on `EventFields` until it broke principle 4, which forbids `&mut self` methods in an inherent `impl` block.
