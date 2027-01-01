---
id: TASK-047
type: task
title: "Prototype dirty-chunk reactive rules in gaia.scene"
status: done
resolution: completed
priority: medium
story: STORY-033
milestone: MS-009
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, crates/scene/systems.blood]
commits: [5a89414]
pull_requests: []
labels: [events, reactive, scene]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-047: Prototype dirty-chunk reactive rules in gaia.scene

## Description

Build a small prototype in `gaia.scene` expressing reaction logic as declarative pure rules over dirty chunks and event facts (emitting derived facts tagged with the parent `fact_id`), demonstrating decoupling comparable to pub/sub callbacks without re-entrancy or hidden side effects.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Completed. `gaia.scene` evaluates declarative rules over an explicit dirty set. A rule is a chunk predicate and an output stage. The walk order is dirty chunk id, then trigger `fact_id`, then `rule_id`, so registration order is not a key. Each derived fact stores `causal_parent` as the triggering `fact_id` and stage `STAGE_REACTIVE`. `append_derived` calls `push_causal_fact` and does not change it. The evaluator takes no callback. A nested call emits nothing. Format 3, the causal record layout, and the M2 replay path are unchanged. The scene package check passed on 5a89414 (77 tests). The full check is recorded on the close commit.

## Notes

Implements Proposal C of `docs/vision/REPORT-004-causal-event-streams.md`.
