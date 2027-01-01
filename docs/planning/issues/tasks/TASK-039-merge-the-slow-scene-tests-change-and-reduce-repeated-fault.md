---
id: TASK-039
type: task
title: "Merge the slow-scene-tests change and reduce repeated fault runs"
status: done
resolution: completed
priority: medium
story: STORY-025
milestone: MS-002
blocked_by: []
blocks: []
relates_to: [GAP-029]
duplicate_of: null
references: [docs/engine/LEDGER-FAULT-LOCALISATION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-039: Merge the slow-scene-tests change and reduce repeated fault runs

## Description

Branch task/slow-scene-tests (d7dd781) reuses one hash buffer in run_with_ledger and has not been merged. The three fault tests each repeat 21 full 600-frame ledger runs, about 55 seconds each, and the full scene suite takes about 3 minutes 20 seconds.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Acceptance criteria

- [x] The d7dd781 change is merged, with the gate passing.
- [x] The three fault tests share one run, or the repetition is measured and kept, with every assertion preserved.
- [x] The full scene suite time is recorded before and after.

## Resolution

Completed by keeping the repetition, not by sharing the runs. Blood 0.0.24 has no process-wide state: `static` is rejected (a top-level value must be `const`), and std has no once-cell. A run computed in one test cannot be read by another, and a disk cache would have the tests read stored ledgers instead of running the faults. Each fault test keeps its own 21 runs. No test, assertion, timeout or expected value changed.

d7dd781: cherry-picked onto this branch. Its one conflict was with the loop that main already has (`step_into` with one reused buffer), and keeping that side leaves no diff, so the change is recorded by an empty commit.

Full scene suite, `blood test crates/scene` (debug, 33 tests, verdict cache bypassed):

- Before: 219 s wall. The three fault tests: per-system digest 65.4 s, TASK-023 state-only 51.7 s, first change 50.7 s.
- After, same code: 215 s wall with `BLOOD_TEST_COHORT=0` (sequential). The three fault tests: 54.5 s, 53.4 s, 50.8 s.
- The default runner overlapped the tests on one run and took 57 s wall. That is not comparable with the sequential figures.
- The machine was shared with another worktree's `blood test` at one point, so the before figure may include contention.

Checks: `blood lint` 0 findings; `blood test crates/ledger` 13 of 13 passed; `scripts/check.sh --fast` passed (313 workspace tests, 45 from the verdict cache).
