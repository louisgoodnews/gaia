//! End-to-end: drive the command-line entry point and check exit codes.
//!
//! The logging subscriber and the panic hook are process-wide, so `run` is called from several
//! tests in this one process. Installing them a second time is harmless.

use gaia_cli::{greeting, run};
use gaia_logging::LogConfig;

fn args(words: &[&str]) -> Vec<String> {
    std::iter::once("gaia")
        .chain(words.iter().copied())
        .map(String::from)
        .collect()
}

#[test]
fn no_command_greets_and_succeeds() {
    assert_eq!(run(args(&[])), 0);
    assert_eq!(greeting(), "Hello, world!");
}

#[test]
fn version_succeeds_in_both_formats() {
    assert_eq!(run(args(&["version"])), 0);
    assert_eq!(run(args(&["--format", "json", "version"])), 0);
}

#[test]
fn an_unknown_command_is_a_usage_error_with_exit_code_two() {
    assert_eq!(run(args(&["explode"])), 2);
}

#[test]
fn a_bad_directive_fails_with_exit_code_one() {
    assert_eq!(run(args(&["log", "parse", "=debug"])), 1);
}

#[test]
fn a_good_directive_succeeds() {
    assert_eq!(run(args(&["log", "parse", "info,my_crate=debug"])), 0);
}

#[test]
fn completions_succeed_for_each_shell() {
    for shell in ["bash", "zsh", "fish"] {
        assert_eq!(run(args(&["completions", shell])), 0, "shell {shell}");
    }
}

#[test]
fn config_show_and_debug_dump_succeed() {
    assert_eq!(run(args(&["config", "show"])), 0);
    assert_eq!(run(args(&["--format", "json", "debug", "dump"])), 0);
}

#[test]
fn debug_check_succeeds_with_the_default_checks() {
    assert_eq!(run(args(&["debug", "check"])), 0);
}

#[test]
fn debug_crashes_succeeds_for_a_missing_directory() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let missing = root.path().join("no-crashes-here").display().to_string();
    assert_eq!(run(args(&["debug", "crashes", "--dir", &missing])), 0);
}

#[test]
fn app_greet_succeeds_in_both_formats() {
    assert_eq!(run(args(&["app", "greet"])), 0);
    assert_eq!(run(args(&["--format", "json", "app", "greet"])), 0);
}

#[test]
fn config_validate_accepts_a_good_file_and_rejects_a_bad_one() {
    let root = tempfile::tempdir().expect("creates a temporary directory");

    let good = root.path().join("good.json");
    std::fs::write(
        &good,
        r#"{"level":"info","directives":"info,my_crate=debug"}"#,
    )
    .expect("writes the good file");
    assert_eq!(
        run(args(&["config", "validate", &good.display().to_string()])),
        0
    );

    let bad = root.path().join("bad.json");
    std::fs::write(&bad, r#"{"level":"loud"}"#).expect("writes the bad file");
    assert_eq!(
        run(args(&["config", "validate", &bad.display().to_string()])),
        1
    );
}

#[test]
fn config_validate_accepts_a_file_written_from_the_default_configuration() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let good = root.path().join("default.json");
    let text = serde_json::to_string(&LogConfig::default()).expect("serialises");
    std::fs::write(&good, text).expect("writes the default file");
    assert_eq!(
        run(args(&["config", "validate", &good.display().to_string()])),
        0
    );
}

#[test]
fn config_validate_rejects_an_unknown_key_with_exit_code_one() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let bad = root.path().join("typo.json");
    std::fs::write(&bad, r#"{"levl":"info"}"#).expect("writes the file with a typo");
    assert_eq!(
        run(args(&["config", "validate", &bad.display().to_string()])),
        1
    );
}

#[test]
fn log_set_without_a_file_sink_fails_with_exit_code_one() {
    // The default configuration has no file sink, so the control file has nowhere to go.
    assert_eq!(run(args(&["log", "set", "debug"])), 1);
}

#[test]
fn log_tail_prints_the_last_lines_of_a_file() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let log = root.path().join("app.log");
    std::fs::write(&log, "one\ntwo\nthree\nfour\nfive\n").expect("writes the log file");
    let path = log.display().to_string();
    assert_eq!(run(args(&["log", "tail", &path, "-n", "3"])), 0);
    assert_eq!(run(args(&["log", "tail", &path])), 0);

    let missing = root.path().join("missing.log").display().to_string();
    assert_eq!(run(args(&["log", "tail", &missing])), 1);
}
