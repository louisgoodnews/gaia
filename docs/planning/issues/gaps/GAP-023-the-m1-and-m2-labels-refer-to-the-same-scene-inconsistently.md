---
id: GAP-023
type: gap
title: "The M1 and M2 labels refer to the same scene inconsistently"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: null
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-021]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-023: The M1 and M2 labels refer to the same scene inconsistently

## Current state

The 4096-entity, 600-frame scene is called M1 in some notes and M2 in others (GAP-021 notes). The milestone named Replay is M2. Some files predate the renumbering and may still say M1.

## Desired state

One name for the scene in every file that refers to it, with the renumbering checked.

## Decision

Decided by an agent, on the project owner's standing acceptance of agent recommendations. This gap records the decision only; nothing is implemented here.

### The name is "the M2 scene"

The 4096-entity, 600-frame scripted scene of `crates/scene` (package `gaia.scene`) is the M2 scene everywhere it is the subject of the ledger, the fault tests and the frame-time measurements. "M1" names only the milestone MS-001 (Decide) and the TASK-017 baseline. The TASK-017 baseline is a different scene, and keeps the name "the M1 baseline" (TASK-026).

Reasons:
- The scene was built under M2 (TASK-027, MS-002 "M2: Replay"). `crates/scene/README.md`, `crates/scene/lib.blood`, `crates/ledger/volume_tests.blood`, `docs/engine/FRAME-LEDGER.md`, TASK-023 and TASK-029 all say M2. Vision 6.9 names the fault test "the M2 scene".
- "M1" already has a meaning here. The TASK-017 baseline (`crates/core/scene.blood` and `crates/core/scene_bench.blood`) is the M1 measurement: a fixed-point and raw `i64` step, with the same 4096 count and the same start pattern. It is about 7,700 ns a frame on that path. The ledger scene is a phoebe world loop, about 280 microseconds a frame. Calling the ledger scene "M1" conflates two scenes with different code and different costs.
- Only one current document calls the ledger scene "M1": `docs/engine/LEDGER-FAULT-LOCALISATION.md`. Its prototype-branch bench header repeats it.

### Files that need changing (not changed in this decision)

1. `docs/engine/LEDGER-FAULT-LOCALISATION.md`, line 6: "frame-time budget on the M1 scene" → "M2 scene".
2. `docs/engine/LEDGER-FAULT-LOCALISATION.md`, line 13: "injected 20 faults into the M1 scene" → "M2 scene".
3. `docs/engine/LEDGER-FAULT-LOCALISATION.md`, line 32: "The M1 scene records two system facts" → "The M2 scene records two system facts".

Files checked and not needing change:
- `crates/core/scene.blood`, `crates/core/scene_bench.blood`: the TASK-017 baseline, no M1 label in the code.
- `docs/planning/issues/tasks/TASK-026-*.md`: "M1 baseline" is correct, and refers to the other scene. Leave it.
- `crates/scene/*`, `crates/ledger/volume_tests.blood`, `docs/engine/FRAME-LEDGER.md`: already M2.
- `docs/planning/issues/gaps/GAP-021-*.md`, Notes: describes the mislabel. It is a decision record, so it is not edited here.
- The prototype branches `proto/task-028-*`: `crates/scene/ledger_bench.blood` on `proto/task-028-c-system-digest` says "Benchmarks of the M1 scene". Change only if the branch is revived.

### What remains unverified

- This decision is by search of the committed tree and the prototype branches. Files outside the repository, such as notes or chat logs, were not searched.
- The prototype branches were not re-checked for every "M1" string.

### Follow-up work

- Make the three edits above in `docs/engine/LEDGER-FAULT-LOCALISATION.md` as a follow-up change.
- Re-run `git grep -n "M1"` on the scene, ledger and engine docs after that change to confirm no "M1 scene" remains.
