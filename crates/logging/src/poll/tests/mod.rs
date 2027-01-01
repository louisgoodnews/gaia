//! Unit tests for `poll`.

use std::fs;
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};

use tracing::level_filters::LevelFilter;
use tracing::subscriber::with_default;
use tracing::{Subscriber, debug};
use tracing_subscriber::layer::{Context, Layer, SubscriberExt};
use tracing_subscriber::registry::Registry;

use crate::control::control_path;
use crate::filter::ScopeFilter;
use crate::poll::{Watch, poll_once};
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

fn reloads_at_info() -> Reloads {
    Reloads::new(ScopeFilter {
        rules: Vec::new(),
        default: LevelFilter::INFO,
    })
}

#[test]
fn a_missing_file_changes_nothing() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let mut watch = Watch::default();
    poll_once(&control_path(root.path()), &reloads_at_info(), &mut watch);
    assert!(watch.seen.is_none());
    assert!(!watch.failing);
}

#[test]
fn a_changed_file_is_applied_and_an_unchanged_one_is_not_read_again() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let path = control_path(root.path());
    fs::write(&path, r#"{"directives":"gaia_logging=debug"}"#).expect("writes the control file");
    let mut reloads = reloads_at_info();
    let counter = Counter::default();
    let subscriber = Registry::default().with(counter.clone().with_filter(gate(&mut reloads)));
    let mut watch = Watch::default();
    with_default(subscriber, || {
        poll_once(&path, &reloads, &mut watch);
        poll_once(&path, &reloads, &mut watch);
        debug!(target: "probe", "after the poll");
    });
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
    assert!(watch.seen.is_some());
}

#[test]
fn a_file_that_does_not_parse_keeps_the_last_good_directives() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let path = control_path(root.path());
    let mut reloads = reloads_at_info();
    let counter = Counter::default();
    let subscriber = Registry::default().with(counter.clone().with_filter(gate(&mut reloads)));
    let mut watch = Watch::default();
    with_default(subscriber, || {
        fs::write(&path, r#"{"directives":"gaia_logging=debug"}"#)
            .expect("writes the control file");
        poll_once(&path, &reloads, &mut watch);
        fs::write(&path, "not json").expect("writes the broken control file");
        poll_once(&path, &reloads, &mut watch);
        debug!(target: "probe", "still debug");
    });
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
    assert_eq!(watch.seen.as_deref(), Some("not json"));
}

#[test]
fn a_file_present_at_start_is_not_applied_but_a_later_write_is() {
    let root = tempfile::tempdir().expect("creates a temporary directory");
    let path = control_path(root.path());
    fs::write(&path, r#"{"directives":"gaia_logging=debug"}"#)
        .expect("writes the stale control file");
    let mut reloads = reloads_at_info();
    let counter = Counter::default();
    let subscriber = Registry::default().with(counter.clone().with_filter(gate(&mut reloads)));
    let mut watch = Watch::baseline(&path);
    with_default(subscriber, || {
        poll_once(&path, &reloads, &mut watch);
        debug!(target: "probe", "not applied");
        fs::write(&path, r#"{"directives":"gaia_logging=debug,info"}"#)
            .expect("writes the new control file");
        poll_once(&path, &reloads, &mut watch);
        debug!(target: "probe", "applied");
    });
    assert_eq!(counter.0.load(Ordering::SeqCst), 1);
}
