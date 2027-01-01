//! The `log` command group: explain directives and read log files.

use std::fs::File;
use std::path::Path;

use gaia_logging::{Rule, Scope, parse_directives, write_control};
use serde_json::{Value, json};

use crate::context::Context;
use crate::error::CommandError;
use crate::format::Outcome;

use self::reverse::read_last_lines;

mod reverse;

/// Runs `log parse <directives>`: prints one line per rule.
///
/// # Errors
///
/// Returns [`CommandError`] when the directives do not parse.
pub fn parse(text: &str) -> Result<Outcome, CommandError> {
    let rules = parse_directives(text).map_err(|error| CommandError::new(error.to_string()))?;
    let lines: Vec<String> = rules.iter().map(describe_rule).collect();
    let data = Value::Array(rules.iter().map(rule_value).collect());
    Ok(Outcome::new(lines.join("\n"), data))
}

/// Runs `log set <directives>`: writes the control file that the running process polls.
///
/// The directives are checked before anything is written. The change needs a file sink, because
/// the control file lives in its log directory.
///
/// # Errors
///
/// Returns [`CommandError`] when no file sink is configured, the directives do not parse, or the
/// control file cannot be written.
pub fn set(text: &str, context: &Context) -> Result<Outcome, CommandError> {
    let Some(file) = &context.config.file else {
        return Err(CommandError::new(
            "runtime log changes are not available: no file sink is configured",
        ));
    };
    let path = write_control(&file.directory, text)
        .map_err(|error| CommandError::new(error.to_string()))?;
    let shown = path.display().to_string();
    Ok(Outcome::new(
        format!("wrote {shown}"),
        json!({ "path": shown, "directives": text }),
    ))
}

/// Runs `log tail <file>`: prints the last `count` lines of the file.
///
/// The file is read from its end in chunks, so memory depends on `count` and the line length, not
/// on the file size. Invalid UTF-8 is replaced with U+FFFD rather than failing the command.
///
/// # Errors
///
/// Returns [`CommandError`] when the file cannot be opened or read.
pub fn tail(path: &Path, count: usize) -> Result<Outcome, CommandError> {
    let fail = |error: std::io::Error| CommandError::new(format!("{}: {error}", path.display()));
    let mut file = File::open(path).map_err(fail)?;
    let lines = read_last_lines(&mut file, count).map_err(fail)?;
    Ok(Outcome::new(lines.join("\n"), json!(lines)))
}

/// Describes a scope in words: `application`, `crate my_crate`, `module a::b` or `file src/x.rs`.
#[must_use]
pub fn describe_scope(scope: &Scope) -> String {
    match scope {
        Scope::Application => "application".to_string(),
        Scope::Crate(name) => format!("crate {name}"),
        Scope::Module(path) => format!("module {path}"),
        Scope::File(path) => format!("file {path}"),
    }
}

/// Describes a rule in one line: `crate my_crate -> DEBUG`.
#[must_use]
pub fn describe_rule(rule: &Rule) -> String {
    format!("{} -> {}", describe_scope(&rule.scope), rule.level)
}

/// Returns a rule as a JSON object with its scope and level.
#[must_use]
pub fn rule_value(rule: &Rule) -> Value {
    json!({ "scope": describe_scope(&rule.scope), "level": rule.level.to_string() })
}

#[cfg(test)]
mod tests;
