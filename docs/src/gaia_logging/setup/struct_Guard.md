# `Guard`

- **Kind:** struct
- **Crate:** `gaia_logging`
- **Source:** `src/setup.rs:19`
- **Visibility:** `pub`

## Purpose

Keeps the file writer alive. Drop it at the end of the program, so that pending events are flushed.

## Fields

- `worker`: the background writer of the file sink, when a file sink is configured.
- `recent`: the last log lines, as the sinks format them. The panic hook copies them into each
  crash report.

## Notes

Dropping it early loses the events that have not yet reached the file. The `recent` buffer
outlives the guard only through its clones.
