---
id: GAP-034
type: gap
title: "Hosted full verification gate"
status: open
resolution: null
priority: critical
area: ci
epic: null
story: null
milestone: null
blocked_by: []
blocks: []
relates_to: [BUG-001]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/107, https://github.com/louisgoodnews/gaia/issues/13, docs/agents/MERGE.md, docs/rules/git.md, scripts/check.sh]
commits: []
pull_requests: []
labels: [verification, ci]
created: 2027-01-02
updated: 2027-01-02
---

# GAP-034: Hosted full verification gate

## Current state

The full local gate is mandatory, but the available cloud execution environment refuses AF_UNIX/SOCK_STREAM creation with EPERM. The unchanged missing-path transport test also fails on clean main. Existing local records cannot independently attest a remote PR. The owner approved GitHub Actions on 2027-01-02 in #107; the workflow is not yet installed.

## Desired state

Add a hosted verification path for the same gate, without making local checks optional or granting PR code write access. Bootstrap in a dedicated PR, not by pushing main.

## Acceptance criteria

- [ ] Pin the Blood 0.0.24 release/checksum and runner/toolchain; install Clang/LLD and lavapipe with validation layers; verify Unix sockets work.
- [ ] Run unmodified `scripts/check.sh` (debug/release, build and script checks) on the exact candidate SHA; record all stages and reject missing, stale, failed or cancelled runs.
- [ ] Keep workflow permissions read-only, credentials out of untrusted PR execution, and pin actions to immutable revisions.
- [ ] Update protected-path and merge rules together with owner approval; require trustworthy exact-head hosted results and up-to-date main, preserve PR-only protection and local verification, and test fail-closed cases.
- [ ] Demonstrate a passing real runner and use it to verify the outstanding review patches. No merge based on a draft or a partial check.

## Resolution

Open. Approval to bootstrap is not proof of a passing run.

## Candidate

Draft PR [#109](https://github.com/louisgoodnews/gaia/pull/109) publishes the workflow and proposes
the hosted verification/merge rules. Local YAML and shell syntax checks and the expanded merge
unit tests pass. No acceptance criterion is claimed delivered solely from those checks.
Keep this gap open until a successful exact-tip Actions run, strict app-bound branch protection
read-back, and verified merge procedure are demonstrated.
