#!/usr/bin/env python3
"""List worktrees under worktrees/, and remove the ones whose work is merged.

Usage:
    worktrees.py list
    worktrees.py remove-merged [--base main] [--dry-run]

A worktree is removed only when all of these hold:
  - its checkout has no uncommitted or untracked changes,
  - its branch is merged into the base branch: by ancestry, and the forum has a DONE entry for the
    worktree, or by a same-repository merged pull request found with `gh` whose head equals the local
    branch tip and whose merge commit is in the selected base. Squash merges leave no ancestry, so
    ancestry alone is not enough. A branch with no commits is an ancestor of the base too, but it
    has no DONE entry, so it is kept: its agent has not finished.

After removal the branch is deleted, and a REMOVED entry is posted to the forum under the agent
that DEPLOY recorded for the worktree. Rules: docs/agents/CONTRACT.md, section 5.

Standard library only. Needs git; gh is optional.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
from functools import lru_cache

import forum

WORKTREES_DIR = "worktrees"


@lru_cache(maxsize=1)
def git_local_environment_names() -> tuple[str, ...]:
    """Git's own list of repository-specific variables, including those exported by hooks."""
    result = subprocess.run(["git", "rev-parse", "--local-env-vars"], check=True,
                            capture_output=True, text=True)
    return tuple(result.stdout.splitlines())


def git_environment() -> dict[str, str]:
    """Select the repository by cwd, not by an inherited hook's Git directory or index."""
    local = set(git_local_environment_names())
    return {name: value for name, value in os.environ.items() if name not in local}


def git(cwd: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          env=git_environment())


def worktree_dirs(root: pathlib.Path) -> list:
    base = root / WORKTREES_DIR
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir())


def branch_of(path: pathlib.Path):
    result = git(path, "rev-parse", "--abbrev-ref", "HEAD")
    return result.stdout.strip() if result.returncode == 0 else None


def is_clean(path: pathlib.Path) -> bool:
    result = git(path, "status", "--porcelain")
    return result.returncode == 0 and result.stdout.strip() == ""


def merged_by_ancestry(root: pathlib.Path, branch: str, base: str) -> bool:
    return git(root, "merge-base", "--is-ancestor", branch, base).returncode == 0


def has_done_entry(root: pathlib.Path, name: str) -> bool:
    """True when the forum has a DONE entry for the worktree, the agent's sign that its work is delivered."""
    text = forum.read_forum(root)
    return any(header.group(3) == name and header.group(4) == "DONE"
               for header, _ in forum.entries(text) if header)


def branch_tip(root: pathlib.Path, branch: str) -> str | None:
    result = git(root, "rev-parse", "--verify", f"refs/heads/{branch}")
    return result.stdout.strip() if result.returncode == 0 else None


def merged_prs(root: pathlib.Path, branch: str, base: str) -> list:
    if shutil.which("gh") is None:
        return []
    result = subprocess.run(
        ["gh", "pr", "list", "--head", branch, "--base", base, "--state", "merged",
         "--json", "headRefName,headRefOid,baseRefName,mergeCommit,isCrossRepository"],
        cwd=root, capture_output=True, text=True, env=git_environment(),
    )
    if result.returncode != 0:
        return []
    try:
        data = json.loads(result.stdout)
    except ValueError:
        return []
    return data if isinstance(data, list) else []


def merged_pr_matches(pr: dict, branch: str, base: str, tip: str) -> bool:
    return (pr.get("headRefName") == branch and pr.get("baseRefName") == base
            and pr.get("headRefOid") == tip and pr.get("isCrossRepository") is False)


def merged_by_pull_request(root: pathlib.Path, branch: str, base: str) -> bool:
    tip = branch_tip(root, branch)
    if tip is None:
        return False
    for pr in merged_prs(root, branch, base):
        if not isinstance(pr, dict) or not merged_pr_matches(pr, branch, base, tip):
            continue
        merge = pr.get("mergeCommit")
        if not isinstance(merge, dict):
            continue
        oid = merge.get("oid")
        if isinstance(oid, str) and len(oid) == 40 and merged_by_ancestry(root, oid, base):
            return True
    return False


def merge_reason(root: pathlib.Path, name: str, branch: str, base: str):
    """Return 'ancestry', 'pull request', or None when the work is not merged and delivered."""
    if merged_by_ancestry(root, branch, base) and has_done_entry(root, name):
        return "ancestry"
    if merged_by_pull_request(root, branch, base):
        return "pull request"
    return None


def post_removed(root: pathlib.Path, name: str, branch: str, reason: str) -> None:
    agent = forum.find_deploy_agent(root, name)
    if agent is None:
        print(f"warning {name}: no DEPLOY entry in the forum, REMOVED not posted")
        return
    body = f"Removed worktree and deleted branch {branch}; merged by {reason}."
    try:
        forum.post(root, agent, name, "REMOVED", None, body)
    except forum.ForumError as exc:
        print(f"warning {name}: could not post REMOVED: {exc}")


def remove_one(root: pathlib.Path, path: pathlib.Path, base: str, dry_run: bool) -> bool:
    name = path.name
    branch = branch_of(path)
    if branch is None:
        print(f"skip {name}: not a git checkout")
        return False
    if not is_clean(path):
        print(f"skip {name}: uncommitted or untracked changes")
        return False
    tip = branch_tip(root, branch)
    if tip is None:
        print(f"skip {name}: no local branch tip")
        return False
    reason = merge_reason(root, name, branch, base)
    if reason is None:
        print(f"keep {name}: branch {branch} is not merged into {base}, or the forum has no DONE entry for it")
        return False
    if dry_run:
        print(f"would remove {name} ({branch}, merged by {reason})")
        return True
    if branch_tip(root, branch) != tip:
        print(f"keep {name}: branch tip changed during merge verification")
        return False
    if git(root, "worktree", "remove", str(path)).returncode != 0:
        print(f"error {name}: git refused to remove the worktree")
        return False
    # Squash-merged branches fail `-d` even though the work is in main, so use `-D`
    # only when the pull request shows the merge.
    delete_flag = "-d" if reason == "ancestry" else "-D"
    if branch_tip(root, branch) != tip:
        print(f"warning {name}: removed the worktree but kept branch {branch} because its tip changed")
        return True
    if git(root, "branch", delete_flag, branch).returncode != 0:
        print(f"warning {name}: removed the worktree but could not delete branch {branch}")
        return True
    print(f"removed {name} ({branch}, merged by {reason})")
    post_removed(root, name, branch, reason)
    return True


def remove_merged(root: pathlib.Path, base: str, dry_run: bool) -> int:
    count = sum(remove_one(root, path, base, dry_run) for path in worktree_dirs(root))
    return count


def list_worktrees(root: pathlib.Path, base: str) -> None:
    for path in worktree_dirs(root):
        branch = branch_of(path)
        clean = branch is not None and is_clean(path)
        reason = merge_reason(root, path.name, branch, base) if branch else None
        print(f"{path.name}\t{branch}\tclean={clean}\tmerged={reason or 'no'}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="List and remove merged worktrees.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="show each worktree's branch, state and merge status")
    remove = commands.add_parser("remove-merged", help="remove worktrees whose work is merged")
    remove.add_argument("--base", default="main", help="branch the work must be merged into")
    remove.add_argument("--dry-run", action="store_true", help="report without removing")
    return parser


def main(argv: list | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = forum.repo_root()
    if args.command == "list":
        list_worktrees(root, "main")
        return 0
    count = remove_merged(root, args.base, args.dry_run)
    verb = "would be removed" if args.dry_run else "removed"
    print(f"{count} worktree(s) {verb}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
