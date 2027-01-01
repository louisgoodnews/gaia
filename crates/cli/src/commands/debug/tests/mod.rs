//! Unit tests for `commands/debug`.

use std::collections::BTreeMap;
use std::path::PathBuf;

use gaia_debugging::Check;
use gaia_logging::LogConfig;

use crate::commands::debug::{check, crashes, dump};
use crate::context::Context;

fn context() -> Context {
    Context::new(LogConfig::default())
}

fn always_fails() -> Result<(), String> {
    Err("on purpose".to_string())
}

fn no_fields() -> BTreeMap<String, String> {
    BTreeMap::new()
}

#[test]
fn dump_prints_the_registered_snapshots() {
    let outcome = dump(&context()).expect("dumps");
    assert!(outcome.text.starts_with("cli: version="));
    assert_eq!(outcome.data[0]["name"], "cli");
}

#[test]
fn check_passes_with_the_default_checks() {
    let outcome = check(&context()).expect("passes");
    assert!(outcome.text.contains("PASS log-directives"));
}

#[test]
fn check_fails_and_names_the_failed_check() {
    let mut context = context();
    context.checks = vec![Check {
        name: "always-fails",
        run: always_fails,
    }];
    let error = check(&context).expect_err("must fail");
    assert!(error.message.contains("FAIL always-fails: on purpose"));
    assert!(error.message.contains("1 check(s) failed"));
}

#[test]
fn crashes_lists_nothing_for_an_empty_directory() {
    let dir = tempfile::tempdir().expect("creates a temporary directory");
    let outcome = crashes(dir.path()).expect("lists");
    assert_eq!(outcome.text, "");
}

#[test]
fn snapshot_helpers_are_plain_data() {
    assert!(no_fields().is_empty());
    let _unused: PathBuf = context().crash_dir;
}
