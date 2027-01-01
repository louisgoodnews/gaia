---
id: BUG-006
type: bug
title: "Enforce World bounds on public component writes"
status: open
resolution: null
severity: major
priority: high
story: null
task: TASK-018
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-007, TASK-023]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/4, crates/phoebe/world.blood]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# BUG-006: Enforce World bounds on public component writes

## Observed behaviour

World.from_parts refuses out-of-range values; the public setters accepted them.

## Expected behaviour

Refuse values outside the inclusive bounds and invalid indices without mutating state.

## Steps to reproduce

Call set_position or set_velocity with a valid index and one raw unit beyond either limit.

## Environment

Blood 0.0.24; Linux x86-64. Both new boundary regressions failed on the original code.

## Root cause

The setters checked indices but not raw values.

## Resolution

Proposed: guard the public setters and preserve the original TASK-023 fault table through a narrow, explicitly authorised FaultInjection fixture seam. The seam permits only a positive position excess of at most one fixed-point unit, which is safe for subsequent arithmetic. It does not expose an unchecked arbitrary setter. The capability/store changes are tracked separately in GAP-007.

The v2 ledger landed concurrently on main at 6d26278. The refreshed patch preserves its write mixing for accepted writes,
including the synthetic fault, and a regression asserts refused writes do not affect its digest.
