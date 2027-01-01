# `time_it`

- **Kind:** function
- **Crate:** `gaia_debugging`
- **Source:** `src/timing.rs:12`
- **Visibility:** `pub`

## Purpose

Runs an operation inside a debug span named after it, logs how long it took inside that span,
and returns its result.

## Parameters or fields

- `name`: the name of the operation, used in the log.
- `operation`: the closure to run.

## Spans

The operation runs inside a `debug` span named `timing`, with the field `operation` set to
`name`. Events raised by the operation carry that field, and so does the timing event. The span
is not recorded when the scope rules exclude `debug` for the calling code.

## Notes

A panic inside the operation skips the log line.
