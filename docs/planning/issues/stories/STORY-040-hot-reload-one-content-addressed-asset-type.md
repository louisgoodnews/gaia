---
id: STORY-040
type: story
title: "Hot reload one content-addressed asset type"
status: backlog
resolution: null
priority: medium
epic: EPIC-005
milestone: MS-004
blocked_by: []
blocks: []
relates_to: [STORY-005, TASK-014, GAP-014]
duplicate_of: null
references: [docs/planning/milestones/MS-004-m4-build.md, docs/engine/gpak-v0.md, docs/adr/0007-gpak-content-addressed-container.md]
commits: []
pull_requests: []
labels: [assets, build]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-040: Hot reload one content-addressed asset type

## User story

As a content developer, I want one supported asset type to reload from a verified gpak change without restarting the running scene.

## Acceptance criteria

- [ ] Select one asset type within approved gpak rules; verify content hash, replace the changed payload and leave unchanged content untouched.
- [ ] Integrate reload at the cold edge with an explicit safe handoff; invalid packs retain the previous valid asset and report the error. No filesystem/watch timing enters simulation hashes.
- [ ] Demonstrate a changed asset in a running consumer and regression tests for unchanged, invalid and changed data; run the full gate.

## Notes

This is the existing MS-004 hot-reload exit, explicitly deferred by EPIC-005; not a new format or a request to change content-defined chunking.

## Resolution

Open.
