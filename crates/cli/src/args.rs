//! The command-line arguments, as data. Clap derives the parser and the help from these types.

use std::path::PathBuf;

use clap::{Args, Parser, Subcommand, ValueEnum};
use clap_complete::Shell;

use crate::format::OutputFormat;
use crate::groups::{AppCommand, ConfigCommand, DebugCommand, LogCommand};

/// Operate the application from the command line, for debugging and development.
#[derive(Debug, Parser)]
#[command(name = "gaia", version)]
pub struct Cli {
    /// How to print the result: `text` for people, `json` for machines.
    #[arg(long, global = true, value_enum, default_value = "text")]
    pub format: OutputFormat,

    /// A JSON logging configuration file. Overrides the path in `AGENTIC_STARTER_CONFIG`.
    #[arg(long, global = true, value_name = "PATH")]
    pub config: Option<PathBuf>,

    /// Logging options. Each one overrides the configuration file and the environment.
    #[command(flatten)]
    pub log: LogArgs,

    /// The command to run. With no command, the application greets.
    #[command(subcommand)]
    pub command: Option<Command>,
}

/// The logging options the command line sets. A value that is not given keeps the lower source.
#[derive(Debug, Default, Args)]
pub struct LogArgs {
    /// The level for events no directive matches, such as `debug`.
    #[arg(long, global = true, value_name = "LEVEL")]
    pub log_level: Option<String>,

    /// Scope directives, such as `info,my_crate::parser=debug`.
    #[arg(long, global = true, value_name = "DIRECTIVES")]
    pub log_directives: Option<String>,

    /// The format of every log sink: `human` for people, `json` for machines.
    #[arg(long, global = true, value_enum, value_name = "FORMAT")]
    pub log_format: Option<LogFormat>,
}

/// The log output formats the command line accepts.
#[derive(Clone, Copy, Debug, PartialEq, Eq, ValueEnum)]
pub enum LogFormat {
    /// One line per event, for people.
    Human,
    /// One JSON object per line, for machines.
    Json,
}

/// The top-level commands.
#[derive(Debug, Subcommand)]
pub enum Command {
    /// Print the version of the command-line crate.
    Version,

    /// Operate the application.
    App {
        /// The `app` action.
        #[command(subcommand)]
        command: AppCommand,
    },

    /// Show and check the logging configuration.
    Config {
        /// The `config` action.
        #[command(subcommand)]
        command: ConfigCommand,
    },

    /// Explain log directives and read log files.
    Log {
        /// The `log` action.
        #[command(subcommand)]
        command: LogCommand,
    },

    /// Inspect state, run health checks and read crash reports.
    Debug {
        /// The `debug` action.
        #[command(subcommand)]
        command: DebugCommand,
    },

    /// Print a shell completion script for the named shell.
    Completions {
        /// The shell to generate the script for.
        shell: Shell,
    },
}

#[cfg(test)]
mod tests;
