# DEC-015: M6 and M7 get epics for their exit lines

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-019` from AGT-017, 2027-01-01T21:15:05+01:00
- **Items affected:** GAP-019, EPIC-030, EPIC-031, STORY-034, STORY-035, EPIC-019, EPIC-020, STORY-019, STORY-020
- **ADR:** none

## Question

GAP-019 says M6, M7 and M8 have no epics, and that drafting them needs GAP-016 and GAP-018. What should be done with that gap now?

## Options

1. **Narrow the gap to M6 and M7 and add their exit-line epics.** M8 already has EPIC-022 through EPIC-026. M6 gets one epic and one story for its two exit lines. M7 gets one epic and one story for its one exit line. No explore approach is chosen. The post-milestone performance epics stay, and they block on these new epics so they are not read as the missing breakdown.
2. **Close GAP-019 as already done.** M8 is done. M6 and M7 still have no epic whose criteria are their exit lines.
3. **Leave GAP-019 worded as it is until epics exist for all three.** The file would still say M8 has no epics.

## Decision

Option 1.

## Rationale

MS-008 is done, and EPIC-022 through EPIC-026 with STORY-026 through STORY-030 are the breakdown of its exit lines. GAP-016 and GAP-018 are already accepted. GAP-016 chooses a dispatch table only if M7 later picks approach 6.5. It does not pick 6.5, 6.7 or 6.8. EPIC-018, EPIC-019 and EPIC-020 measure cost. They do not state the M6 or M7 exit lines. Closing the gap, or leaving the M8 sentence in place, both hide the remaining hole.

## Consequences

- EPIC-030 and STORY-034 carry the two MS-006 exit lines: rollback over the M2 scene, and desync detection through the Merkle roots. Matchmaking stays out of scope. GAP-012's chunked Merkle root is the mechanism for the second line, not a third exit.
- EPIC-031 and STORY-035 carry the MS-007 exit line: one approach is chosen from measured results and prototyped. The epic does not pick 6.5, 6.7 or 6.8. It is blocked by EPIC-030 because the milestone says the choice is based on M2 to M6.
- EPIC-019 and STORY-019 are blocked by EPIC-030. EPIC-020 and STORY-020 are blocked by EPIC-031.
- GAP-019 is accepted on that basis. M8 is left as it stands.
