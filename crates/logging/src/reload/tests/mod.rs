//! Unit tests for `reload`.

use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};

use tracing::level_filters::LevelFilter;
use tracing::subscriber::with_default;
use tracing::{Subscriber, debug};
use tracing_subscriber::layer::{Context, Layer, SubscriberExt};
use tracing_subscriber::registry::Registry;

use crate::directive::parse_directives;
use crate::filter::ScopeFilter;
use crate::reload::{Reloads, gate};

/// Counts the events with the probe target, so that a test can see what the filter let through.
#[derive(Clone, Default)]
struct Counter(Arc<AtomicUsize>);

impl<S: Subscriber> Layer<S> for Counter {
    fn on_event(&self, event: &tracing::Event<'_>, _cx: Context<'_, S>) {
        if event.metadata().target() == "probe" {
            self.0.fetch_add(1, Ordering::SeqCst);
        }
    }
}

fn info_only() -> ScopeFilter {
    ScopeFilter {
        rules: Vec::new(),
        default: LevelFilter::INFO,
    }
}

#[test]
fn a_gate_starts_with_the_initial_filter() {
    let mut reloads = Reloads::new(info_only());
    let counter = Counter::default();
    let subscriber = Registry::default().with(counter.clone().with_filter(gate(&mut reloads)));
    with_default(subscriber, || debug!(target: "probe", "hidden"));
    assert_eq!(counter.0.load(Ordering::SeqCst), 0);
}

#[test]
fn apply_changes_what_the_gate_lets_through() {
    let mut reloads = Reloads::new(info_only());
    let counter = Counter::default();
    let subscriber = Registry::default().with(counter.clone().with_filter(gate(&mut reloads)));
    with_default(subscriber, || {
        debug!(target: "probe", "before");
        let rules = parse_directives("gaia_logging=debug").expect("parses");
        reloads.apply(rules).expect("the sink is still alive");
        debug!(target: "probe", "after");
    });
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
}

#[test]
fn apply_changes_every_gate() {
    let mut reloads = Reloads::new(info_only());
    let first = Counter::default();
    let second = Counter::default();
    let subscriber = Registry::default()
        .with(first.clone().with_filter(gate(&mut reloads)))
        .with(second.clone().with_filter(gate(&mut reloads)));
    with_default(subscriber, || {
        let rules = parse_directives("gaia_logging=debug").expect("parses");
        reloads.apply(rules).expect("the sinks are alive");
        debug!(target: "probe", "both");
    });
    assert_eq!(first.0.load(Ordering::SeqCst), 1);
    assert_eq!(second.0.load(Ordering::SeqCst), 1);
}

#[test]
fn apply_keeps_the_default_level() {
    let mut reloads = Reloads::new(info_only());
    let counter = Counter::default();
    let subscriber = Registry::default().with(counter.clone().with_filter(gate(&mut reloads)));
    with_default(subscriber, || {
        reloads.apply(Vec::new()).expect("the sink is alive");
        debug!(target: "probe", "still hidden");
    });
    assert_eq!(counter.0.load(Ordering::SeqCst), 0);
}
