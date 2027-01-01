//! Unit tests for `control`.

use std::fs;

use tracing::level_filters::LevelFilter;

use crate::control::{CONTROL_FILE, control_path, parse_control, write_control};
use crate::error::ControlError;

#[test]
fn a_valid_control_file_gives_its_rules() {
    let rules = parse_control(r#"{"directives":"info,gaia_logging=debug"}"#).expect("parses");
    assert_eq!(rules.len(), 2);
    assert_eq!(rules[1].level, LevelFilter::DEBUG);
}

#[test]
fn text_that_is_not_json_is_a_format_error() {
    assert!(matches!(
        parse_control("debug please"),
        Err(ControlError::Format(_))
    ));
}

#[test]
fn unknown_fields_are_a_format_error() {
    let result = parse_control(r#"{"directives":"debug","level":"debug"}"#);
    assert!(matches!(result, Err(ControlError::Format(_))));
}

#[test]
fn directives_that_do_not_parse_are_a_directive_error() {
    let result = parse_control(r#"{"directives":"my_crate=loud"}"#);
    assert!(matches!(result, Err(ControlError::Directive(_))));
}

#[test]
fn the_control_file_name_is_fixed() {
    assert_eq!(CONTROL_FILE, "log-control.json");
    let root = tempfile::tempdir().expect("creates a temporary directory");
    assert_eq!(
        control_path(root.path()),
        root.path().join("log-control.json")
    );
}

#[test]
fn written_directives_read_back() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let path = write_control(root.path(), "debug,my_crate::parser=trace").expect("writes");
    let text = fs::read_to_string(&path).expect("reads the file back");
    let rules = parse_control(&text).expect("parses what was written");
    assert_eq!(rules.len(), 2);
    assert!(!root.path().join("log-control.json.tmp").exists());
}

#[test]
fn invalid_directives_are_not_written() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let result = write_control(root.path(), "my_crate=loud");
    assert!(matches!(result, Err(ControlError::Directive(_))));
    assert!(!control_path(root.path()).exists());
}

#[test]
fn a_missing_directory_is_an_io_error() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let missing = root.path().join("never-created");
    let result = write_control(&missing, "debug");
    assert!(matches!(result, Err(ControlError::Io(_))));
}
