# Merging

The merge gate, [scripts/merge/merge_gate.py](../../scripts/merge/merge_gate.py), is the only way a
pull request reaches `main`. This file states the rules the script enforces. The script and this file
change together, in one pull request, and both are protected paths.

No approval is needed to merge. The gate checks the local fast checks and the change's scope, and
agents work autonomously within those checks: commit with the fast checks passing, open a PR, and merge
when the gate passes. A PR may carry several commits. The rules apply to its tip, which the fast
checks cover for every commit under it. A reviewer may still comment, but the gate does not wait for one.

The full check, `scripts/check.sh`, runs when a branch is pushed. The pre-push hook runs it, once enabled
per clone with `git config core.hooksPath .githooks`. The gate does not run it at merge.

## Who may merge

- **An agent merges its own PR** for the item it was deployed to, once the rules below pass.
- **The owner** may merge any PR that passes the rules, including PRs that change protected paths.

## The rules

The script refuses a merge unless every rule holds for the pull request's head commit:

1. The PR is open, targets `main`, is not a draft, and GitHub reports its merge state as clean.
2. The fast local checks passed on the head commit. `merge_gate.py record` runs `scripts/ci/ci.py --fast`
   on the checked-out commit and stores the result under `.git`. A merge is pinned to the head commit, so
   a new push needs a new record. A record from `record --full`, which the pre-push hook writes, also counts.
3. For an agent: the PR names its planning item in a line such as `Item: TASK-004`.
4. For an agent, a PR that changes a protected path needs the orchestrator's confirmation first. Protected
   paths are listed in `PROTECTED_PREFIXES` in the script: all scripts, Git hooks, gate tools, the
   engine and agent contracts, ADRs, decision records, rules, workflow, workspace and project/template files.
   Both old and new names of renamed files are checked. The
   orchestrator confirms by posting a `COORD` `DECISION` entry in the forum, with a line that names the
   PR and the head commit:

   ```
   Confirm: PR 42 at <full head sha>
   ```

   The confirmation covers that commit only. A new push needs a new confirmation. The orchestrator is
   the coordinator (`COORD`), so an agent cannot confirm its own change.

An agent never:

- pushes to `main`, force-pushes, or rewrites history on a shared branch;
- merges without a passing record for the head commit;
- merges a PR for an item it was not deployed to;
- merges a protected-path change without the orchestrator's confirmation for that head commit;
- confirms its own change, or posts a `COORD` entry.

## Procedure

```sh
git status                                             # must print nothing
python3 scripts/merge/merge_gate.py record             # run the fast local checks on HEAD
python3 scripts/merge/merge_gate.py merge 42 --as agent --dry-run
python3 scripts/merge/merge_gate.py merge 42 --as agent
```

Run the script from the checkout that holds the commit, because the record is kept in that checkout's
git directory. A refusal lists every rule that failed. The command needs `gh`, signed in to GitHub.
The owner runs the same commands with `--as owner`.

## Limits

- The record is local. It shows that the fast checks passed on this checkout. It does not show that
  anyone else ran them, or that the full check ran. That is consistent with the single-machine topology in
  [CONTRACT.md](CONTRACT.md).
- The confirmation is a local forum entry. Like the record, it shows what was done on this checkout,
  not what GitHub enforces. An agent could in principle write the forum, so the protection is the
  coordinator's discipline, not a cryptographic check.
- The script does not read branch protection on `main`. Turn it on where the plan allows, so that
  GitHub enforces its own rules as well.
