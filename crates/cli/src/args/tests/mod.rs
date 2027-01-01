//! Unit tests for `args`.

use std::path::Path;

use clap::Parser;

use crate::args::{Cli, Command, LogFormat};
use crate::format::OutputFormat;
use crate::groups::{DebugCommand, LogCommand};

fn parse(words: &[&str]) -> Result<Cli, clap::Error> {
    Cli::try_parse_from(std::iter::once("gaia").chain(words.iter().copied()))
}

#[test]
fn no_command_is_allowed_and_defaults_to_text() {
    let cli = parse(&[]).expect("parses");
    assert!(cli.command.is_none());
    assert_eq!(cli.format, OutputFormat::Text);
}

#[test]
fn format_flag_is_global() {
    let cli = parse(&["version", "--format", "json"]).expect("parses");
    assert_eq!(cli.format, OutputFormat::Json);
    assert!(matches!(cli.command, Some(Command::Version)));
}

#[test]
fn log_tail_takes_a_file_and_a_line_count() {
    let cli = parse(&["log", "tail", "app.log", "-n", "5"]).expect("parses");
    match cli.command {
        Some(Command::Log {
            command: LogCommand::Tail { lines, .. },
        }) => assert_eq!(lines, 5),
        other => panic!("unexpected command: {other:?}"),
    }
}

#[test]
fn debug_crashes_directory_is_optional() {
    let cli = parse(&["debug", "crashes"]).expect("parses");
    assert!(matches!(
        cli.command,
        Some(Command::Debug {
            command: DebugCommand::Crashes { dir: None }
        })
    ));
}

#[test]
fn unknown_command_is_a_usage_error() {
    assert!(parse(&["explode"]).is_err());
}

#[test]
fn config_and_log_flags_are_global() {
    let cli = parse(&[
        "--config",
        "log.json",
        "version",
        "--log-level",
        "debug",
        "--log-format",
        "json",
    ])
    .expect("parses");
    assert_eq!(cli.config.as_deref(), Some(Path::new("log.json")));
    assert_eq!(cli.log.log_level.as_deref(), Some("debug"));
    assert_eq!(cli.log.log_format, Some(LogFormat::Json));
    assert!(cli.log.log_directives.is_none());
}

#[test]
fn an_unknown_log_format_is_a_usage_error() {
    assert!(parse(&["--log-format", "xml", "version"]).is_err());
}
