---
id: STORY-046
type: story
title: "Enforce declared platform adapter boundaries"
status: backlog
resolution: null
priority: high
epic: EPIC-035
milestone: MS-010
blocked_by: []
blocks: []
relates_to: [TASK-050, GAP-033, STORY-044, STORY-045]
duplicate_of: null
references: [docs/planning/milestones/MS-010-m10-ui.md, docs/engine/CONTRACT.md, docs/adr/0012-wayland-host-transport.md]
commits: []
pull_requests: []
labels: [capabilities, ui, determinism]
created: 2027-01-02
updated: 2027-01-02
---

# STORY-046: Enforce declared platform adapter boundaries

## User story

As an engine integrator, I want simulation systems unable to reach the display, filesystem or clock except through declared platform adapters so a replay remains independent of the host.

## Acceptance criteria

- [ ] Define the declared adapter integration within the existing contract and host capability restrictions; keep platform operations at the edge and recorded events as the only relevant input to the simulation.
- [ ] Positive and negative tests cover display, file and clock access, including undeclared access rejection; preserve `gaia.theia` pure codec boundaries and the ADR 0012 host separation.
- [ ] Demonstrate a headless deterministic replay and run full checks. Any capability changes require the protected-contract workflow.

## Notes

Can proceed in parallel with rendering, in coordination with TASK-050.

## Resolution

Open.
