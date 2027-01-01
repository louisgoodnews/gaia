//! Unit tests for `context`.

use std::io::{self, Write};
use std::sync::{Arc, Mutex};

use serde_json::Value;
use tracing::level_filters::LevelFilter;
use tracing::subscriber;
use tracing_subscriber::layer::SubscriberExt;
use tracing_subscriber::{Layer, Registry, fmt};

use crate::{ContextId, context_span, info};

/// An in-memory writer that a test can read back after a subscriber has written to it.
#[derive(Clone, Default)]
struct Buffer(Arc<Mutex<Vec<u8>>>);

impl Write for Buffer {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        self.0
            .lock()
            .expect("buffer lock is not poisoned")
            .extend_from_slice(bytes);
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

/// Runs `body` under a JSON subscriber at `info` level, and returns each event it wrote.
fn capture(body: impl FnOnce()) -> Vec<Value> {
    let buffer = Buffer::default();
    let writer = buffer.clone();
    let layer = fmt::layer()
        .json()
        .with_writer(move || writer.clone())
        .with_filter(LevelFilter::INFO);
    subscriber::with_default(Registry::default().with(layer), body);

    let bytes = buffer
        .0
        .lock()
        .expect("buffer lock is not poisoned")
        .clone();
    String::from_utf8(bytes)
        .expect("subscriber writes UTF-8")
        .lines()
        .map(|line| serde_json::from_str(line).expect("each line is a JSON event"))
        .collect()
}

/// The value of `field` on the innermost span of `event`, when the span records it.
fn span_field<'a>(event: &'a Value, field: &str) -> Option<&'a str> {
    event.get("span")?.get(field)?.as_str()
}

#[test]
fn event_inside_command_span_carries_command_id() {
    let events = capture(|| {
        let span = context_span(ContextId::Command("cmd-42"));
        let _entered = span.enter();
        info!("inside the span");
    });

    assert_eq!(events.len(), 1);
    assert_eq!(span_field(&events[0], "command_id"), Some("cmd-42"));
}

#[test]
fn event_inside_request_span_carries_request_id() {
    let events = capture(|| {
        let span = context_span(ContextId::Request("req-7"));
        let _entered = span.enter();
        info!("handling the request");
    });

    assert_eq!(events.len(), 1);
    assert_eq!(span_field(&events[0], "request_id"), Some("req-7"));
}

#[test]
fn event_after_leaving_the_context_span_carries_no_context_field() {
    let events = capture(|| {
        {
            let span = context_span(ContextId::Command("cmd-42"));
            let _entered = span.enter();
            info!("inside the span");
        }
        info!("after the span");
    });

    assert_eq!(events.len(), 2);
    assert_eq!(span_field(&events[0], "command_id"), Some("cmd-42"));
    assert_eq!(span_field(&events[1], "command_id"), None);
}
