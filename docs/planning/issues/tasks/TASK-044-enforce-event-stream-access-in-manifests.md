---
id: TASK-044
type: task
title: "Enforce event stream access in manifests"
status: backlog
resolution: null
priority: medium
story: STORY-031
milestone: MS-009
blocked_by: [TASK-043]
blocks: [TASK-047]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, docs/engine/SYSTEM-MANIFEST.md, tools/manifest/check.blood]
commits: []
pull_requests: []
labels: [events, manifests, tooling]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-044: Enforce event stream access in manifests

## Description

Extend `tools/manifest` (and `gaia.themis` declarations where needed) so system manifests declare `reads` and `writes` on event streams, and CI rejects undeclared stream access as well as ambiguous equal-priority ordering without a deterministic tie-breaker.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated (clean and violation fixtures)
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

When closed: what was delivered, with links to commits or PRs. When dropped: why.

## Notes

Builds on `TASK-021` manifest checking and `TASK-043` stream types.
