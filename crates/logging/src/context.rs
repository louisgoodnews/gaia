//! Context spans, which carry a command ID or a request ID into every event inside them.

use tracing::{Span, info_span};

/// The identifier a context span records, so that every event inside the span carries it.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
#[non_exhaustive]
pub enum ContextId<'a> {
    /// The ID of a command being run, recorded as the `command_id` field.
    Command(&'a str),
    /// The ID of a request being handled, recorded as the `request_id` field.
    Request(&'a str),
}

/// Opens an `info` span that records the identifier of `id` as a field.
///
/// Enter the returned span for the duration of the work: every event raised inside it carries the
/// field, in the console and in file output. The span is not recorded when the scope rules exclude
/// `info` for the calling code, so the field is then absent from those events.
#[must_use = "the span records nothing until it is entered"]
pub fn context_span(id: ContextId<'_>) -> Span {
    match id {
        ContextId::Command(value) => info_span!("context", command_id = value),
        ContextId::Request(value) => info_span!("context", request_id = value),
    }
}

#[cfg(test)]
mod tests;
