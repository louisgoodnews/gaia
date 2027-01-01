//! The JSON field formatter for span fields and the JSON visitor for event fields. Sensitive values
//! are hidden before the stock JSON visitor writes them.

use std::fmt;

use tracing::span::Record;
use tracing_subscriber::field::{RecordFields, VisitOutput};
use tracing_subscriber::fmt::FormattedFields;
use tracing_subscriber::fmt::format::{FormatFields, JsonVisitor, Writer};

use crate::json_merge::merge_objects;
use crate::visit::RedactingVisitor;

/// The [`FormatFields`] of the JSON sink, used for span fields.
///
/// Span fields are stored as a JSON object text, and a later `span.record` merges into it. Both
/// steps hide sensitive values, so the stored text never holds one.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub(crate) struct RedactingJsonFields {
    /// Extra sensitive words from the configuration.
    extra: Vec<String>,
}

impl RedactingJsonFields {
    /// Returns the formatter with `extra` added to the built-in sensitive words.
    pub(crate) fn new(extra: Vec<String>) -> Self {
        Self { extra }
    }
}

impl<'writer> FormatFields<'writer> for RedactingJsonFields {
    /// Writes the fields of a new span as one JSON object, hiding each sensitive value.
    fn format_fields<R: RecordFields>(
        &self,
        mut writer: Writer<'writer>,
        fields: R,
    ) -> fmt::Result {
        let mut visitor = JsonVisitor::new(&mut writer);
        fields.record(&mut RedactingVisitor::new(&mut visitor, &self.extra));
        visitor.finish()
    }

    /// Adds the fields of a later `span.record` to the stored object. A key that already exists is
    /// replaced, as in the stock formatter.
    fn add_fields(
        &self,
        current: &'writer mut FormattedFields<Self>,
        fields: &Record<'_>,
    ) -> fmt::Result {
        let mut added = String::new();
        let mut visitor = JsonVisitor::new(&mut added);
        fields.record(&mut RedactingVisitor::new(&mut visitor, &self.extra));
        visitor.finish()?;
        current.fields = if current.fields.is_empty() {
            added
        } else {
            merge_objects(&current.fields, &added)?
        };
        Ok(())
    }
}

#[cfg(test)]
mod tests;
