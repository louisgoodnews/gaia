//! Unit tests for `json_fields`.

use crate::json_fields::RedactingJsonFields;

#[test]
fn new_keeps_the_extra_words_and_default_has_none() {
    let fields = RedactingJsonFields::new(vec!["session".to_string()]);
    assert_eq!(fields.extra, vec!["session".to_string()]);
    assert!(RedactingJsonFields::default().extra.is_empty());
}
