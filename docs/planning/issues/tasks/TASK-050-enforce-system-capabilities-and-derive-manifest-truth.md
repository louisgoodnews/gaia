---
id: TASK-050
type: task
title: "Enforce system capabilities and derive manifest truth"
status: ready
resolution: null
priority: high
story: STORY-009
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-007, GAP-011, GAP-015, TASK-018, TASK-021, STORY-013, TASK-044]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/10, https://github.com/louisgoodnews/gaia/issues/10#issuecomment-8301419867, docs/engine/SYSTEM-MANIFEST.md]
commits: []
pull_requests: []
labels: [capabilities, manifest, store]
created: 2027-01-02
updated: 2027-01-02
---

# TASK-050: Enforce system capabilities and derive manifest truth

## Description

Implement the accepted restrictions in GAP-007/GAP-011 rather than reopening those decisions: typed multi-component grants, authority-controlled context construction, exclusively owned write phases and actual store routing. Keep M3 phase requirements in scope and preserve the EventCtx compile-fail checks already on main.

## Definition of done

- [ ] Ordinary systems cannot bypass declared reads/writes through public raw World/store paths; use appropriately scoped typed context grants and validate exclusivity.
- [ ] Discover systems from signatures and derive actual reachable reads/writes, not hand-authored observed sets; reject undeclared or unowned accesses and mismatched manifests.
- [ ] Add positive and negative compile probes and a fail-closed additive capability gate (owner approved). No existing gate step removed; exercise runtime store routing and freeze/write refusal in debug/release.
- [ ] Measure grant and store overhead, derive budgets from measurement per existing decisions, and preserve canonical hashes and per-system digests.
- [ ] Run the full gate and document any protected contract changes with required approval.

## Notes

The #10 candidate has selected native tests and a typed checker/negative probes, but not full routing/exclusivity/overhead evidence. Scope spans M2/M3 without imposing milestone order.

## Resolution

Open.
