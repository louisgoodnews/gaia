# `context_span`

- **Kind:** function
- **Crate:** `gaia_logging`
- **Source:** `src/context.rs:21`
- **Visibility:** `pub`

## Purpose

Opens a context span, so that every event raised inside it carries a command ID or a request ID
without each call site repeating it.

## Parameters or fields

- `id`: a [`ContextId`](enum_ContextId.md) holding the identifier to record.

## Returns

An `info`-level `Span`. Enter it for the duration of the work. Events raised while it is entered
carry the field, in console and file output alike. Once it is left, events no longer carry it.

## Errors

None. The function cannot fail.

## Example

```rust
use gaia_logging::{ContextId, context_span, info};

fn run_command(command_id: &str) {
    let span = context_span(ContextId::Command(command_id));
    let _entered = span.enter();
    info!("command started");
}
```

## Notes

The span is at `info` level. If the scope rules exclude `info` for the calling code, the span is not
recorded, and events inside it do not carry the field. Set the level to `info` or lower for the
scope that needs the context.

The span macros (`span!`, `info_span!` and the others) and `Span` are re-exported from this crate,
so callers need no direct `tracing` dependency. See GAP-004.
