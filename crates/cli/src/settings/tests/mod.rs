//! Unit tests for the settings module: precedence, the choice of file, and file errors.

mod file;

use std::fs;
use std::path::{Path, PathBuf};

use gaia_logging::{Format, LogConfig};
use tempfile::{TempDir, tempdir};

use super::{SettingsError, config_path, resolve};
use crate::args::{LogArgs, LogFormat};

fn no_flags() -> LogArgs {
    LogArgs::default()
}

fn write_file(dir: &TempDir, name: &str, text: &str) -> PathBuf {
    let path = dir.path().join(name);
    fs::write(&path, text).expect("the temporary directory is writable");
    path
}

#[test]
fn nothing_set_gives_the_defaults() {
    let config = resolve(None, None, None, &no_flags()).expect("resolves");
    assert_eq!(config, LogConfig::default());
}

#[test]
fn the_file_sets_the_base() {
    let dir = tempdir().expect("temp dir");
    let path = write_file(&dir, "log.json", r#"{"level":"debug","format":"json"}"#);
    let config = resolve(Some(path.as_path()), None, None, &no_flags()).expect("resolves");
    assert_eq!(config.level, "debug");
    assert_eq!(config.format, Format::Json);
    assert_eq!(config.directives, "");
}

#[test]
fn the_environment_overrides_the_file() {
    let dir = tempdir().expect("temp dir");
    let path = write_file(&dir, "log.json", r#"{"directives":"info,a=trace"}"#);
    let config =
        resolve(Some(path.as_path()), None, Some("warn".into()), &no_flags()).expect("resolves");
    assert_eq!(config.directives, "warn");
}

#[test]
fn a_flag_overrides_the_environment_and_the_file() {
    let dir = tempdir().expect("temp dir");
    let path = write_file(&dir, "log.json", r#"{"level":"debug","directives":"info"}"#);
    let flags = LogArgs {
        log_level: Some("error".into()),
        log_directives: Some("x=trace".into()),
        log_format: Some(LogFormat::Json),
    };
    let config =
        resolve(Some(path.as_path()), None, Some("warn".into()), &flags).expect("resolves");
    assert_eq!(config.level, "error");
    assert_eq!(config.directives, "x=trace");
    assert_eq!(config.format, Format::Json);
}

#[test]
fn a_missing_flag_keeps_the_value_below_it() {
    let dir = tempdir().expect("temp dir");
    let path = write_file(&dir, "log.json", r#"{"level":"debug"}"#);
    let flags = LogArgs {
        log_level: None,
        log_directives: Some("y=warn".into()),
        log_format: None,
    };
    let config = resolve(Some(path.as_path()), None, None, &flags).expect("resolves");
    assert_eq!(config.level, "debug");
    assert_eq!(config.directives, "y=warn");
}

#[test]
fn a_file_block_sets_the_file_sink() {
    let dir = tempdir().expect("temp dir");
    let text = r#"{"file":{"directory":"logs","prefix":"app","rotation":"daily","keep":3}}"#;
    let path = write_file(&dir, "log.json", text);
    let config = resolve(Some(path.as_path()), None, None, &no_flags()).expect("resolves");
    let file = config.file.expect("the file sink is set");
    assert_eq!(file.prefix, "app");
    assert_eq!(file.keep, 3);
}

#[test]
fn a_flag_path_beats_the_environment_path() {
    let dir = tempdir().expect("temp dir");
    let flag_file = write_file(&dir, "flag.json", r#"{"level":"trace"}"#);
    let env_file = write_file(&dir, "env.json", r#"{"level":"warn"}"#);
    let env_path = Some(env_file.display().to_string());
    let config = resolve(Some(flag_file.as_path()), env_path, None, &no_flags()).expect("resolves");
    assert_eq!(config.level, "trace");
}

#[test]
fn the_environment_path_is_used_without_a_flag() {
    let dir = tempdir().expect("temp dir");
    let env_file = write_file(&dir, "env.json", r#"{"level":"warn"}"#);
    let env_path = Some(env_file.display().to_string());
    let config = resolve(None, env_path, None, &no_flags()).expect("resolves");
    assert_eq!(config.level, "warn");
}

#[test]
fn a_missing_file_is_a_read_error() {
    let dir = tempdir().expect("temp dir");
    let missing = dir.path().join("absent.json");
    let result = resolve(Some(missing.as_path()), None, None, &no_flags());
    assert!(matches!(result, Err(SettingsError::Read { .. })));
}

#[test]
fn text_that_is_not_json_is_a_parse_error() {
    let dir = tempdir().expect("temp dir");
    let path = write_file(&dir, "log.json", "{ not json");
    let result = resolve(Some(path.as_path()), None, None, &no_flags());
    assert!(matches!(result, Err(SettingsError::Parse { .. })));
}

#[test]
fn an_unknown_field_is_a_parse_error() {
    let dir = tempdir().expect("temp dir");
    let path = write_file(&dir, "log.json", r#"{"levle":"debug"}"#);
    let result = resolve(Some(path.as_path()), None, None, &no_flags());
    assert!(matches!(result, Err(SettingsError::Parse { .. })));
}

#[test]
fn the_flag_path_is_chosen_first() {
    let flag = Path::new("flag.json");
    assert_eq!(
        config_path(Some(flag), Some("env.json".into())),
        Some(PathBuf::from("flag.json"))
    );
}

#[test]
fn an_empty_environment_path_is_no_path() {
    assert_eq!(config_path(None, Some(String::new())), None);
    assert_eq!(config_path(None, None), None);
}
