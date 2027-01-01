---
id: BUG-004
type: bug
title: "Return no records for empty or reversed ledger ranges"
status: fixed
resolution: fixed
severity: minor
priority: medium
story: null
task: null
milestone: MS-002
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/6, docs/engine/FRAME-LEDGER.md, crates/ledger/query.blood]
commits: []
pull_requests: [https://github.com/louisgoodnews/gaia/pull/14]
labels: []
created: 2027-01-01
updated: 2027-01-01
---

# BUG-004: Return no records for empty or reversed ledger ranges

## Observed behaviour

records_in_range(l, 25, 25) and some reversed intervals return a record.

## Expected behaviour

Empty or reversed half-open intervals overlap no record.

## Steps to reproduce

1. Build three records and call records_in_range(l, 25, 25) and records_in_range(l, 25, 20).

## Environment

- Reviewed commit: ff604c327f53a311056797a457536fc8c383d61b
- Toolchain: Blood 0.0.24 where applicable.

## Root cause

The query does not reject from >= to before finding a record.

## Resolution

Implemented in proposed PR #14: Return an empty vector before searching. Regression test in crates/ledger/query_tests.blood.
