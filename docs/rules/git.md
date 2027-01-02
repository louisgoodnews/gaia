# Git rules

## Branches

- `main` is protected. Changes MUST arrive through a pull request. *(review)*
- Branch names SHOULD be `<type>/<short-description>`, for example `feat/milestone-templates`, `fix/parser-crash`. *(review)*
- Branches SHOULD name the item they deliver, for example `task/TASK-004-parse-links`. *(review)*
- Force-pushing to `main` MUST NOT happen. *(review)*

## Commits

- In the local workflow, commits MUST pass the full workspace check, `scripts/check.sh`, before publication; keep the local pre-push hook. The owner-approved hosted verification alternative (#107,
  GAP-034) permits creating and publishing an unverified candidate only on a separate PR branch to
  trigger the hosted gate. Never publish directly to main or merge that candidate until the exact
  tip has passed every check. This does not disable or remove the local hook. *(review)*
- Subject lines MUST be imperative, 72 characters or fewer, and say what changed: `Add resolution field to issue templates`. *(review)*
- Bodies SHOULD say why the change was made when the reason is not obvious from the diff. *(review)*
- Generated planning views MUST be committed with the item change that caused them. *(script)*
- A commit that closes an item SHOULD reference it, for example `Closes BUG-003`. *(review)*

## Pull requests

- A PR MUST pass the unchanged full gate, `scripts/check.sh`, on its exact tip before it is
  merged. The local workflow continues; the hosted full gate is mandatory for merges and may
  substitute for the local record via `merge_gate.py merge --hosted`. Require the actual successful
  GitHub Actions check and strict up-to-date main, and preserve protected-path review and branch
  protection. See [MERGE.md](../agents/MERGE.md). *(script)*
- A PR SHOULD be small enough to review in one sitting. Split large work into several PRs, one per task or subtask.
- A PR that delivers a planning item MUST update that item's `status`, `resolution`, `commits` and `pull_requests`. *(review)*
- PRs are merged with squash merge, so the PR title becomes the commit on `main`. *(review)*
- Pull requests MUST NOT be opened unless asked for. A deployment under [CONTRACT.md](../agents/CONTRACT.md) counts as asking for the item's PR. *(review)*
