//! Unit tests for the file layer: which JSON it accepts and how it applies to a base.

use gaia_logging::{Format, LogConfig};

use crate::settings::FileLayer;

#[test]
fn a_partial_object_sets_only_its_fields() {
    let layer = FileLayer::parse(r#"{"level":"warn"}"#).expect("parses");
    assert_eq!(layer.level.as_deref(), Some("warn"));
    assert_eq!(layer.directives, None);
    assert_eq!(layer.format, None);
}

#[test]
fn an_empty_object_changes_nothing() {
    let layer = FileLayer::parse("{}").expect("parses");
    assert_eq!(layer.apply(LogConfig::default()), LogConfig::default());
}

#[test]
fn an_unknown_field_is_rejected() {
    assert!(FileLayer::parse(r#"{"formt":"json"}"#).is_err());
}

#[test]
fn a_value_of_the_wrong_type_is_rejected() {
    assert!(FileLayer::parse(r#"{"console":"yes"}"#).is_err());
}

#[test]
fn an_unknown_format_name_is_rejected() {
    assert!(FileLayer::parse(r#"{"format":"xml"}"#).is_err());
}

#[test]
fn apply_replaces_only_the_set_fields() {
    let layer = FileLayer::parse(r#"{"format":"json","console":false}"#).expect("parses");
    let config = layer.apply(LogConfig::default());
    assert_eq!(config.format, Format::Json);
    assert!(!config.console);
    assert_eq!(config.level, "info");
}
