//! Unit tests for `commands/config`.

use gaia_logging::LogConfig;

use crate::commands::config::{check_config, show, validate};
use crate::context::Context;

#[test]
fn show_prints_the_effective_configuration() {
    let context = Context::new(LogConfig::default());
    let outcome = show(&context).expect("shows");
    assert!(outcome.text.contains("\"level\": \"info\""));
    assert_eq!(outcome.data["level"], "info");
}

#[test]
fn check_config_accepts_a_valid_default_configuration() {
    assert_eq!(check_config(&LogConfig::default()), Ok(()));
}

#[test]
fn check_config_names_an_unknown_default_level() {
    let config = LogConfig {
        level: "loud".into(),
        ..LogConfig::default()
    };
    assert_eq!(
        check_config(&config),
        Err("unknown default level `loud`".to_string())
    );
}

#[test]
fn validate_accepts_a_good_file_and_rejects_a_bad_one() {
    let dir = tempfile::tempdir().expect("creates a temporary directory");

    let good = dir.path().join("good.json");
    std::fs::write(
        &good,
        serde_json::to_string(&LogConfig::default()).expect("serialises"),
    )
    .expect("writes");
    assert!(validate(&good).is_ok());

    let bad = dir.path().join("bad.json");
    std::fs::write(&bad, "{ not json").expect("writes");
    assert!(validate(&bad).is_err());

    let missing = dir.path().join("missing.json");
    assert!(validate(&missing).is_err());
}
