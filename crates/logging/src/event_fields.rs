//! Writes the fields of one event as a JSON object, in the order they were recorded, as the stock
//! formatter does. Each value text comes from the stock JSON visitor, so escaping and number
//! formatting match the stock output.

use std::fmt::{self, Debug};

use tracing::field::{Field, Visit};
use tracing_subscriber::field::VisitOutput;
use tracing_subscriber::fmt::format::JsonVisitor;

use crate::json_text::json_string;

/// Collects the fields of one event. A field that is recorded twice keeps its first position and
/// takes its last value, as the stock formatter's map does.
pub(crate) struct EventFields {
    /// The members as (quoted key, value text), in recording order.
    members: Vec<(String, String)>,
    /// Set when a value could not be written, so the event fails rather than losing a field.
    failed: bool,
}

impl EventFields {
    /// Returns an empty collection.
    pub(crate) fn new() -> Self {
        Self {
            members: Vec::new(),
            failed: false,
        }
    }

    /// Returns the object text, `{...}`, or an error when a value could not be written.
    pub(crate) fn finish(self) -> Result<String, fmt::Error> {
        if self.failed {
            return Err(fmt::Error);
        }
        let body: Vec<String> = self
            .members
            .iter()
            .map(|(key, value)| format!("{key}:{value}"))
            .collect();
        Ok(format!("{{{}}}", body.join(",")))
    }
}

/// Returns the JSON text of one value, as the stock visitor writes it. The visitor writes a
/// one-member object, and the text after `"name":` is the value.
fn value_text(
    field: &Field,
    write: impl FnOnce(&mut JsonVisitor<'_>),
) -> Result<String, fmt::Error> {
    let mut scratch = String::new();
    let mut visitor = JsonVisitor::new(&mut scratch);
    write(&mut visitor);
    visitor.finish()?;
    let prefix = format!("{}:", json_string(field.name()));
    scratch
        .strip_prefix('{')
        .and_then(|rest| rest.strip_suffix('}'))
        .and_then(|member| member.strip_prefix(prefix.as_str()))
        .map(str::to_string)
        .ok_or(fmt::Error)
}

impl Visit for EventFields {
    fn record_f64(&mut self, field: &Field, value: f64) {
        put(self, field, |v| v.record_f64(field, value));
    }

    fn record_i64(&mut self, field: &Field, value: i64) {
        put(self, field, |v| v.record_i64(field, value));
    }

    fn record_u64(&mut self, field: &Field, value: u64) {
        put(self, field, |v| v.record_u64(field, value));
    }

    fn record_i128(&mut self, field: &Field, value: i128) {
        put(self, field, |v| v.record_i128(field, value));
    }

    fn record_u128(&mut self, field: &Field, value: u128) {
        put(self, field, |v| v.record_u128(field, value));
    }

    fn record_bool(&mut self, field: &Field, value: bool) {
        put(self, field, |v| v.record_bool(field, value));
    }

    fn record_str(&mut self, field: &Field, value: &str) {
        put(self, field, |v| v.record_str(field, value));
    }

    fn record_bytes(&mut self, field: &Field, value: &[u8]) {
        put(self, field, |v| v.record_bytes(field, value));
    }

    fn record_error(&mut self, field: &Field, value: &(dyn std::error::Error + 'static)) {
        put(self, field, |v| v.record_error(field, value));
    }

    fn record_debug(&mut self, field: &Field, value: &dyn Debug) {
        put(self, field, |v| v.record_debug(field, value));
    }
}

#[cfg(test)]
mod tests;

/// Stores the value written by `write` under the name of `field`.
fn put(fields: &mut EventFields, field: &Field, write: impl FnOnce(&mut JsonVisitor<'_>)) {
    let Ok(value) = value_text(field, write) else {
        fields.failed = true;
        return;
    };
    let key = json_string(field.name());
    match fields
        .members
        .iter_mut()
        .find(|(existing, _)| *existing == key)
    {
        Some(member) => member.1 = value,
        None => fields.members.push((key, value)),
    }
}
