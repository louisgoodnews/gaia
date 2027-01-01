//! Operates the whole application from the command line, for debugging and development.
//!
//! Every capability is a command. Every command can print JSON, and every command exits with one
//! of the codes in [`exit`]. The command tree is data (see `args` and `groups`), and dispatch is a
//! single `match`.

#![forbid(unsafe_code)]

mod args;
mod commands;
mod completions;
mod context;
mod dispatch;
mod error;
mod exit;
mod format;
mod groups;
mod settings;

use std::path::PathBuf;

use clap::Parser;
use gaia_debugging::{HookSettings, install};
use gaia_logging::{InitError, LogConfig, RecentLines, init};

use crate::args::{Cli, Command};
use crate::context::{CONFIG_ENV, CRASH_DIR, Context, LOG_ENV};
use crate::dispatch::dispatch;
use crate::exit::{Exit, code};
use crate::format::{render, render_error};
use crate::groups::AppCommand;
use crate::settings::resolve;

pub use commands::app::greeting;

/// Runs the command line `args` (including the program name) and returns the exit code.
///
/// Output goes to standard output, and errors go to standard error. The panic hook is installed on
/// every call, and the logging subscriber is installed once per process.
pub fn run<I>(args: I) -> i32
where
    I: IntoIterator<Item = String>,
{
    let arguments: Vec<String> = args.into_iter().collect();
    let cli = match Cli::try_parse_from(arguments.clone()) {
        Ok(cli) => cli,
        Err(error) => {
            let exit = if error.use_stderr() {
                Exit::Usage
            } else {
                Exit::Success
            };
            let _ = error.print();
            return code(exit);
        }
    };

    let config = match resolve(
        cli.config.as_deref(),
        std::env::var(CONFIG_ENV).ok(),
        std::env::var(LOG_ENV).ok(),
        &cli.log,
    ) {
        Ok(config) => config,
        Err(problem) => {
            eprintln!("error: {problem}");
            return code(Exit::Failure);
        }
    };
    let guard = match start_logging(&config) {
        Ok(guard) => guard,
        Err(problem) => {
            eprintln!("error: {problem}");
            return code(Exit::Failure);
        }
    };
    let recent = guard
        .as_ref()
        .map_or_else(RecentLines::new, |guard| guard.recent.clone());
    install_hook(arguments, config.clone(), recent);

    let context = Context::new(config);
    let command = cli.command.unwrap_or(Command::App {
        command: AppCommand::Greet,
    });
    match dispatch(&command, &context) {
        Ok(outcome) => {
            println!("{}", render(&outcome, cli.format));
            code(Exit::Success)
        }
        Err(error) => {
            eprintln!("{}", render_error(&error, cli.format));
            code(Exit::Failure)
        }
    }
}

/// Installs the logging subscriber. A subscriber that is already installed is not an error.
fn start_logging(config: &LogConfig) -> Result<Option<gaia_logging::Guard>, String> {
    match init(config) {
        Ok(guard) => Ok(Some(guard)),
        Err(InitError::AlreadyInitialised) => Ok(None),
        Err(error) => Err(error.to_string()),
    }
}

/// Installs the panic hook, so panics leave a crash report in the crash directory.
fn install_hook(arguments: Vec<String>, config: LogConfig, recent: RecentLines) {
    install(HookSettings {
        report_dir: PathBuf::from(CRASH_DIR),
        version: env!("CARGO_PKG_VERSION").to_string(),
        arguments,
        config,
        recent,
    });
}
