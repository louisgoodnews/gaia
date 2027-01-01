---
id: TASK-014
type: task
title: "gpak reader, writer and gaia inspect"
status: in-progress
resolution: null
priority: medium
story: STORY-005
milestone: MS-001
blocked_by: []
blocks: []
relates_to: []
duplicate_of: null
references: [docs/adr/0007-gpak-content-addressed-container.md, docs/engine/CONTRACT.md]
commits: []
pull_requests: []
labels: []
created: 2027-01-01
updated: 2027-01-01
---
# TASK-014: gpak reader, writer and gaia inspect

## Description

Implement the reader and writer, and the gaia inspect command that prints the index as text.

## Definition of done

- [ ] Code implemented
- [ ] Unit and integration tests added or updated
- [ ] `scripts/check.sh` passes
- [ ] Docs updated if behaviour changed

## Resolution

In progress. The reader, writer, and `gaia inspect` are written and uncommitted. The definition of done stays open until a later wave runs the gate.

## Notes

Follows from the approved recommendations in the engine contract ([docs/engine/CONTRACT.md](../../engine/CONTRACT.md)).

TASK-012 and TASK-013 are done, so neither stays in `blocked_by`.

`gaia inspect` is a mode of `gaia.main`, not a protocol command. It calls `gaia.atlas.Pack.read`, `Pack.text`, and `Pack.json`. Those are type-associated calls, so the protocol parity check does not treat them as a new action. The protocol is unchanged. The app cap `.Fs` is for reading the pack. `.Env` is for `std.os.args`.
