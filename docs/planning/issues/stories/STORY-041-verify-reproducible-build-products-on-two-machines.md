---
id: STORY-041
type: story
title: "Verify reproducible build products on two machines"
status: backlog
resolution: null
priority: medium
epic: EPIC-011
milestone: MS-004
blocked_by: []
blocks: []
relates_to: [STORY-011, TASK-025, GAP-005, GAP-034]
duplicate_of: null
references: [docs/planning/milestones/MS-004-m4-build.md, scripts/repro/gate.py]
commits: []
pull_requests: []
labels: [build, reproducibility]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-041: Verify reproducible build products on two machines

## User story

As a build consumer, I want independent machines building the same pinned fixture to obtain identical content hashes and a diagnostic for a deliberately hidden input.

## Acceptance criteria

- [ ] Pin source revision, toolchain, inputs and fixture; record environments and exact commands on two independent machines and compare all expected product hashes/bytes.
- [ ] Exercise the existing build-twice injected-hidden-input failure, confirm named input diagnostics and clean pass; document differences or blockers rather than claiming success on a single host.
- [ ] Record evidence and run the complete gate. Keep distinct from GAP-005's runtime replay comparison.

## Notes

MS-004 already requires two-machine build equality. EPIC-011's local build-twice proof is valuable but not equivalent to this external acceptance. Hardware access unavailable to owner at review time; use permitted independent runners when available.

## Resolution

Open; requires independent execution evidence.
