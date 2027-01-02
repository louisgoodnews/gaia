---
id: STORY-005
type: story
title: "gpak format"
status: done
resolution: completed
priority: medium
epic: EPIC-005
milestone: MS-001
blocked_by: []
blocks: []
relates_to: [STORY-040]
duplicate_of: null
references: []
commits: [cc77765, 2b033ec, 019f10c]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-02
---
# STORY-005: gpak format

## Summary

Format spec, hash, reader and writer.

## Acceptance criteria

- [x] The epic's acceptance criteria for this part are met.

## Resolution

Completed. The version-0 pack is written, read, and inspected, and each chunk is BLAKE3-256 from `gaia.core`. There is no content-defined chunking in version 0. GAP-014 still tracks that size. MS-004's hot reload and two-machine hash are not this story.
