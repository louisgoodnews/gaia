//! Byte-comparison tests for the human formatter, and a check that a sensitive field is hidden.

use std::io;
use std::sync::{Arc, Mutex};

use tracing::subscriber::with_default;
use tracing_subscriber::layer::SubscriberExt;
use tracing_subscriber::{Registry, fmt};

use crate::human::RedactingFields;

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

/// Runs `emit` under the stock human formatter, without timestamps, and returns what it wrote.
fn stock_text(emit: fn()) -> String {
    let buffer = Buffer::default();
    let writer = buffer.clone();
    let layer = fmt::layer()
        .without_time()
        .with_ansi(false)
        .with_writer(move || writer.clone());
    with_default(Registry::default().with(layer), emit);
    buffer.text()
}

/// Runs `emit` under the redacting human formatter, without timestamps, and returns what it wrote.
fn ours_text(emit: fn()) -> String {
    let buffer = Buffer::default();
    let writer = buffer.clone();
    let layer = fmt::layer()
        .without_time()
        .with_ansi(false)
        .fmt_fields(RedactingFields::new(Vec::new()))
        .with_writer(move || writer.clone());
    with_default(Registry::default().with(layer), emit);
    buffer.text()
}

/// Events with ordinary fields, and a span with a field.
fn emit_ordinary() {
    let span = tracing::info_span!("request", request_id = "r1");
    let _entered = span.enter();
    tracing::info!(count = 3, path = "/tmp/x", "plain event");
    tracing::warn!(ok = true, "second");
}

/// An event with a sensitive field.
fn emit_secret() {
    tracing::info!(token = "hunter2", "secret event");
}

#[test]
fn ordinary_lines_match_the_stock_formatter() {
    let stock = stock_text(emit_ordinary);
    assert!(!stock.is_empty());
    assert_eq!(ours_text(emit_ordinary), stock);
}

#[test]
fn a_sensitive_field_is_hidden_in_the_human_line() {
    let text = ours_text(emit_secret);
    assert!(text.contains("<redacted>"), "{text}");
    assert!(!text.contains("hunter2"), "{text}");
}
