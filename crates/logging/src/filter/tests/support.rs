//! Fixtures: one event per level from two modules, and ways to observe which events pass a filter.

use std::sync::{Arc, Mutex};

use tracing::subscriber::with_default;
use tracing::{Event, Metadata, Subscriber, debug, error, info, trace, warn};
use tracing_subscriber::layer::{Context, Filter, Layer, SubscriberExt};
use tracing_subscriber::registry::Registry;

use crate::filter::ScopeFilter;

/// The module path of the events logged by [`emit_all`] at this level.
pub const ROOT: &str = module_path!();

/// The module path of the events logged by [`nested::emit`].
pub const NESTED: &str = concat!(module_path!(), "::nested");

type Seen = Arc<Mutex<Vec<&'static Metadata<'static>>>>;

/// Keeps the metadata of every event that reaches it.
struct Capture(Seen);

impl<S: Subscriber> Layer<S> for Capture {
    fn on_event(&self, event: &Event<'_>, _cx: Context<'_, S>) {
        self.0
            .lock()
            .expect("lock is not poisoned")
            .push(event.metadata());
    }
}

/// Answers like a [`ScopeFilter`], and records each answer by callsite name.
struct Recorder {
    inner: ScopeFilter,
    answers: Arc<Mutex<Vec<(&'static str, bool)>>>,
}

impl<S: Subscriber> Filter<S> for Recorder {
    fn enabled(&self, meta: &Metadata<'_>, cx: &Context<'_, S>) -> bool {
        let answer = <ScopeFilter as Filter<S>>::enabled(&self.inner, meta, cx);
        self.answers
            .lock()
            .expect("lock is not poisoned")
            .push((meta.name(), answer));
        answer
    }
}

/// Logs one event at each level from this module and from [`nested`].
pub fn emit_all() {
    trace!("trace event");
    debug!("debug event");
    info!("info event");
    warn!("warn event");
    error!("error event");
    nested::emit();
}

/// Events logged from a module nested in this one, so a rule can name them apart.
pub mod nested {
    use tracing::{debug, error, info, trace, warn};

    /// Logs one event at each level from the nested module.
    pub fn emit() {
        trace!("nested trace event");
        debug!("nested debug event");
        info!("nested info event");
        warn!("nested warn event");
        error!("nested error event");
    }
}

/// Returns the metadata of the ten events that [`emit_all`] logs, in the order they were logged.
pub fn metadata_of_all_events() -> Vec<&'static Metadata<'static>> {
    let seen: Seen = Arc::default();
    run_under(Registry::default().with(Capture(Arc::clone(&seen))));
    seen.lock().expect("lock is not poisoned").clone()
}

/// Returns, for each event that [`emit_all`] logs, the answer that `filter.enabled` gave.
pub fn enabled_results(filter: ScopeFilter) -> Vec<(&'static str, bool)> {
    let answers = Arc::new(Mutex::new(Vec::new()));
    let recorder = Recorder {
        inner: filter,
        answers: Arc::clone(&answers),
    };
    run_under(Registry::default().with(Capture(Arc::default()).with_filter(recorder)));
    answers.lock().expect("lock is not poisoned").clone()
}

fn run_under<S>(subscriber: S)
where
    S: Subscriber + Send + Sync + 'static,
{
    with_default(subscriber, emit_all);
}
