//! End-to-end: a timed operation logs inside a span named after it, and the events it raises carry
//! that span's `operation` field.
//!
//! A process can install one global subscriber, so this file holds a single test.

use gaia_debugging::time_it;
use gaia_logging::{FileConfig, Format, LogConfig, Rotation, debug, init};

/// Returns the text of every file in `directory`, one after another.
fn read_all(directory: &std::path::Path) -> String {
    let mut text = String::new();
    for entry in std::fs::read_dir(directory).expect("directory exists") {
        let path = entry.expect("readable entry").path();
        text.push_str(&std::fs::read_to_string(path).expect("readable file"));
    }
    text
}

#[test]
fn timing_and_inner_events_carry_the_operation_span() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let config = LogConfig {
        level: "debug".into(),
        directives: String::new(),
        format: Format::Json,
        console: false,
        file: Some(FileConfig {
            directory: root.path().to_path_buf(),
            prefix: "app".into(),
            rotation: Rotation::Never,
            keep: 1,
        }),
        sensitive_fields: Vec::new(),
    };

    let guard = init(&config).expect("subscriber installs once");
    let total = time_it("load", || {
        debug!(marker = "inside", "work inside the operation");
        7
    });
    drop(guard);
    assert_eq!(total, 7);

    let text = read_all(root.path());
    let inside = text
        .lines()
        .find(|line| line.contains("work inside the operation"))
        .expect("the event raised inside the operation is written");
    let timing = text
        .lines()
        .find(|line| line.contains("load took"))
        .expect("the timing event is written");

    assert!(inside.contains("\"name\":\"timing\""), "inside: {inside}");
    assert!(
        inside.contains("\"operation\":\"load\""),
        "inside: {inside}"
    );
    assert!(timing.contains("\"name\":\"timing\""), "timing: {timing}");
    assert!(
        timing.contains("\"operation\":\"load\""),
        "timing: {timing}"
    );
}
