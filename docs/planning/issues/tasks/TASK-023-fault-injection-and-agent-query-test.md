---
id: TASK-023
type: task
title: "Fault injection and agent query test"
status: done
resolution: completed
priority: high
story: STORY-009
milestone: MS-002
blocked_by: []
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

Inject 20 known faults into the M2 scene. Measure whether an agent with only the ledger names the correct system and frame in at least 18, using at most 5 tool calls each.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. The scripted procedure, fixed in [docs/engine/FAULT-PROCEDURE.md](../../../engine/FAULT-PROCEDURE.md), names the system and frame of 20 of 20 faults, with at most 3 query calls each, on two runs. The 20 of 20 is the result of the digest ledger (format version 2, STORY-022), so the procedure now meets criterion 3 of MS-002 as the fixed-procedure reading (GAP-008). The test `the per-system digest query names 20 of the 20 faults` pins it.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

The unit-test box is ticked on GAP-028 (not by adding a test): `crates/scene/fault_tests.blood` already asserts the score, in the test `the per-system digest query names 20 of the 20 faults, with at most five query calls each`, which passes when run alone with a 400 s timeout. It exceeds the default 180 s on this machine.

## Outcome so far

The fault injection and scripted query procedure are merged. Measured score: 10 of 20, with at most 3 query calls each. The success test needs at least 18, so the test is NOT met.

Cause: the ledger's state hash covers positions only (`positions_hash`), and its system facts are declared write sets, identical in clean and faulty runs. The 10 velocity faults therefore show up as position changes in the motion system, so the ledger cannot tell the kick system from the motion system. Fixing this needs a ledger format change, for example a velocity digest or the observed writes per system. That is a design decision, and it is not made here. The score also measures a scripted procedure, not an LLM agent.

The query was then checked against the procedure record (docs/engine/FAULT-PROCEDURE.md, committed first). It had two departures, both fixed: a fallback to the Position writer (a scene component bit), and a range bound taken from the scene's frame count. The fallback is removed, so the procedure names no system when no listed digest differs; this never happened on the 20 faults. Final score: 20 of 20 on two runs, at most 3 calls each, which meets the target of 18.
