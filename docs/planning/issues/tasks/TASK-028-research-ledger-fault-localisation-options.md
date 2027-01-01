---
id: TASK-028
type: task
title: "Research the ledger format options for localising faults"
status: in-progress
resolution: null
priority: high
story: STORY-009
milestone: MS-002
blocked_by: []
blocks: [TASK-023]
relates_to: [GAP-003, TASK-022, TASK-023]
duplicate_of: null
references: [docs/engine/FRAME-LEDGER.md, docs/vision/VISION.md, docs/planning/issues/gaps/GAP-003-ledger-cannot-localise-kick-vs-motion-faults.md]
commits: []
pull_requests: []
labels: [research]
created: 2027-01-01
updated: 2027-01-01
---
# TASK-028: Research the ledger format options for localising faults

## Description

GAP-003 asks how the frame ledger can localise a kick fault to the kick system. Research the options, measure each one
on the TASK-023 fault set, and write a recommendation with its costs, so the user can accept or reject it.

## Definition of done

- [ ] Each option is prototyped on a branch, not merged
- [ ] Each option is scored with the TASK-023 fault set and the scripted query, and the score is reported
- [ ] Each option's cost is measured: bytes per frame in the ledger, and the frame-time share against the 5 percent budget
- [ ] A recommendation is written in docs/engine/ with the options, the measurements, the risks and a clear choice
- [ ] The recommendation names what the user must accept, and any ADR it needs
- [ ] No change to docs/planning/ or CHANGELOG.md; no merge to the main branch

## Resolution

## Notes
