---
id: GAP-028
type: gap
title: "Which statements are stale after the ledger changes?"
status: accepted
resolution: accepted
priority: medium
area: engine
epic: EPIC-009
story: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [TASK-021, TASK-023, GAP-021]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md, docs/planning/issues/gaps/GAP-021-ledger-format-and-frame-budget-decision.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# GAP-028: Which statements are stale after the ledger changes?

## Current state

Three records are out of date: VISION section 3.1 says compile-time code generation is confirmed, but that covers only built-in derives; TASK-021 says no repository manifests exist to check, which is stale since the gate reads two; and TASK-023's unit-test box is open with no tests added.

## Desired state

Each stale statement corrected or its scope stated, and the TASK-023 box either ticked with its reason or a test added.

## Decision

1. **VISION 3.1, code generation.** Corrected to the scope the evidence supports. The gap said "built-in derives only", but the Blood README and `blood guide` also show package derives (`std.Json`, `sql.Row`, `http.Api`), so the line now names both kinds and says general user code generation is not confirmed. Reason: the README's "JSON, command-line and HTTP code" claim comes from these derives, and the guide shows them.
2. **TASK-021, manifests note.** Corrected. `scripts/ci/ci.py` step `manifests` runs `blood run tools/manifest`, which reads `crates/scene/motion.manifest` and `kick.manifest`. Run here: "manifest: 2 files, 0 violations". The note now says two, not none.
3. **TASK-023, unit-test box.** Ticked, with no new test. Reason: `crates/scene/fault_tests.blood` already asserts the score (`the per-system digest query names 20 of the 20 faults, with at most five query calls each`: total 20, correct 20, no misses). Run alone with a 400 s timeout it passes. Under the default 180 s it times out on this machine, which is noted in TASK-023.
