//! Structured logging to the console and to rolling files, configurable per source file, module,
//! crate and application.
//!
//! The crate is built on `tracing`. Its own contribution is the scope model: a list of [`Rule`]s
//! decides the level of each event, and the most specific matching scope wins.

#![forbid(unsafe_code)]

mod config;
mod context;
mod control;
mod directive;
mod error;
mod event_fields;
mod filter;
mod human;
mod json_event;
mod json_fields;
mod json_merge;
mod json_text;
mod level;
mod poll;
mod recent;
mod redact;
mod reload;
mod rule;
mod scope;
mod sensitive;
mod setup;
mod sink;
mod visit;

pub use config::{FileConfig, Format, LogConfig, Rotation, apply_env_value};
pub use context::{ContextId, context_span};
pub use control::{CONTROL_FILE, write_control};
pub use directive::parse_directives;
pub use error::{ControlError, DirectiveError, InitError};
pub use filter::ScopeFilter;
pub use level::parse_level;
pub use recent::RecentLines;
pub use redact::{PLACEHOLDER, Redacted};
pub use rule::{Rule, decide};
pub use scope::{Scope, Site, matches, specificity};
pub use sensitive::is_sensitive_name;
pub use setup::{Guard, init};
pub use tracing::level_filters::LevelFilter;
pub use tracing::{
    Level, Span, debug, debug_span, error, error_span, info, info_span, span, trace, trace_span,
    warn, warn_span,
};
