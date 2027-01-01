//! Unit tests for `json_text`.

use crate::json_text::json_string;

#[test]
fn plain_text_is_quoted() {
    assert_eq!(json_string("hi"), "\"hi\"");
}

#[test]
fn quotes_backslashes_and_control_characters_are_escaped() {
    assert_eq!(json_string("a\"b\\c\n\t\u{1}"), r#""a\"b\\c\n\t\u0001""#);
}

#[test]
fn slashes_and_non_ascii_are_not_escaped() {
    assert_eq!(json_string("a/é"), "\"a/é\"");
}
