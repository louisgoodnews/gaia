---
id: TASK-043
type: task
title: "Implement region-backed event streams"
status: backlog
resolution: null
priority: medium
story: STORY-031
milestone: MS-009
blocked_by: [TASK-042]
blocks: [TASK-044, TASK-045]
relates_to: []
duplicate_of: null
references: [docs/vision/REPORT-004-causal-event-streams.md, crates/region/region.blood, crates/phoebe/world.blood]
commits: []
pull_requests: []
labels: [events, region]
created: 2027-01-01
updated: 2027-01-01
---

# TASK-043: Implement region-backed event streams

## Description

Implement typed, append-only `EventStream<T>` buffers backed by `gaia.region` so emission appends plain-data structs in write phases and consumers observe frozen, read-only slices in subsequent read phases with zero heap allocations and no re-entrant callbacks. Keep every `.blood` file within the 150-line rule.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

When closed: what was delivered, with links to commits or PRs. When dropped: why.

## Notes

Follows the ADR produced in `TASK-042`.
