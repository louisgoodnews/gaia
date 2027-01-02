# Merging

The merge gate, [scripts/merge/merge_gate.py](../../scripts/merge/merge_gate.py), is the only way a
pull request reaches `main`. This file states the rules the script enforces. The script and this file
change together, in one pull request, and both are protected paths.

Agents still work autonomously within the scope of their deployment, with protected-path confirmation
for changes to verification or contracts. A PR may carry several commits. The rules apply to the
exact tip commit, not a previous passing commit.

The full check is `scripts/check.sh`, including both debug and release tests and the build. The local
pre-push hook still runs it, once enabled per clone with `git config core.hooksPath .githooks`.
The GitHub Actions workflow [full-gate.yml](../../.github/workflows/full-gate.yml) runs the same
unmodified gate on a read-only Ubuntu 24.04 runner. It checks the exact PR head and that the event's
base is an ancestor, verifies the pinned Blood archive, installs the native toolchain and lavapipe
with validation layers, checks Unix stream sockets, and fails if any stage fails.

In the normal local workflow an agent records the local checks as before. With the owner's hosted
verification decision ([#107](https://github.com/louisgoodnews/gaia/issues/107), GAP-034), an agent
without a suitable local host may explicitly use `merge --hosted` instead of a local record. **Both
paths require a real successful hosted check for the current PR head and strict server protection.**
No status is asserted by the PR, and no workflow merges a PR. Until the bootstrap is verified and
protection is installed, do not claim the hosted merge path is operational.

## Who may merge

- **An agent merges its own PR** for the item it was deployed to, once the rules below pass.
- **The owner** may merge any PR that passes the rules, including PRs that change protected paths.

## The rules

The script refuses a merge unless every rule holds for the pull request's head commit:

1. The PR is open, targets `main`, is not a draft, and GitHub reports its merge state as clean.
2. The current head contains current `main`. The latest run of the registered
   `.github/workflows/full-gate.yml` workflow for this same-repository PR and exact head must be a
   completed success from GitHub Actions. Its latest attempt must have the single full-gate job,
   including the complete mandatory step sequence, successfully completed. Absent, failed, skipped,
   cancelled, stale or unverifiable runs and missing steps are refused, not inferred from PR comments.
   The server must have strict required status check `Gaia full gate` restricted to the verified
   GitHub Actions app; PR-only protection, admin enforcement and the force-push/deletion prohibitions
   must remain active. The script rechecks the run and base before merging; GitHub also enforces
   the current base and required check at merge. Unless `--hosted` is chosen, a passing exact-head
   local record remains required (`record` runs the fast checks; `record --full` also counts).
3. For an agent: the PR names its planning item in a line such as `Item: TASK-004`.
4. For an agent, a PR that changes a protected path needs the orchestrator's confirmation first. Protected
   paths are listed in `PROTECTED_PREFIXES` in the script: all scripts, Git hooks, GitHub workflow
   and local action definitions, gate tools, the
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
- merges without a verified successful full hosted run on the head commit and strict branch protection;
- uses a local record to override failed or absent hosted verification;
- merges a PR for an item it was not deployed to;
- merges a protected-path change without the orchestrator's confirmation for that head commit;
- confirms its own change, or posts a `COORD` entry.

## Procedure

```sh
git status                                             # must print nothing
python3 scripts/merge/merge_gate.py record             # run the fast local checks on HEAD
python3 scripts/merge/merge_gate.py merge 42 --as agent --dry-run
python3 scripts/merge/merge_gate.py merge 42 --as agent

# Owner-authorised hosted-only path (no local record substituted or fabricated):
python3 scripts/merge/merge_gate.py merge 42 --as agent --hosted --dry-run
python3 scripts/merge/merge_gate.py merge 42 --as agent --hosted
```

Run the script from the checkout that holds the commit, because the record is kept in that checkout's
git directory. A refusal lists every rule that failed. The command needs `gh`, signed in to GitHub.
The owner runs the same commands with `--as owner`.

## Bootstrap and maintenance

- The owner approved branch-only workflow publication to obtain the initial hosted run (#107).
  The full successful run and exact-head owner review must precede any merge; the exception does not
  apply to direct pushes to main or failed checks.
- After the workflow has produced a real successful check, the repository administrator configures
  **Settings → Branches → main** to require pull requests and the check `Gaia full gate` from
  GitHub Actions, with branches required to be up to date, admin enforcement enabled, no force
  pushes/deletion and no bypass. Preserve all existing requirements.
- Read back the branch protection and verify the full-gate run (all stages) with the exact current
  head; only then use this gate. If GitHub cannot supply a required check or readable protection,
  hosted merges are refused. Do not disable existing restrictions to unblock a run.

## Limits

- Local records remain local. They do not independently attest a remote run. The hosted path
  verifies live Actions data and server protection, not an agent's locally fabricated record.
- GitHub Actions executes PR code; a PR that alters the workflow or verification scripts is still
  a protected-path change. A successful status is not a substitute for the owner's inspection of
  the exact protected changes. Do not add `pull_request_target` execution of untrusted PR code,
  secrets, write permissions or self-approval.
- The forum confirmation remains a local coordination record, not a cryptographic proof. The
  owner must retain discipline on protected changes.
- Ubuntu's image and distribution patch versions may change; the workflow pins the OS release,
  Clang/LLD major and Blood archive and records actual package versions. It does not claim
  bit-identical runner images or NVIDIA / two-machine determinism evidence.
