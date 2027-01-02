---
id: STORY-038
type: story
title: "Connect causal lineage to real simulation and replay"
status: backlog
resolution: null
priority: high
epic: EPIC-028
milestone: MS-009
blocked_by: [BUG-007, BUG-009]
blocks: []
relates_to: [STORY-032, STORY-033, TASK-045, TASK-046, TASK-047, TASK-048, TASK-049, TASK-050]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/105, https://github.com/louisgoodnews/gaia/issues/105#issuecomment-8302088145, crates/protocol/session.blood, crates/protocol/query_lineage_tests.blood, docs/adr/0011-causal-event-streams.md]
commits: []
pull_requests: []
labels: [events, agents, integration]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-038: Connect causal lineage to real simulation and replay

## User story

As an observing agent, I want normal simulation steps and replay to record authentic inputs, system outcomes and causal state hashes so I can explain a real first divergence, not just query hand-populated fixtures.

## Acceptance criteria

- [ ] Wire declared event read/write phases, deterministic identities and canonical dispatch into the real scheduler-owned scene path. Each ordinary frame has a sealed causal frame linked to its actual state hash, including the empty case.
- [ ] Share the capture path between normal stepping and recorded-input replay; fail closed on unsuccessful frames without partially publishing mismatched ordinary/causal ledgers.
- [ ] Through observer-rights Step / ReadFrame / QueryLineage, trace real input to system to fact to state hash; locate first divergence from an injected fault without manual causal fixtures.
- [ ] Compare clean runs, permitted execution-order permutations and record/replay bytes; cover rights/version refusal and first broken link diagnostics.
- [ ] Preserve capability constraints, telemetry exclusion and pre-sized/zero-allocation simulation contracts; measure overhead against TASK-049, run the full gate and update M9 evidence.

## Notes

On 04aa4f9 two new native regression tests fail as expected (#105). The current Session constructor has a causal ledger but Session.step_frame only appends ordinary facts. Dependencies BUG-007 and BUG-009 are acceptance prerequisites, not a restriction on implementing this story in parallel. Any new dependency or contract change follows Gaia's ADR/owner process.

## Resolution

Open; the primitive implementations from STORY-032/033 remain credited, but actual runtime integration is not proven.
