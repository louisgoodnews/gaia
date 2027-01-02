---
id: STORY-029
type: story
title: "CLI parity with the protocol"
status: done
resolution: completed
priority: medium
epic: EPIC-025
milestone: MS-008
blocked_by: [EPIC-022]
blocks: []
relates_to: [EPIC-025, BUG-010, STORY-039]
duplicate_of: null
references: [docs/vision/VISION.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# STORY-029: CLI parity with the protocol

## Summary

Protocol commands for each gaia CLI action, and the parity test.

## Acceptance criteria

- [x] Every gaia command action has a protocol command with the same effect.
- [x] A test fails when a CLI action has no protocol counterpart.
- [x] The banner action has a protocol command that returns the same text.

## Notes

- The banner command already existed as protocol command `banner`, version 1, from STORY-026, and its response is
  `gaia.core.banner()`, the text `app/main.blood` writes. Its schema and lock entry are unchanged, so the version stays 1: a bump
  with no schema change would break every client that speaks version 1.
- The CLI's actions are the qualified engine calls in `app/*.blood` (test files excluded), such as `gaia.core.banner(`. The gate
  derives them from the source, so a new call is seen without anyone listing it. Each must be declared in `app/cli_actions.toml`
  with the protocol command that has the same effect. The table is declared, not only derived, because the protocol command is a
  judgement the source cannot show. The check is `scripts/protocol/check_parity.py`, run by the gate's `protocol` step, with unit
  tests in `scripts/protocol/test_check_parity.py`. It fails on an undeclared call, a stale entry, a declared command with no schema,
  and a command the dispatcher does not route.
- The CLI action list is `gaia.core.banner -> banner`, one action.
- Evidence: in a throwaway copy, adding `gaia.core.version()` to `app/main.blood` made `check_parity.py` fail with
  `gaia.core.version (in main.blood) is a CLI action with no entry in cli_actions.toml: no protocol counterpart` (exit 1), and the
  protocol unit test `test_the_repository_passes` failed. The real tree passes (exit 0).
- `crates/protocol/banner_tests.blood` checks that the banner command's text equals `gaia.core.banner()`, the text the command writes.
  The test does not read the built binary's stdout; the CLI writes that value unchanged.
- Not done here, by design: the rights model (STORY-028) and any change to the CLI's output. The CLI's `main` is unchanged.
- Gate: `BLOOD_NO_VERDICT_CACHE=1 scripts/check.sh --fast` passes (355 Blood tests run uncached, lint clean, protocol gate passes).
