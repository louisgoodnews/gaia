//! Unit tests for `commands/log`.

use std::fs;

use gaia_logging::{CONTROL_FILE, FileConfig, LevelFilter, LogConfig, Rotation, Rule, Scope};

use crate::commands::log::{describe_rule, describe_scope, parse, rule_value, set, tail};
use crate::context::Context;

mod reverse;

#[test]
fn parse_prints_one_line_per_rule() {
    let outcome = parse("info,my_crate=debug,my_crate::parser=trace").expect("parses");
    let lines: Vec<&str> = outcome.text.lines().collect();
    assert_eq!(
        lines,
        vec![
            "application -> info",
            "crate my_crate -> debug",
            "module my_crate::parser -> trace",
        ]
    );
    assert_eq!(outcome.data.as_array().map(Vec::len), Some(3));
}

#[test]
fn parse_reports_invalid_directives_as_errors() {
    assert!(parse("=debug").is_err());
}

#[test]
fn describe_scope_names_each_kind() {
    assert_eq!(describe_scope(&Scope::Application), "application");
    assert_eq!(describe_scope(&Scope::Crate("a".into())), "crate a");
    assert_eq!(describe_scope(&Scope::Module("a::b".into())), "module a::b");
    assert_eq!(
        describe_scope(&Scope::File("src/x.rs".into())),
        "file src/x.rs"
    );
}

#[test]
fn describe_rule_and_rule_value_agree() {
    let rule = Rule {
        scope: Scope::File("src/x.rs".into()),
        level: LevelFilter::TRACE,
    };
    assert_eq!(describe_rule(&rule), "file src/x.rs -> trace");
    assert_eq!(rule_value(&rule)["level"], "trace");
}

#[test]
fn tail_reads_the_end_of_a_file() {
    let dir = tempfile::tempdir().expect("creates a temporary directory");
    let path = dir.path().join("app.log");
    std::fs::write(&path, "one\ntwo\nthree\n").expect("writes");
    let outcome = tail(&path, 2).expect("reads");
    assert_eq!(outcome.text, "two\nthree");
}

/// A context whose log directory is `directory`, with a file sink.
fn context_in(directory: &std::path::Path) -> Context {
    Context::new(LogConfig {
        file: Some(FileConfig {
            directory: directory.to_path_buf(),
            prefix: "app".into(),
            rotation: Rotation::Daily,
            keep: 1,
        }),
        ..LogConfig::default()
    })
}

#[test]
fn set_without_a_file_sink_reports_that_runtime_changes_are_unavailable() {
    let context = Context::new(LogConfig::default());
    let error = set("debug", &context).expect_err("no file sink is configured");
    assert!(error.to_string().contains("not available"));
}

#[test]
fn set_writes_the_control_file_in_the_log_directory() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let outcome = set("debug", &context_in(root.path())).expect("writes the control file");
    let text = fs::read_to_string(root.path().join(CONTROL_FILE)).expect("reads it back");
    assert!(text.contains("debug"));
    assert_eq!(outcome.data["directives"], "debug");
}

#[test]
fn set_refuses_directives_that_do_not_parse_and_writes_nothing() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    assert!(set("my_crate=loud", &context_in(root.path())).is_err());
    assert!(!root.path().join(CONTROL_FILE).exists());
}
