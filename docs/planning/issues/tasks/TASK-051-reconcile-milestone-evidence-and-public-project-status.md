---
id: TASK-051
type: task
title: "Reconcile milestone evidence and public project status"
status: ready
resolution: null
priority: high
story: null
milestone: null
blocked_by: []
blocks: []
relates_to: [GAP-019, GAP-028, MS-001, MS-002, MS-003, MS-004, MS-005, MS-006, MS-007, MS-008, MS-009, MS-010, STORY-038, STORY-039, GAP-034]
duplicate_of: null
references: [https://github.com/louisgoodnews/gaia/issues/13, https://github.com/louisgoodnews/gaia/pull/106, README.md, docs/audit/project.md, docs/planning/ROADMAP.md]
commits: []
pull_requests: []
labels: [docs, planning]
created: 2027-01-02
updated: 2027-01-02
---

# TASK-051: Reconcile milestone evidence and public project status

## Description

The latest project review on 8044a1e found that the README still names M2 as next, although the generated roadmap marks M1/M2/M3/M6/M8/M9 done. PR #106 closed M9 at the planning level while real causal Session integration and integrity/overflow gaps remain. M1 has unchecked exits, M4 has delivered foundations but pending exits, and M5/M10 need product-surface proof. Maintain the historical evidence; do not treat a closed item or a green name-only test as independent proof.

## Definition of done

- [ ] Audit every milestone exit against the current source, exact-SHA checks and external evidence; distinguish implemented primitives, integrated functionality, decisions and pending verification.
- [ ] Update README, relevant milestone and tracked audit records, checklist/ADR references and roadmap with the accurate state; keep historical closed tickets and link follow-ups rather than deleting them.
- [ ] Reconcile M8/M9 completion with BUG-007/009/010 and STORY-038/039; bring decisions about reopening/qualifying milestone status to the owner rather than unilaterally marking completed functionality.
- [ ] Preserve non-sequential milestone execution; retain external blockers GAP-004/005; link the GitHub remediation tracker #13 to canonical Markdown issues, avoiding duplicate work.
- [ ] Regenerate planning views and validate, then run the repository gate per the approved workflow.

## Resolution

Open; documentation only, distinct from implementing the technical fixes.
