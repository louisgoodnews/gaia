---
id: STORY-043
type: story
title: "Measure one neural pass against its reference"
status: backlog
resolution: null
priority: medium
epic: EPIC-034
milestone: MS-005
blocked_by: [STORY-042]
blocks: []
relates_to: [EPIC-004, MS-005]
duplicate_of: null
references: [docs/planning/milestones/MS-005-m5-render.md, docs/vision/VISION.md]
commits: []
pull_requests: []
labels: [render, neural]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-043: Measure one neural pass against its reference

## User story

As an engine developer, I want one neural pass with its reference path so quality, cost and fallback are measured rather than assumed.

## Acceptance criteria

- [ ] Choose one pass through the existing vision/decision process, run it behind a working reference, and define the comparison metric and fixture before measuring.
- [ ] Record accuracy/quality and cost with reproducible commands, exercise fallback, and demonstrate that simulation state/hash does not depend on presentation.
- [ ] Run relevant native tests and full gate, document limits. No requirement to build a general neural renderer.

## Resolution

Open.
