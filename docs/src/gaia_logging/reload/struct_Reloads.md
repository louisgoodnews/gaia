# `Reloads`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/reload.rs:14`
- **Visibility:** `pub`

## Purpose

The reload handles of every sink, so that one call changes the rules of all sinks together.

## Parameters or fields

- `initial`: the filter that every gate starts from. Its default level is kept when rules change.
- `replacers`: one `Replace` per gate.

## Notes

Each sink wraps its filter with `gate`. A process that has a file sink hands this to `spawn`, which owns it on the poller thread. The poller applies changes with `apply`. Only the level rules change, never the default.
