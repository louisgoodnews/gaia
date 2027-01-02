---
id: BUG-006
type: bug
title: "Enforce World bounds on public component writes"
status: fixed
resolution: fixed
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
commits: [3d057a392011c746e9e0c628cb5d1e52e2d6be47]
pull_requests: [https://github.com/louisgoodnews/gaia/pull/19]
labels: []
created: 2027-01-01
updated: 2027-01-02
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

Delivered in pull request 19, squash 3d057a392011c746e9e0c628cb5d1e52e2d6be47. `World.set_position` and `World.set_velocity` return false without mutation for an invalid index or a raw value outside the inclusive bounds. A rejected write does not change the per-system digest. The synthetic fault stays behind `FaultInjection` and accepts only a positive position excess of at most one fixed-point unit. It is not a general unchecked setter.
