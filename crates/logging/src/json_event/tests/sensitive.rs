//! Tests that a sensitive value is hidden in the JSON line, in events and in spans.

use super::*;

/// An event with a sensitive field, which only the redacting formatter must hide.
fn emit_secret_event() {
    tracing::info!(token = "hunter2", "secret event");
}

/// A span with a sensitive field given when the span is created.
fn emit_secret_span() {
    let span = tracing::info_span!("request", api_key = "k1");
    let _entered = span.enter();
    tracing::info!("inside");
}

/// A span whose sensitive field is recorded after creation, which takes the merge path.
fn emit_recorded_secret() {
    let span = tracing::info_span!(
        "request",
        count = tracing::field::Empty,
        api_key = tracing::field::Empty
    );
    span.record("count", 1_u64);
    span.record("api_key", "k2");
    let _entered = span.enter();
    tracing::info!("inside");
}

#[test]
fn ordinary_events_match_the_stock_line_byte_for_byte() {
    let stock = stock_json(emit_ordinary);
    assert!(!stock.is_empty());
    assert_eq!(ours_json(emit_ordinary), stock);
}

#[test]
fn escaped_text_and_floats_match_the_stock_line_byte_for_byte() {
    let stock = stock_json(emit_escaped_and_floats);
    assert!(stock.contains("\\u0001"), "{stock}");
    assert_eq!(ours_json(emit_escaped_and_floats), stock);
}

#[test]
fn a_sensitive_event_field_is_written_as_the_placeholder() {
    let text = ours_json(emit_secret_event);
    assert!(text.contains(r#""token":"<redacted>""#), "{text}");
    assert!(!text.contains("hunter2"), "{text}");
}

#[test]
fn a_sensitive_span_field_is_written_as_the_placeholder() {
    let text = ours_json(emit_secret_span);
    assert!(text.contains(r#""api_key":"<redacted>""#), "{text}");
    assert!(!text.contains("k1"), "{text}");
}

#[test]
fn a_sensitive_field_recorded_later_is_hidden_after_the_merge() {
    let text = ours_json(emit_recorded_secret);
    assert!(text.contains(r#""api_key":"<redacted>""#), "{text}");
    assert!(!text.contains("k2"), "{text}");
    assert!(text.contains(r#""count":1"#), "{text}");
}
