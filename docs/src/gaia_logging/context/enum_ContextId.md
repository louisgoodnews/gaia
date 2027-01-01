# `ContextId`

- **Kind:** enum
- **Crate:** `gaia_logging`
- **Source:** `src/context.rs:8`
- **Visibility:** `pub`

## Purpose

The identifier that a context span records: a command ID or a request ID.

## Parameters or fields

- `Command(&str)`: the ID of a command being run. Recorded as the `command_id` field.
- `Request(&str)`: the ID of a request being handled. Recorded as the `request_id` field.

The enum is `#[non_exhaustive]`, so a later version may add variants. Callers that match on it
MUST keep a wildcard arm.

## Notes

Passed to [`context_span`](function_context_span.md), which builds the span from it. The ID is
borrowed, so the caller keeps ownership of the string for as long as the span is in use.
