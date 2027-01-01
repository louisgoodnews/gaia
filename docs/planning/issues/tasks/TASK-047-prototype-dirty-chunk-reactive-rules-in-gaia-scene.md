---
id: TASK-047
type: task
title: "Prototype dirty-chunk reactive rules in gaia.scene"
status: backlog
resolution: null
priority: medium
story: STORY-033
milestone: MS-009
blocked_by: [TASK-044, TASK-045]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, crates/scene/systems.blood]
commits: []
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
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

When closed: what was delivered, with links to commits or PRs. When dropped: why.

## Notes

Implements Proposal C of `docs/vision/REPORT-004-causal-event-streams.md`.
