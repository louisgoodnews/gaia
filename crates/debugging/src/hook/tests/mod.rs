//! Unit tests for `hook`.

use std::path::PathBuf;

use gaia_logging::{LogConfig, PLACEHOLDER, RecentLines};

use crate::config::render_config;
use crate::crash::{CrashReport, write};
use crate::hook::{HookSettings, report_arguments};

fn settings_with(dir: PathBuf, arguments: &[&str]) -> HookSettings {
    HookSettings {
        report_dir: dir,
        version: "0.1.0".into(),
        arguments: arguments.iter().map(|item| item.to_string()).collect(),
        config: LogConfig::default(),
        recent: RecentLines::new(),
    }
}

#[test]
fn report_arguments_redact_secret_values() {
    let settings = settings_with(PathBuf::new(), &["app", "--token", "abc123", "run"]);
    assert_eq!(
        report_arguments(&settings),
        vec!["app", "--token", PLACEHOLDER, "run"]
    );
}

#[test]
fn a_written_crash_report_does_not_contain_the_secret() {
    let dir = std::env::temp_dir().join(format!("hook-redaction-{}", std::process::id()));
    let arguments = ["app", "--token", "abc123", "--password=hunter2"];
    let settings = settings_with(dir.clone(), &arguments);
    let report = CrashReport {
        version: settings.version.clone(),
        unix_seconds: 1_700_000_000,
        arguments: report_arguments(&settings),
        message: "boom".into(),
        location: "src/main.rs:3:5".into(),
        configuration: render_config(&settings.config),
        recent_lines: settings.recent.snapshot(),
        backtrace: "frame 0".into(),
    };
    let path = write(&settings.report_dir, &report, 7).expect("writes");
    let text = std::fs::read_to_string(&path).expect("reads");
    std::fs::remove_dir_all(&dir).expect("cleanup");
    assert!(text.contains("arguments: app --token <redacted> --password=<redacted>\n"));
    assert!(!text.contains("abc123"));
    assert!(!text.contains("hunter2"));
}
