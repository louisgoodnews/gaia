//! The state that commands read: configuration, snapshots, health checks and the crash directory.

use std::path::PathBuf;

use gaia_debugging::{Check, Provider, Registry, register};
use gaia_logging::LogConfig;

use crate::commands::{config, version};

/// The environment variable that holds scope directives, for example `info,my_crate=debug`.
pub const LOG_ENV: &str = "AGENTIC_LOG";

/// The environment variable that holds the path of the logging configuration file.
pub const CONFIG_ENV: &str = "AGENTIC_STARTER_CONFIG";

/// Where crash reports are written and read, relative to the working directory.
pub const CRASH_DIR: &str = "crash-reports";

/// Everything a command may read.
#[derive(Debug)]
pub struct Context {
    /// The logging configuration in effect.
    pub config: LogConfig,
    /// The registered state snapshots.
    pub registry: Registry,
    /// The health checks that `debug check` runs.
    pub checks: Vec<Check>,
    /// The directory that holds crash reports.
    pub crash_dir: PathBuf,
}

impl Context {
    /// Builds the context for `config`, with the command-line crate's own snapshot and check.
    #[must_use]
    pub fn new(config: LogConfig) -> Self {
        Self {
            config,
            registry: register(
                Registry::default(),
                Provider {
                    name: "cli",
                    read: version::snapshot,
                },
            ),
            checks: vec![Check {
                name: "log-directives",
                run: config::directives_check,
            }],
            crash_dir: PathBuf::from(CRASH_DIR),
        }
    }
}
