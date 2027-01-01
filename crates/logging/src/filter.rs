//! A `tracing` filter that applies the scope rules to each event.

use tracing::level_filters::LevelFilter;
use tracing::subscriber::Interest;
use tracing::{Metadata, Subscriber};
use tracing_subscriber::layer::{Context, Filter};

use crate::rule::{Rule, decide};
use crate::scope::Site;

/// The rules and the default level, applied to every event that a layer sees.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ScopeFilter {
    /// Level rules, in the order they were written.
    pub rules: Vec<Rule>,
    /// The level used when no rule matches.
    pub default: LevelFilter,
}

impl ScopeFilter {
    /// Returns true when an event with `meta` is at or above the level its site is allowed.
    ///
    /// The answer depends only on the metadata and the fixed rules, so it is the same for every
    /// event from one callsite.
    fn passes(&self, meta: &Metadata<'_>) -> bool {
        *meta.level() <= decide(&self.rules, self.default, &site_of(meta))
    }
}

impl<S: Subscriber> Filter<S> for ScopeFilter {
    /// Checks one event. Tracing calls this only for callsites that `callsite_enabled` marked as
    /// sometimes interesting, so this stays the authority for each event.
    fn enabled(&self, meta: &Metadata<'_>, _cx: &Context<'_, S>) -> bool {
        self.passes(meta)
    }

    /// Caches the decision per callsite, so tracing does not re-run the rules for every event.
    fn callsite_enabled(&self, meta: &'static Metadata<'static>) -> Interest {
        if self.passes(meta) {
            Interest::always()
        } else {
            Interest::never()
        }
    }

    /// Returns the most verbose level that a rule or the default can enable, so that tracing can
    /// skip more verbose events early. It is never less verbose than any rule, and so never hides
    /// an event that a rule enables.
    fn max_level_hint(&self) -> Option<LevelFilter> {
        self.rules
            .iter()
            .map(|rule| rule.level)
            .chain(std::iter::once(self.default))
            .max()
    }
}

/// Reads the module path and file of an event into a [`Site`].
#[must_use]
pub fn site_of<'a>(meta: &'a Metadata<'_>) -> Site<'a> {
    Site {
        module: meta.module_path(),
        file: meta.file(),
    }
}

#[cfg(test)]
mod tests;
