---
id: STORY-026
type: story
title: "Control protocol and versioning"
status: done
resolution: completed
priority: medium
epic: EPIC-022
milestone: MS-008
blocked_by: []
blocks: []
relates_to: [EPIC-022]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# STORY-026: Control protocol and versioning

## Summary

Versioned protocol schemas and the gate check.

## Acceptance criteria

- [x] Every protocol command has a version and a request and response schema.
- [x] The gate checks every schema, and fails when a command changes without a version bump.
- [x] A request with an unknown version is refused with an error, and the refusal is tested.

## Notes

- Package: `crates/protocol` (`gaia.protocol`), with one command, `banner`. Its envelope is `Envelope { version, request }`.
  The request and response are typed enums, one variant per command. The served version of each command is its
  `pub const <COMMAND>_VERSION` in `crates/protocol/banner.blood`. The wire encoding is not part of this story.
- Schema format: one TOML file per command in `crates/protocol/schema/`, for example `banner.toml`. It holds the command
  name, its version, and the typed fields of its request and response. TOML was chosen because the gate is Python
  with the standard library only, which reads TOML with `tomllib` (as `scripts/project` already does), and it can
  carry comments. A Blood constant would need the gate to parse Blood source.
- Gate check: `scripts/protocol/check_schema.py`, a step named `protocol` in `scripts/ci/ci.py`. It compares each schema
  with `crates/protocol/schema/lock.toml`, which records each command's version and a SHA-256 digest of its schema. A
  changed digest at the same version fails with "schema changed without a version bump". A version that differs from the
  lock, or a Blood constant that differs from the schema, also fails. `check_schema.py lock` records a reviewed change.
  Its unit tests are in `scripts/protocol/test_check_schema.py`.
- Evidence that the check fails on a change: in a throwaway copy, adding a response field without a bump failed with
  "banner: schema changed without a version bump (still version 1)"; a bump without recording it failed; and a bump
  recorded in the lock while the Blood constant stayed at 1 failed. The committed state passes.
- Refusal test: `crates/protocol/dispatch_tests.blood`. A banner request with version 2, and one with version 0, are
  refused with `Refusal.UnknownVersion`, which names the asked and served versions. Changing the test's expected
  value made it fail, so the refusal is really checked.
