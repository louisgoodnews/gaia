---
id: EPIC-032
type: epic
title: "Post-M1 performance"
status: backlog
resolution: null
priority: medium
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [STORY-036]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [performance]
created: 2027-01-02
updated: 2027-01-02
---
# EPIC-032: Post-M1 performance

## Summary

Re-measure the Blood baseline of M1 on the current toolchain, and record each result with its spread beside the M1 numbers, so that a change in Blood or the engine shows up as a measured difference rather than a guess.

## Acceptance criteria

- [ ] The M1 Blood baseline benchmarks are rerun on the current toolchain, with the spread of each result recorded.
- [ ] Each result is compared with the M1 figure, and any difference beyond the recorded spread is explained in the story.
- [ ] The comparison is reproducible: the command and the toolchain version are written down.
