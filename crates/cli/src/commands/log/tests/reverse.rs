//! Unit tests for `commands/log/reverse`.

use std::io::Cursor;

use serde_json::json;

use crate::commands::log::reverse::{CHUNK_SIZE, read_last_lines};
use crate::commands::log::tail;

fn last(text: &[u8], count: usize) -> Vec<String> {
    read_last_lines(&mut Cursor::new(text), count).expect("reads")
}

#[test]
fn small_input_returns_the_last_lines_in_order() {
    assert_eq!(last(b"one\ntwo\nthree\n", 2), vec!["two", "three"]);
}

#[test]
fn count_larger_than_the_input_returns_every_line() {
    assert_eq!(last(b"one\ntwo\nthree\n", 10), vec!["one", "two", "three"]);
}

#[test]
fn count_zero_and_empty_input_return_nothing() {
    assert!(last(b"one\n", 0).is_empty());
    assert!(last(b"", 3).is_empty());
}

#[test]
fn final_line_without_newline_is_kept() {
    assert_eq!(last(b"one\ntwo", 1), vec!["two"]);
    assert_eq!(last(b"one\ntwo", 2), vec!["one", "two"]);
}

#[test]
fn crlf_endings_lose_their_carriage_return() {
    assert_eq!(last(b"one\r\ntwo\r\n", 2), vec!["one", "two"]);
}

#[test]
fn blank_lines_are_kept() {
    assert_eq!(last(b"a\n\nb\n", 2), vec!["", "b"]);
    assert_eq!(last(b"\n", 1), vec![""]);
}

#[test]
fn invalid_utf8_is_replaced_rather_than_failing() {
    assert_eq!(last(b"ok\xff\nfine\n", 2), vec!["ok\u{FFFD}", "fine"]);
}

#[test]
fn line_longer_than_a_chunk_is_joined_across_chunks() {
    let long = "x".repeat(CHUNK_SIZE * 2 + 5);
    let text = format!("{long}\ntail\n");
    assert_eq!(last(text.as_bytes(), 2), vec![long.as_str(), "tail"]);
}

#[test]
fn many_short_lines_span_several_chunks() {
    let text: String = (0..CHUNK_SIZE).map(|n| format!("{n}\n")).collect();
    let expected: Vec<String> = ((CHUNK_SIZE - 3)..CHUNK_SIZE)
        .map(|n| n.to_string())
        .collect();
    assert_eq!(last(text.as_bytes(), 3), expected);
}

#[test]
fn file_much_larger_than_a_chunk_keeps_the_exact_tail() {
    const TOTAL: usize = 90_000;
    let path = std::env::temp_dir().join(format!("cli-tail-large-{}.log", std::process::id()));
    let text: String = (0..TOTAL).map(|n| format!("line {n:07}\n")).collect();
    assert!(text.len() > 1024 * 1024, "fixture must exceed 1 MiB");
    std::fs::write(&path, &text).expect("writes");
    let outcome = tail(&path, 1000);
    std::fs::remove_file(&path).expect("cleanup");

    let expected: Vec<String> = ((TOTAL - 1000)..TOTAL)
        .map(|n| format!("line {n:07}"))
        .collect();
    let outcome = outcome.expect("reads");
    assert_eq!(outcome.text, expected.join("\n"));
    assert_eq!(outcome.data, json!(expected));
}
