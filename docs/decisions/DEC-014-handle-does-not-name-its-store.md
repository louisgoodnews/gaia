# DEC-014: A handle does not name its store

- **Status:** accepted
- **Date:** 2027-01-01
- **Decided by:** COORD
- **Research:** [FORUM.md](../agents/FORUM.md) entry `RESEARCH GAP-031` from AGT-016, 2027-01-01T20:59:31+01:00
- **Items affected:** GAP-031, EPIC-012, STORY-012
- **ADR:** none

## Question

Must a handle name the store it came from, so a handle from one store cannot resolve in another?

## Options

1. **Put a store identity in each handle.** `Store.create` stamps it, and `resolve` compares it. This closes the hole at run time. No other package uses `Handle`. The lookup bench would have to be measured again.
2. **Make the handle a store-scoped type.** `Handle<S>` fails to type-check against a different parameter. Blood has no lifetime syntax, so two `Store.new` results are the same `S`. An in-range handle from the other store still resolves.
3. **Accept the risk for M3.** A handle stays an index and a generation. The stale check does not cover a handle used in the wrong store. M3 did not require it to.

## Decision

Option 3.

## Rationale

M3 defines a handle as an index plus a generation, checked at run time. No test locks a third field, and no package outside `gaia.store` holds a `Handle`. Option 2 does not close the hole. The only stated need for a store identity is counterfactual forking, which is not an M3 exit. A later milestone that has two stores and must refuse a cross-store handle takes option 1, not option 2.

## Consequences

- `Handle` stays `index` and `generation`. No code change in this decision.
- GAP-031 is accepted on that basis.
- A milestone that runs two stores and must reject a foreign handle adds a store identity and measures the lookup path again.
