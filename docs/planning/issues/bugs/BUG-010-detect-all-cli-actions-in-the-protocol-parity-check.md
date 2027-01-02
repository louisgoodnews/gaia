---
id: BUG-010
type: bug
title: "Detect all CLI actions in the protocol parity check"
status: open
resolution: null
severity: major
priority: high
story: STORY-029
task: null
milestone: MS-008
blocked_by: []
blocks: [STORY-039]
relates_to: [TASK-014, STORY-026]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/12, https://github.com/louisgoodnews/gaia/issues/12#issuecomment-8301420265, app/main.blood, app/cli_actions.toml, scripts/protocol/check_parity.py]
commits: []
pull_requests: []
labels: [protocol, cli]
created: 2027-01-02
updated: 2027-01-02
---

# BUG-010: Detect all CLI actions in the protocol parity check

## Observed behaviour

The checker returns success for one declared action (banner), although `app/main.blood` also supports asset inspection. The qualified-call regular expression misses upper-case type segments such as `gaia.atlas.Pack.read`. Name presence does not establish equivalent behavior.

## Expected behaviour

All real CLI effects are represented by a versioned protocol command; parity fails closed for a missing/misrouted command or unrecognised action.

## Steps to reproduce

1. Run `python3 scripts/protocol/check_parity.py` on 8044a1e. It reports one CLI action.
2. Compare the output to the `inspect` path and Pack methods in app/main.blood.
3. Add regression cases for qualified type/method calls, absent mappings and wrong dispatch.

## Environment

Current code unchanged since 04aa4f9; Python planning/protocol tests pass but do not cover the false pass.

## Root cause

Lowercase-only dotted segment matching and a name-only dispatcher check.

## Acceptance criteria

- [ ] Discover all supported action forms, reject malformed or stale mappings, and map existing asset inspection to equivalent protocol behavior (versioned schemas and rights).
- [ ] Test upper-case qualified calls, missing schema, wrong route and the real CLI/protocol effects, including failures.
- [ ] Preserve gpak inspection and the existing lineage command; run all protocol/checker tests and the full gate.

## Resolution

Open; #12 contains a scoped candidate, not an accepted implementation.
