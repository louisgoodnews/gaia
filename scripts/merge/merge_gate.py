#!/usr/bin/env python3
"""The merge gate: the only way a pull request reaches main.

`record` runs the fast local checks on HEAD and stores the result under .git, where this checkout can
read it. `record --full` runs every local check; the pre-push hook does that before a push. `merge` checks the rules in docs/agents/MERGE.md for the pull request's head commit, and only
when they all pass, squash-merges it, pinned to that commit. No approval is needed.

Usage:
    python3 scripts/merge/merge_gate.py record [--full]
    python3 scripts/merge/merge_gate.py status [SHA]
    python3 scripts/merge/merge_gate.py merge PR --as agent|owner [--hosted] [--dry-run]

`merge` needs `gh`, signed in to GitHub. Standard library only.
"""

from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "agents"))
import forum  # noqa: E402  (scripts/agents, for reading the forum)
import hosted_gate  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROTECTED_PREFIXES = (
    "scripts/", ".githooks/", ".github/workflows/", ".github/actions/", "tools/manifest/", "tools/vkgen/",
    "docs/rules/", "docs/agents/", "docs/engine/CONTRACT.md", "docs/adr/", "docs/decisions/",
    "WORKFLOW.md", "WELCOME.md", "CONTRIBUTING.md", "project.toml", "TEMPLATE_VERSION",
    "TEMPLATE_CHANGELOG.md", "workspace.blood",
)
ITEM = re.compile(r"(?m)^Item:\s*([A-Za-z]+-\d+)\s*$")
REMOTE = re.compile(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$")


def is_protected(path: str) -> bool:
    """True when a change to `path` is a gate, rule or contract change, which only the owner may merge."""
    return any(path == prefix or (prefix.endswith("/") and path.startswith(prefix))
               for prefix in PROTECTED_PREFIXES)


def changed_paths(files: list) -> list:
    """Return both current and previous paths, so renames cannot evade protection."""
    paths = []
    for item in files:
        paths.append(item["filename"])
        if item.get("previous_filename"):
            paths.append(item["previous_filename"])
    return paths


def item_of(body: str) -> str | None:
    """The planning item the PR names, from an `Item: TASK-004` line in its body."""
    match = ITEM.search(body or "")
    return match.group(1) if match else None


def is_confirmed(forum_text: str, pr_number: int, sha: str) -> bool:
    """True when the coordinator's DECISION in the forum confirms this PR at this head commit."""
    wanted = f"Confirm: PR {pr_number} at {sha}"
    return any(header and header.group(2) == forum.COORDINATOR and header.group(4) == "DECISION"
               and wanted in (line.strip() for line in body)
               for header, body in forum.entries(forum_text))


def decide(pr: dict, files: list, record: dict | None, role: str, confirmed: bool,
           use_hosted: bool = False, hosted_reasons: list | None = None) -> list:
    """Why the merge is refused. An empty list means the rules in MERGE.md allow it."""
    reasons = []
    if pr["state"] != "open":
        reasons.append("the PR is not open")
    if pr["base"] != "main":
        reasons.append(f"the PR targets {pr['base']!r}, not 'main'")
    if pr["draft"]:
        reasons.append("the PR is a draft; mark it ready for review first")
    if pr["mergeable_state"] != "clean":
        reasons.append(f"GitHub reports the merge state as {pr['mergeable_state']!r}")
    if hosted_reasons is None:
        reasons.append("no verified hosted full-gate result")
    else:
        reasons.extend(hosted_reasons)
    if not use_hosted:
        if record is None or record.get("sha") != pr["head_sha"]:
            reasons.append("no local gate record for the head commit; run `record` on it or use `--hosted`")
        elif record.get("status") != "pass":
            reasons.append("the local gate failed on the head commit")

    protected = sorted({f for f in files if is_protected(f)})
    if role == "agent":
        if protected and not confirmed:
            reasons.append(
                f"changes protected paths ({', '.join(protected)}); the orchestrator must confirm first: "
                f"post a COORD DECISION in the forum with the line 'Confirm: PR {pr['number']} at {pr['head_sha']}'")
        if item_of(pr.get("body", "")) is None:
            reasons.append("an agent may merge only a PR that names its item, as `Item: TASK-004`")
    elif role != "owner":
        reasons.append(f"unknown role {role!r}; use agent or owner")
    return reasons


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True,
                          text=True).stdout.strip()


def record_path(sha: str) -> pathlib.Path:
    """Records live in the git directory: never committed, and each checkout keeps its own."""
    return ROOT / git("rev-parse", "--git-path", f"merge-gate/{sha}.json")


def read_record(sha: str) -> dict | None:
    path = record_path(sha)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def cmd_record(full: bool = False) -> int:
    if git("status", "--porcelain"):
        print("error: the working tree has changes; commit them before recording", file=sys.stderr)
        return 2
    sha = git("rev-parse", "HEAD")
    profile = "full" if full else "fast"
    command = [sys.executable, "scripts/ci/ci.py"] + ([] if full else ["--fast"])
    run = subprocess.run(command, cwd=ROOT)
    status = "pass" if run.returncode == 0 else "fail"
    path = record_path(sha)
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    path.write_text(json.dumps({"sha": sha, "status": status, "profile": profile, "recorded_at": stamp},
                               indent=2) + "\n", encoding="utf-8")
    print(f"Recorded {status} ({profile} checks) for {sha}.")
    return 0 if status == "pass" else 1


def cmd_status(sha: str) -> int:
    record = read_record(sha)
    print(json.dumps(record, indent=2) if record else f"no record for {sha}")
    return 0 if record and record["status"] == "pass" else 1


def gh_api(path: str, *fields: str, method: str = "GET"):
    """One `gh api` call, returning the parsed JSON. Raises SystemExit with GitHub's message on failure."""
    result = subprocess.run(["gh", "api", "-X", method, path, *[x for f in fields for x in ("-f", f)]],
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise SystemExit(f"error: gh api {path}: {result.stderr.strip() or result.stdout.strip()}")
    return json.loads(result.stdout) if result.stdout.strip() else None


def gh_paged(path: str) -> list:
    """Every item of a list endpoint. Reads page by page, because --paginate can stop early."""
    items, page = [], 1
    while True:
        batch = gh_api(f"{path}?per_page=100&page={page}")
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1


def owner_and_repo() -> tuple:
    match = REMOTE.search(git("remote", "get-url", "origin"))
    if not match:
        raise SystemExit("error: origin is not a github.com remote")
    return match.group(1), match.group(2)


def cmd_merge(argv: list) -> int:
    parser = argparse.ArgumentParser(prog="merge_gate.py merge")
    parser.add_argument("pr", type=int)
    parser.add_argument("--as", dest="role", required=True, choices=["agent", "owner"])
    parser.add_argument("--hosted", action="store_true",
                        help="use the verified hosted full gate instead of a local record")
    parser.add_argument("--dry-run", action="store_true", help="print the decision, merge nothing")
    args = parser.parse_args(argv)

    owner, repo = owner_and_repo()
    base = f"repos/{owner}/{repo}/pulls/{args.pr}"
    data = gh_api(base)
    pr = {
        "number": args.pr, "state": data["state"], "draft": data["draft"], "mergeable_state": data["mergeable_state"],
        "head_sha": data["head"]["sha"], "author": data["user"]["login"], "base": data["base"]["ref"],
        "body": data.get("body") or "", "title": data["title"],
        "base_sha": data["base"]["sha"], "repository": data["base"]["repo"]["full_name"],
        "head_repository": (data["head"].get("repo") or {}).get("full_name"),
    }
    files = changed_paths(gh_paged(f"{base}/files"))
    confirmed = is_confirmed(forum.read_forum(forum.repo_root()), args.pr, pr["head_sha"])
    hosted_reasons, run_id = hosted_gate.verify(gh_api, f"{owner}/{repo}", pr)
    record = None if args.hosted else read_record(pr["head_sha"])
    reasons = decide(pr, files, record, args.role, confirmed, args.hosted, hosted_reasons)
    if reasons:
        print(f"Merge refused for PR {args.pr} at {pr['head_sha'][:10]}:")
        for reason in reasons:
            print(f"  - {reason}")
        return 1
    print(f"Verified full hosted gate: run {run_id} at {pr['head_sha']}.")
    if args.dry_run:
        print(f"Merge allowed for PR {args.pr} at {pr['head_sha'][:10]} (dry run, nothing merged).")
        return 0
    gh_api(f"{base}/merge", "merge_method=squash", f"sha={pr['head_sha']}",
           f"commit_title={pr['title']} (#{args.pr})", method="PUT")
    print(f"Merged PR {args.pr} at {pr['head_sha']}.")
    return 0


def main(argv: list) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "record":
        return cmd_record(full="--full" in argv[2:])
    if command == "status":
        return cmd_status(argv[2] if len(argv) > 2 else git("rev-parse", "HEAD"))
    if command == "merge":
        return cmd_merge(argv[2:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
