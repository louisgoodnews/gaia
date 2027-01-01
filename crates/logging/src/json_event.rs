//! The JSON event formatter. It writes the same line as the stock JSON formatter, with the event
//! fields taken from the redacting visitor.

use std::fmt;

use tracing::{Event, Subscriber};
use tracing_subscriber::fmt::format::Writer;
use tracing_subscriber::fmt::time::FormatTime;
use tracing_subscriber::fmt::{FmtContext, FormatEvent};
use tracing_subscriber::registry::LookupSpan;

use crate::event_fields::EventFields;
use crate::json_fields::RedactingJsonFields;
use crate::json_text::{json_string, span_text};
use crate::visit::RedactingVisitor;

/// The JSON line formatter. `T` writes the timestamp, as the stock formatter's timer does.
///
/// It writes the keys in the stock order: `timestamp`, `level`, `fields`, `target`, `span` and
/// `spans`. The stock defaults for file name, line, thread name and thread id are off, so they
/// are not written.
pub(crate) struct RedactingJsonEvent<T> {
    /// Writes the timestamp value.
    timer: T,
    /// Extra sensitive words from the configuration.
    extra: Vec<String>,
}

impl<T: FormatTime> RedactingJsonEvent<T> {
    /// Returns the formatter that writes timestamps with `timer` and hides `extra` words too.
    pub(crate) fn new(timer: T, extra: Vec<String>) -> Self {
        Self { timer, extra }
    }
}

impl<S, T> FormatEvent<S, RedactingJsonFields> for RedactingJsonEvent<T>
where
    S: Subscriber + for<'lookup> LookupSpan<'lookup>,
    T: FormatTime,
{
    /// Writes one event as one JSON line, hiding the value of each sensitive event field.
    fn format_event(
        &self,
        ctx: &FmtContext<'_, S, RedactingJsonFields>,
        mut writer: Writer<'_>,
        event: &Event<'_>,
    ) -> fmt::Result {
        let mut timestamp = String::new();
        self.timer.format_time(&mut Writer::new(&mut timestamp))?;
        let mut collected = EventFields::new();
        event.record(&mut RedactingVisitor::new(&mut collected, &self.extra));
        let fields = collected.finish()?;

        let meta = event.metadata();
        let current = event
            .parent()
            .and_then(|id| ctx.span(id))
            .or_else(|| ctx.lookup_current());
        let mut line = String::from("{");
        push_entry(&mut line, "timestamp", &json_string(&timestamp));
        push_entry(&mut line, "level", &json_string(meta.level().as_str()));
        push_entry(&mut line, "fields", &fields);
        push_entry(&mut line, "target", &json_string(meta.target()));
        if let Some(span) = &current {
            push_entry(&mut line, "span", &span_text(span));
            let spans: Vec<String> = ctx
                .lookup_current()
                .map(|leaf| leaf.scope().from_root().map(|s| span_text(&s)).collect())
                .unwrap_or_default();
            push_entry(&mut line, "spans", &format!("[{}]", spans.join(",")));
        }
        line.push('}');
        writer.write_str(&line)?;
        writeln!(writer)
    }
}

/// Appends `"key":value` to `line`, after a comma when the object already has members.
fn push_entry(line: &mut String, key: &str, value: &str) {
    if line.len() > 1 {
        line.push(',');
    }
    line.push_str(&json_string(key));
    line.push(':');
    line.push_str(value);
}

#[cfg(test)]
mod tests;
