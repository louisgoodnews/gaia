---
id: TASK-023
type: task
title: "Fault injection and agent query test"
status: blocked
resolution: null
priority: high
story: STORY-009
milestone: MS-002
blocked_by: [TASK-022, TASK-027, GAP-003, TASK-028]
blocks: []
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-023: Fault injection and agent query test

## Description

Inject 20 known faults into the M1 scene. Measure whether an agent with only the ledger names the correct system and frame in at least 18, using at most 5 tool calls each.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Not started.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

## Outcome so far

The fault injection and scripted query procedure are merged. Measured score: 10 of 20, with at most 3 query calls each. The success test needs at least 18, so the test is NOT met.

Cause: the ledger's state hash covers positions only (`positions_hash`), and its system facts are declared write sets, identical in clean and faulty runs. The 10 velocity faults therefore show up as position changes in the motion system, so the ledger cannot tell the kick system from the motion system. Fixing this needs a ledger format change, for example a velocity digest or the observed writes per system. That is a design decision, and it is not made here. The score also measures a scripted procedure, not an LLM agent.
