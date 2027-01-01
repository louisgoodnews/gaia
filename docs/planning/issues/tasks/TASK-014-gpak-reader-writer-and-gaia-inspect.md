---
id: TASK-014
type: task
title: "gpak reader, writer and gaia inspect"
status: done
resolution: completed
priority: medium
story: STORY-005
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0007-gpak-content-addressed-container.md, docs/engine/CONTRACT.md, docs/engine/gpak-v0.md]
commits: [6128751]
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-014: gpak reader, writer and gaia inspect

## Description

Implement the reader and writer, and the gaia inspect command that prints the index as text.

## Definition of done

- [x] Code implemented
- [x] Unit and integration tests added or updated
- [x] `scripts/check.sh` passes
- [x] Docs updated if behaviour changed

## Resolution

Completed. `gaia.atlas` reads and writes a gpak version-0 pack. `gaia inspect` prints the index as text or JSON. The full check passed on 6128751.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

TASK-012 and TASK-013 are done, so neither stays in `blocked_by`.

`gaia inspect` is a mode of `gaia.main`, not a protocol command. It calls `gaia.atlas.Pack.read`, `Pack.text`, and `Pack.json`. Those are type-associated calls, so the protocol parity check does not treat them as a new action. The protocol is unchanged. The app cap `.Fs` is for reading the pack. `.Env` is for `std.os.args`.
