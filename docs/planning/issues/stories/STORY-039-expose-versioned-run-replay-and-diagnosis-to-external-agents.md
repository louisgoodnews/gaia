---
id: STORY-039
type: story
title: "Expose versioned run replay and diagnosis to external agents"
status: backlog
resolution: null
priority: high
epic: EPIC-025
milestone: MS-008
blocked_by: [BUG-010]
blocks: []
relates_to: [STORY-026, STORY-027, STORY-028, STORY-029, STORY-030, STORY-038, GAP-005, STORY-037]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/12, https://github.com/louisgoodnews/gaia/issues/12#issuecomment-8301420265, docs/engine/FAULT-PROTOCOL-PROCEDURE.md, app/main.blood, crates/protocol/]
commits: []
pull_requests: []
labels: [agents, protocol, cli]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-039: Expose versioned run replay and diagnosis to external agents

## User story

As an external agent, I want to run and inspect a scene, record and replay inputs, and diagnose errors through a stable machine-readable CLI/control boundary without direct engine data access.

## Acceptance criteria

- [ ] Provide runnable process-level run/step/replay/frame inspection/diagnosis commands with documented machine-readable results, stable errors and versioned request/response semantics.
- [ ] Enforce observer/operator rights at the trusted boundary, not caller-selected grants or direct public internals; verify unknown command/version and out-of-rights refusal without mutation.
- [ ] Export exact input sequence and all 600 ordered frame hashes to support GAP-005 (record pinned fixture, SHA and environment). A replay produces byte-identical hashes.
- [ ] Preserve banner, gpak inspect and query_lineage; enforce real CLI/protocol parity (BUG-010), check schemas against implementation and run native binary end-to-end controls plus the full gate.
- [ ] Exercise protocol-only fault localisation against the existing fixed qualification; do not claim remote network control or engine source editing.

## Notes

M8 work was owner-approved independently of milestone ordering. #12 candidate contains scoped native CLI and checker proof; no full gate pass. Coordinate with STORY-038 for real causal lineage and GAP-005 for external comparison.

## Resolution

Open.
