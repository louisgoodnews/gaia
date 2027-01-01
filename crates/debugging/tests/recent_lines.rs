//! End-to-end: a sensitive value logged before a panic stays out of the crash report's
//! recent-lines section, while the rest of the same line is kept.
//!
//! The subscriber and the panic hook are process-wide, so this file holds a single test.

use gaia_debugging::{HookSettings, install, list};
use gaia_logging::{Format, LogConfig, PLACEHOLDER, info, init};

#[test]
fn a_sensitive_value_stays_out_of_the_recent_lines_of_a_crash_report() {
    let guard = init(&LogConfig {
        format: Format::Human,
        console: false,
        ..LogConfig::default()
    })
    .expect("subscriber installs once");
    info!(password = "hunter2", "logging in");
    info!("marker line");

    let root = tempfile::tempdir().expect("creates a temporary directory");
    let dir = root.path().join("reports");
    install(HookSettings {
        report_dir: dir.clone(),
        version: "9.9.9".into(),
        arguments: vec!["app".into()],
        config: LogConfig::default(),
        recent: guard.recent.clone(),
    });

    let handle = std::thread::spawn(|| -> () { panic!("boom after logging") });
    assert!(
        handle.join().is_err(),
        "the panic must still reach the caller"
    );

    let reports = list(&dir).expect("lists the report directory");
    assert_eq!(reports.len(), 1);
    let text = std::fs::read_to_string(&reports[0]).expect("reads the report");
    assert!(!text.contains("hunter2"));
    let recent = text
        .split("recent lines:\n")
        .nth(1)
        .and_then(|rest| rest.split("backtrace:").next())
        .expect("the report has a recent-lines section");
    assert!(recent.contains("logging in"));
    assert!(recent.contains(PLACEHOLDER));
    assert!(recent.contains("marker line"));
}
