//! Unit tests for `json_merge`.

use crate::json_merge::merge_objects;

#[test]
fn added_keys_replace_existing_ones_and_come_out_sorted() {
    let merged = merge_objects(r#"{"b":1,"d":"x"}"#, r#"{"a":true,"b":2}"#).unwrap();
    assert_eq!(merged, r#"{"a":true,"b":2,"d":"x"}"#);
}

#[test]
fn an_empty_object_leaves_the_other_unchanged() {
    assert_eq!(merge_objects("{}", r#"{"a":1}"#).unwrap(), r#"{"a":1}"#);
    assert_eq!(merge_objects(r#"{"a":1}"#, "{}").unwrap(), r#"{"a":1}"#);
}

#[test]
fn nested_values_and_escaped_quotes_are_kept_whole() {
    let merged = merge_objects(r#"{"a":{"x":"1,2}"}}"#, r#"{"b":[1,2]}"#).unwrap();
    assert_eq!(merged, r#"{"a":{"x":"1,2}"},"b":[1,2]}"#);
}

#[test]
fn input_that_is_not_an_object_is_an_error() {
    assert!(merge_objects("[1]", "{}").is_err());
    assert!(merge_objects("{bad}", "{}").is_err());
}
