//! Unit tests for `recent`.

use std::io::Write;

use tracing_subscriber::fmt::MakeWriter;

use crate::recent::{RECENT_LINE_LIMIT, RecentLines};

/// Writes one event's text to the buffer, the way a formatted sink does.
fn write_event(recent: &RecentLines, text: &str) {
    let mut writer = recent.make_writer();
    writer
        .write_all(text.as_bytes())
        .expect("writes to the buffer");
}

#[test]
fn a_new_buffer_has_no_lines() {
    assert!(RecentLines::new().snapshot().is_empty());
}

#[test]
fn lines_are_kept_in_the_order_they_were_written() {
    let recent = RecentLines::new();
    write_event(&recent, "INFO first\n");
    write_event(&recent, "WARN second\n");
    assert_eq!(recent.snapshot(), vec!["INFO first", "WARN second"]);
}

#[test]
fn a_write_of_several_lines_adds_each_line() {
    let recent = RecentLines::new();
    write_event(&recent, "one\ntwo\n\nthree\n");
    assert_eq!(recent.snapshot(), vec!["one", "two", "three"]);
}

#[test]
fn the_oldest_lines_are_dropped_past_the_limit() {
    let recent = RecentLines::new();
    for index in 0..RECENT_LINE_LIMIT + 2 {
        write_event(&recent, &format!("line {index}\n"));
    }
    let lines = recent.snapshot();
    assert_eq!(lines.len(), RECENT_LINE_LIMIT);
    assert_eq!(lines.first().map(String::as_str), Some("line 2"));
    assert_eq!(lines.last().map(String::as_str), Some("line 201"));
}

#[test]
fn clones_share_the_same_lines() {
    let recent = RecentLines::new();
    let other = recent.clone();
    write_event(&other, "shared\n");
    assert_eq!(recent.snapshot(), vec!["shared"]);
    assert_eq!(recent, other);
    assert_ne!(recent, RecentLines::new());
}
