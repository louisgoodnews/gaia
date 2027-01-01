---
id: TASK-016
type: task
title: "Confirm the Blood features in vision 3.1"
status: done
resolution: completed
priority: high
story: STORY-007
milestone: MS-001
blocked_by: []
blocks: [TASK-017]
relates_to: []
duplicate_of: null
references: [docs/vision/VISION.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-016: Confirm the Blood features in vision 3.1

## Description

Check every feature the vision lists against Blood 0.0.24's own guide and tests. Mark unconfirmed features in the vision.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

Delivered: vision section 3.1 now gives each feature its status and source. Confirmed from the README, the `blood guide` topics, and probes: ownership without lifetimes or a garbage collector, services with `needs`/`provide` and `caps`, compile-time `@derive`, incremental check and test, native and WebAssembly targets, `blood pkg` and `blood lsp`. Not confirmed: refinement types (Blood has `requires`/`ensures` contracts instead), algebraic effects, and multiple dispatch. Corrected: the claim that the ownership checker has known gaps is not in the repository, so the vision no longer states it. New facts recorded: checked arithmetic traps on overflow, conversions wrap, and the crypto packages are pre-alpha and unaudited.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).
