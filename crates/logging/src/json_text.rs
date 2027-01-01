//! JSON text helpers for the event formatter: string escaping, and the JSON object of one span.

use tracing_subscriber::fmt::FormattedFields;
use tracing_subscriber::registry::{LookupSpan, SpanRef};

use crate::json_fields::RedactingJsonFields;

/// Returns `text` as a quoted JSON string, escaped as `serde_json` escapes it, so the output
/// matches the stock formatter.
#[must_use]
pub(crate) fn json_string(text: &str) -> String {
    let mut quoted = String::with_capacity(text.len() + 2);
    quoted.push('"');
    for character in text.chars() {
        match character {
            '"' => quoted.push_str("\\\""),
            '\\' => quoted.push_str("\\\\"),
            '\n' => quoted.push_str("\\n"),
            '\r' => quoted.push_str("\\r"),
            '\t' => quoted.push_str("\\t"),
            '\u{8}' => quoted.push_str("\\b"),
            '\u{c}' => quoted.push_str("\\f"),
            control if u32::from(control) < 0x20 => {
                quoted.push_str(&format!("\\u{:04x}", u32::from(control)));
            }
            other => quoted.push(other),
        }
    }
    quoted.push('"');
    quoted
}

/// Returns the JSON object the stock formatter writes for `span`: the recorded fields, then
/// `name`. The fields come from the span's stored text, which already hides sensitive values.
#[must_use]
pub(crate) fn span_text<S>(span: &SpanRef<'_, S>) -> String
where
    S: for<'lookup> LookupSpan<'lookup>,
{
    let extensions = span.extensions();
    let recorded = extensions
        .get::<FormattedFields<RedactingJsonFields>>()
        .map_or("{}", |fields| fields.fields.as_str());
    let inner = recorded
        .trim()
        .strip_prefix('{')
        .and_then(|rest| rest.strip_suffix('}'))
        .unwrap_or("")
        .trim();
    let name = json_string(span.metadata().name());
    if inner.is_empty() {
        format!("{{\"name\":{name}}}")
    } else {
        format!("{{{inner},\"name\":{name}}}")
    }
}

#[cfg(test)]
mod tests;
