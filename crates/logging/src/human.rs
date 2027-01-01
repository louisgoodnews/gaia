//! The human-readable field formatter: the stock default formatter, with sensitive values hidden.

use std::fmt;

use tracing_subscriber::field::{MakeVisitor, RecordFields, VisitOutput};
use tracing_subscriber::fmt::format::{DefaultFields, FormatFields, Writer};

use crate::visit::RedactingVisitor;

/// The [`FormatFields`] of the human sinks, used for event fields and for span fields.
///
/// Fields that are not sensitive go through the stock `DefaultFields` visitor unchanged, so the
/// output matches the stock formatter byte for byte.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub(crate) struct RedactingFields {
    /// Extra sensitive words from the configuration.
    extra: Vec<String>,
}

impl RedactingFields {
    /// Returns the formatter with `extra` added to the built-in sensitive words.
    pub(crate) fn new(extra: Vec<String>) -> Self {
        Self { extra }
    }
}

impl<'writer> FormatFields<'writer> for RedactingFields {
    /// Writes `fields` with the stock layout, hiding the value of each sensitive field.
    fn format_fields<R: RecordFields>(&self, writer: Writer<'writer>, fields: R) -> fmt::Result {
        let mut visitor = DefaultFields::new().make_visitor(writer);
        fields.record(&mut RedactingVisitor::new(&mut visitor, &self.extra));
        visitor.finish()
    }
}

#[cfg(test)]
mod tests;
