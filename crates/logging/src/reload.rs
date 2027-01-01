//! The reloadable filter. Each sink gets one reload handle, so that a running process replaces the
//! rules of every sink at once.

use tracing::Subscriber;
use tracing_subscriber::reload;

use crate::filter::ScopeFilter;
use crate::rule::Rule;

/// Replaces the filter of one sink. It fails when the subscriber that holds that sink is gone.
type Replace = Box<dyn Fn(ScopeFilter) -> Result<(), reload::Error> + Send + Sync + 'static>;

/// The reload handles of every sink, and the default level that all of them keep.
pub struct Reloads {
    /// The filter that every new gate starts from. Its default level is kept by [`Reloads::apply`].
    initial: ScopeFilter,
    /// One replacement function for each gate that [`gate`] has returned.
    replacers: Vec<Replace>,
}

impl Reloads {
    /// Starts with `filter`, the filter that every gate created afterwards starts from.
    #[must_use]
    pub fn new(filter: ScopeFilter) -> Self {
        Self {
            initial: filter,
            replacers: Vec::new(),
        }
    }

    /// Replaces the rules of every gate with `rules`, and keeps the default level.
    ///
    /// # Errors
    ///
    /// Returns the first [`reload::Error`] from a sink whose subscriber is gone. The sinks before
    /// it have already changed.
    pub fn apply(&self, rules: Vec<Rule>) -> Result<(), reload::Error> {
        let default = self.initial.default;
        self.replacers.iter().try_for_each(|replace| {
            replace(ScopeFilter {
                rules: rules.clone(),
                default,
            })
        })
    }
}

/// Returns a reloadable filter for one sink. Its handle is kept, so that [`Reloads::apply`]
/// changes this sink too.
pub fn gate<S: Subscriber + 'static>(reloads: &mut Reloads) -> reload::Layer<ScopeFilter, S> {
    let (layer, handle) = reload::Layer::new(reloads.initial.clone());
    reloads
        .replacers
        .push(Box::new(move |filter: ScopeFilter| handle.reload(filter)));
    layer
}

#[cfg(test)]
mod tests;
