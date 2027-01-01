---
id: EPIC-031
type: epic
title: "One measured explore prototype"
status: backlog
resolution: null
priority: medium
milestone: MS-007
blocked_by: [EPIC-030]
blocks: [EPIC-020, STORY-020]
relates_to: [STORY-035]
duplicate_of: null
references: [docs/vision/VISION.md, docs/planning/issues/gaps/GAP-016-how-does-blood-dispatch-for-the-interaction-rules.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# EPIC-031: One measured explore prototype

## Summary

One approach from vision 6.5, 6.7 or 6.8 is chosen from measured results and prototyped, based on M2 to M6. This is the exit line of MS-007.

## Acceptance criteria

- [ ] One approach is chosen from measured results and prototyped.

## Notes

Choosing more than one approach is out of scope (MS-007). This epic does not pick 6.5, 6.7 or 6.8. GAP-016 is accepted for 6.5 only: if that approach is the one chosen, dispatch is a registered table of fn values keyed by integer kind ids, with a named PairError for unregistered pairs, checked by a Gaia generator. The choice still comes from measured results.
