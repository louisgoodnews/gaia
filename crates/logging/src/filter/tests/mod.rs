//! Tests for the callsite decision, the level hint, and the agreement between `enabled` and
//! `callsite_enabled`.

mod support;

use tracing::Metadata;
use tracing::level_filters::LevelFilter;
use tracing::subscriber::Interest;
use tracing_subscriber::layer::Filter;
use tracing_subscriber::registry::Registry;

use crate::filter::ScopeFilter;
use crate::rule::Rule;
use crate::scope::Scope;
use support::{NESTED, ROOT};

/// Asks the filter for the callsite interest. The subscriber type is fixed because the answer
/// does not depend on it.
fn interest(filter: &ScopeFilter, meta: &'static Metadata<'static>) -> Interest {
    <ScopeFilter as Filter<Registry>>::callsite_enabled(filter, meta)
}

/// Asks the filter for its level hint. The subscriber type is fixed because the answer does not
/// depend on it.
fn hint(filter: &ScopeFilter) -> Option<LevelFilter> {
    <ScopeFilter as Filter<Registry>>::max_level_hint(filter)
}

fn rules_filter() -> ScopeFilter {
    ScopeFilter {
        rules: vec![
            Rule {
                scope: Scope::Module(ROOT.into()),
                level: LevelFilter::INFO,
            },
            Rule {
                scope: Scope::Module(NESTED.into()),
                level: LevelFilter::DEBUG,
            },
        ],
        default: LevelFilter::WARN,
    }
}

#[test]
fn callsite_enabled_follows_the_matching_rule() {
    let filter = rules_filter();
    let events = support::metadata_of_all_events();
    assert_eq!(events.len(), 10);
    for meta in events {
        let limit = if meta.module_path() == Some(NESTED) {
            LevelFilter::DEBUG
        } else {
            LevelFilter::INFO
        };
        let want = *meta.level() <= limit;
        let answer = interest(&filter, meta);
        assert_eq!(answer.is_always(), want, "callsite {}", meta.name());
        assert_eq!(answer.is_never(), !want, "callsite {}", meta.name());
    }
}

#[test]
fn callsite_enabled_uses_the_default_when_no_rule_matches() {
    let filter = ScopeFilter {
        rules: vec![Rule {
            scope: Scope::Module("some::other".into()),
            level: LevelFilter::TRACE,
        }],
        default: LevelFilter::WARN,
    };
    for meta in support::metadata_of_all_events() {
        let want = *meta.level() <= LevelFilter::WARN;
        assert_eq!(
            interest(&filter, meta).is_always(),
            want,
            "callsite {}",
            meta.name()
        );
    }
}

#[test]
fn max_level_hint_is_the_most_verbose_rule_level() {
    assert_eq!(hint(&rules_filter()), Some(LevelFilter::DEBUG));
}

#[test]
fn max_level_hint_counts_the_default_when_it_is_most_verbose() {
    let filter = ScopeFilter {
        rules: vec![Rule {
            scope: Scope::Application,
            level: LevelFilter::INFO,
        }],
        default: LevelFilter::TRACE,
    };
    assert_eq!(hint(&filter), Some(LevelFilter::TRACE));
}

#[test]
fn trace_rule_gives_trace_hint_and_lets_trace_events_through() {
    let filter = ScopeFilter {
        rules: vec![Rule {
            scope: Scope::Application,
            level: LevelFilter::TRACE,
        }],
        default: LevelFilter::ERROR,
    };
    assert_eq!(hint(&filter), Some(LevelFilter::TRACE));
    for meta in support::metadata_of_all_events() {
        assert!(interest(&filter, meta).is_always(), "{}", meta.name());
    }
}

#[test]
fn hint_is_off_when_nothing_is_enabled() {
    let filter = ScopeFilter {
        rules: Vec::new(),
        default: LevelFilter::OFF,
    };
    assert_eq!(hint(&filter), Some(LevelFilter::OFF));
}

#[test]
fn enabled_and_callsite_enabled_agree_for_every_event() {
    let filter = rules_filter();
    let answers = support::enabled_results(filter.clone());
    let events = support::metadata_of_all_events();
    assert_eq!(answers.len(), events.len());
    for meta in events {
        let (_, enabled) = answers
            .iter()
            .find(|(name, _)| *name == meta.name())
            .expect("enabled was asked about every event");
        assert_eq!(
            *enabled,
            interest(&filter, meta).is_always(),
            "callsite {}",
            meta.name()
        );
    }
}
