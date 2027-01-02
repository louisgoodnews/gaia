---
id: BUG-008
type: bug
title: "Complete descriptor-bearing Unix stream writes"
status: open
resolution: null
severity: major
priority: high
story: STORY-003
task: null
milestone: MS-005
blocked_by: []
blocks: []
relates_to: [GAP-033, GAP-034]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/103, https://github.com/louisgoodnews/gaia/issues/103#issuecomment-8301980639, crates/transport/send_rights.blood, crates/transport/raw.blood, docs/adr/0012-wayland-host-transport.md]
commits: []
pull_requests: []
labels: [transport, wayland]
created: 2027-01-02
updated: 2027-01-02
---

# BUG-008: Complete descriptor-bearing Unix stream writes

## Observed behaviour

`send_bytes_with_descriptor` ignores the positive byte count returned by `send_retry`. A successful short stream send can transfer SCM_RIGHTS with only a prefix and silently truncate the message.

## Expected behaviour

Transfer ancillary rights exactly once, then send all remaining bytes without rights; zero progress, interruption, peer failure and partial publication have explicit behavior.

## Steps to reproduce

1. Inject a positive short first send with a descriptor, followed by another partial write.
2. Verify that the unsent suffix is passed without ancillary rights; the current code returns after the first call.
3. On a permitted host, receive the entire payload and exactly one usable descriptor under constrained writes.

## Environment

Baseline 04aa4f9; Blood 0.0.24; real Unix sockets are unavailable in the review container (EPERM).

## Root cause

The descriptor send discards the returned byte count. Retrying the whole message with ancillary rights would risk a second descriptor transfer.

## Acceptance criteria

- [ ] Continue after short positive sends; handle EINTR, zero progress, impossible counts, peer closure and partial failure. Document when the connection must be abandoned.
- [ ] Keep caller descriptor ownership, empty-payload refusal, MSG_NOSIGNAL and existing FFI limits.
- [ ] Test injected progress/error paths and a real receiver (all bytes, one usable descriptor, no leak/duplicate); run the full gate on a permitted host.

## Resolution

Open. The #103 candidate passed five selected native tests; real receiver and full-gate evidence remain outstanding.
