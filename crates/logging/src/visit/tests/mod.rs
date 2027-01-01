//! Unit tests for `visit`.

use std::fmt::Debug;
use std::sync::{Arc, Mutex};

use tracing::field::{Field, Visit};
use tracing::subscriber::with_default;
use tracing::{Event, Subscriber};
use tracing_subscriber::Registry;
use tracing_subscriber::layer::{Context, Layer, SubscriberExt};

use crate::visit::RedactingVisitor;

/// Collects each field as `name=value`, using the value's `Debug` text.
#[derive(Default)]
struct Pairs(Vec<String>);

impl Visit for Pairs {
    fn record_debug(&mut self, field: &Field, value: &dyn Debug) {
        self.0.push(format!("{}={:?}", field.name(), value));
    }
}

/// A layer that writes each event's fields, through the redacting visitor, into `sink`.
struct Capture {
    /// The extra sensitive words used by the visitor.
    extra: Vec<String>,
    /// One entry per event.
    sink: Arc<Mutex<Vec<Vec<String>>>>,
}

impl<S: Subscriber> Layer<S> for Capture {
    fn on_event(&self, event: &Event<'_>, _context: Context<'_, S>) {
        let mut pairs = Pairs::default();
        event.record(&mut RedactingVisitor::new(&mut pairs, &self.extra));
        if let Ok(mut sink) = self.sink.lock() {
            sink.push(pairs.0);
        }
    }
}

/// Emits one event and returns the fields the visitor let through, for the given extra words.
fn captured(extra: &[&str]) -> Vec<String> {
    let sink = Arc::new(Mutex::new(Vec::new()));
    let layer = Capture {
        extra: extra.iter().map(|word| word.to_string()).collect(),
        sink: Arc::clone(&sink),
    };
    with_default(Registry::default().with(layer), || {
        tracing::info!(token = "abc", count = 3, session_id = "s1", "message");
    });
    let events = sink.lock().map(|guard| guard.clone()).unwrap_or_default();
    events.into_iter().next().unwrap_or_default()
}

#[test]
fn a_sensitive_field_is_forwarded_as_the_placeholder() {
    let fields = captured(&[]);
    assert!(
        fields.contains(&r#"token="<redacted>""#.to_string()),
        "{fields:?}"
    );
    assert!(
        !fields.iter().any(|field| field.contains("abc")),
        "{fields:?}"
    );
}

#[test]
fn ordinary_fields_are_forwarded_unchanged() {
    let fields = captured(&[]);
    assert!(fields.contains(&"count=3".to_string()), "{fields:?}");
    assert!(
        fields.contains(&"message=message".to_string()),
        "{fields:?}"
    );
}

#[test]
fn an_extra_word_hides_a_field_that_is_otherwise_ordinary() {
    let fields = captured(&["session"]);
    assert!(
        fields.contains(&r#"session_id="<redacted>""#.to_string()),
        "{fields:?}"
    );
}
