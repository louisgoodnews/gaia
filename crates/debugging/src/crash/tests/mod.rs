//! Unit tests for `crash`.

use crate::crash::{CrashReport, file_name, list, render, write};

fn sample() -> CrashReport {
    CrashReport {
        version: "0.1.0".into(),
        unix_seconds: 1_700_000_000,
        arguments: vec!["app".into(), "run".into()],
        message: "boom".into(),
        location: "src/main.rs:3:5".into(),
        configuration: "level: info\n".into(),
        recent_lines: vec!["INFO first".into(), "WARN second".into()],
        backtrace: "frame 0".into(),
    }
}

#[test]
fn render_has_the_fixed_layout() {
    let text = render(&sample());
    assert!(text.starts_with("crash report\nversion: 0.1.0\n"));
    assert!(text.contains("arguments: app run\n"));
    assert!(text.contains("message: boom\n"));
    assert!(text.ends_with("backtrace:\nframe 0\n"));
}

#[test]
fn render_puts_the_configuration_then_the_recent_lines_before_the_backtrace() {
    let text = render(&sample());
    assert!(text.contains(
        "configuration:\nlevel: info\nrecent lines:\nINFO first\nWARN second\nbacktrace:\nframe 0\n"
    ));
}

#[test]
fn render_keeps_the_recent_lines_heading_when_there_are_none() {
    let report = CrashReport {
        recent_lines: Vec::new(),
        ..sample()
    };
    assert!(render(&report).contains("recent lines:\nbacktrace:\n"));
}

#[test]
fn file_name_carries_time_and_process() {
    assert_eq!(file_name(1_700_000_000, 42), "crash-1700000000-42.txt");
}

#[test]
fn write_creates_the_directory_and_the_file() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let dir = root.path().join("reports");
    let path = write(&dir, &sample(), 7).expect("writes");
    assert_eq!(
        std::fs::read_to_string(&path).expect("reads"),
        render(&sample())
    );
    assert_eq!(list(&dir).expect("lists"), vec![path]);
}

#[test]
fn a_missing_directory_has_no_reports() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let dir = root.path().join("never-created");
    assert!(list(&dir).expect("lists").is_empty());
}

#[test]
fn list_ignores_files_that_are_not_reports() {
    let dir = tempfile::tempdir().expect("creates a temporary directory");
    std::fs::write(dir.path().join("notes.txt"), "x").expect("writes");
    std::fs::write(dir.path().join("crash-1-1.txt"), "x").expect("writes");
    let found = list(dir.path()).expect("lists");
    assert_eq!(found.len(), 1);
}
