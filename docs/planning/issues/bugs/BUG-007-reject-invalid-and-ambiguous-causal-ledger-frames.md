---
id: BUG-007
type: bug
title: "Reject invalid and ambiguous causal ledger frames"
status: open
resolution: null
severity: major
priority: high
story: STORY-032
task: TASK-045
milestone: MS-009
blocked_by: []
blocks: [STORY-038]
relates_to: [TASK-046, BUG-003]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/102, https://github.com/louisgoodnews/gaia/issues/102#issuecomment-8301980351, crates/ledger/causal_ledger.blood, crates/ledger/causal_verify.blood, crates/ledger/lineage.blood, docs/adr/0011-causal-event-streams.md]
commits: []
pull_requests: []
labels: [ledger, events, correctness]
created: 2027-01-02
updated: 2027-01-02
---

# BUG-007: Reject invalid and ambiguous causal ledger frames

## Observed behaviour

A caller can seal an invalid frame or reuse previously sealed spans; recomputing the hash lets structurally or semantically invalid histories pass verification. Duplicate fact IDs make first-match lineage ambiguous.

## Expected behaviour

Only one valid sequential open frame can be sealed. Exact non-overlapping spans, unique identity, frame membership and valid acyclic parent references are independently verified, with rejection before mutation.

## Steps to reproduce

1. Construct a causal fact whose frame differs from its owning frame, seal and recompute the chain.
2. Run `verify_causal_chain`; the baseline reports Intact.
3. Exercise repeated spans, duplicate IDs and cycles with validly recomputed hashes.

## Environment

Baseline 04aa4f9; Blood 0.0.24. Main 8044a1e changed only planning files since that baseline.

## Root cause

Sealing clamps supplied indexes and normalises open spans; verification bounds each span but does not check exact ownership or semantic invariants.

## Acceptance criteria

- [ ] Refuse invalid starts, nonsequential frames, wrong-frame facts, duplicate/zero identities, missing or cyclic parents and illegal summaries without mutation.
- [ ] Verify contiguous committed spans, no unsealed tail masquerading as valid history, final tip and deterministic canonical order independently.
- [ ] Keep valid-history encoding/hash compatibility, cover malformed recomputed chains, and profile the cost of any history scan.
- [ ] Run debug/release tests and the full gate; update the causal contract through the protected-path process.

## Resolution

Open. A scoped candidate passed 51/51 selected tests; full gate and integration are outstanding. Patch and evidence in #102.
