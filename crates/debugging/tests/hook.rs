//! End-to-end: a panic in a thread writes a crash report, and the panic still propagates.
//!
//! The panic hook is process-wide, so this file holds a single test.

use gaia_debugging::{HookSettings, install, list};
use gaia_logging::{LogConfig, RecentLines};

#[test]
fn a_panic_writes_a_crash_report_and_still_propagates() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let dir = root.path().join("reports");
    install(HookSettings {
        report_dir: dir.clone(),
        version: "9.9.9".into(),
        arguments: vec!["app".into(), "run".into()],
        config: LogConfig {
            directives: "info,app=debug".into(),
            ..LogConfig::default()
        },
        recent: RecentLines::new(),
    });

    let handle = std::thread::spawn(|| -> () { panic!("boom from the hook test") });
    assert!(
        handle.join().is_err(),
        "the panic must still reach the caller"
    );

    let reports = list(&dir).expect("lists the report directory");
    assert_eq!(reports.len(), 1);
    let text = std::fs::read_to_string(&reports[0]).expect("reads the report");
    assert!(text.contains("message: boom from the hook test"));
    assert!(text.contains("version: 9.9.9"));
    assert!(text.contains("arguments: app run"));
    assert!(text.contains("directives: info,app=debug\n"));
}
