//! Byte-comparison tests: the redacting JSON formatter must write the stock line for events that
//! hold no sensitive field. The sensitive cases check that the value is hidden.

use std::io;
use std::sync::{Arc, Mutex};

use tracing::subscriber::with_default;
use tracing_subscriber::fmt::format::Writer;
use tracing_subscriber::fmt::time::FormatTime;
use tracing_subscriber::layer::SubscriberExt;
use tracing_subscriber::{Registry, fmt};

use crate::json_event::RedactingJsonEvent;
use crate::json_fields::RedactingJsonFields;

/// A timer with a fixed value, so that both formatters write the same timestamp.
struct FixedTime;

impl FormatTime for FixedTime {
    fn format_time(&self, writer: &mut Writer<'_>) -> std::fmt::Result {
        writer.write_str("T")
    }
}

/// An in-memory writer that the test reads back after the events are written.
#[derive(Clone, Default)]
struct Buffer(Arc<Mutex<Vec<u8>>>);

impl Buffer {
    /// Returns everything written so far as text.
    fn text(&self) -> String {
        let bytes = self.0.lock().map(|guard| guard.clone()).unwrap_or_default();
        String::from_utf8(bytes).unwrap_or_default()
    }
}

impl io::Write for Buffer {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        let mut guard = self
            .0
            .lock()
            .map_err(|_| io::Error::other("buffer poisoned"))?;
        guard.extend_from_slice(bytes);
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

/// Runs `emit` under the stock JSON formatter and returns what it wrote.
fn stock_json(emit: fn()) -> String {
    let buffer = Buffer::default();
    let writer = buffer.clone();
    let layer = fmt::layer()
        .json()
        .with_timer(FixedTime)
        .with_writer(move || writer.clone());
    with_default(Registry::default().with(layer), emit);
    buffer.text()
}

/// Runs `emit` under the redacting JSON formatter and returns what it wrote.
fn ours_json(emit: fn()) -> String {
    let buffer = Buffer::default();
    let writer = buffer.clone();
    let layer = fmt::layer()
        .fmt_fields(RedactingJsonFields::new(Vec::new()))
        .event_format(RedactingJsonEvent::new(FixedTime, Vec::new()))
        .with_writer(move || writer.clone());
    with_default(Registry::default().with(layer), emit);
    buffer.text()
}

/// Events with ordinary fields, nested spans, a recorded span field and escaped text.
fn emit_ordinary() {
    let outer = tracing::info_span!("outer", request_id = "r1");
    let _outer = outer.enter();
    let inner = tracing::info_span!("inner", count = 1_u64, ok = true);
    inner.record("count", 5_u64);
    let _inner = inner.enter();
    tracing::info!(count = 3, path = "/tmp/x", "plain event");
    tracing::warn!(ratio = 0.5_f64, "quotes \" and \\ and tab\t");
}

/// Event fields whose values need escaping, and floats of several magnitudes.
fn emit_escaped_and_floats() {
    tracing::info!(
        text = "a\u{1}\"b\\c\n",
        ratio = 0.1_f64,
        big = 1e21_f64,
        small = 1e-7_f64,
        neg = -2_i64,
        flag = false,
        "numbers and text"
    );
}

mod sensitive;
