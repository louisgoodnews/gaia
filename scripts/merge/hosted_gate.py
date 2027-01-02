"""Read-only, fail-closed verification of the full hosted Gaia gate.

Use GitHub's Actions API, not user-posted commit statuses or PR comments.
The caller still enforces the protected-path confirmation and pins the merge
to the PR head. Branch protection independently rejects a stale base.
"""

from urllib.parse import urlencode

WORKFLOW = ".github/workflows/full-gate.yml"
WORKFLOW_NAME = "Gaia full gate"
JOB = "Gaia full gate"
STEPS = (
    "Check out the exact candidate",
    "Verify the tested commit and base",
    "Install native build and software Vulkan dependencies",
    "Install verified Blood 0.0.24",
    "Check toolchain and Unix sockets",
    "Run every step of the mandatory verification gate",
)


def rows(api, endpoint, key, **params):
    """Read every page of an Actions list response; missing or huge results refuse."""
    result = []
    for page in range(1, 11):
        query = urlencode(dict(params, per_page=100, page=page))
        batch = api(f"{endpoint}?{query}")[key]
        if not isinstance(batch, list):
            raise ValueError(f"{key} is not a list")
        result.extend(batch)
        if len(batch) < 100:
            return result
    raise ValueError(f"too many {key}; cannot establish the latest result")


def passed(item):
    return item.get("status") == "completed" and item.get("conclusion") == "success"


def strict_protection(protection, app_id):
    """Require the named check from the verified Actions app and existing PR protection."""
    checks = protection.get("required_status_checks") or {}
    reviews = protection.get("required_pull_request_reviews")
    bypass = (reviews or {}).get("bypass_pull_request_allowances") or {}
    return (
        checks.get("strict") is True
        and any(c.get("context") == JOB and c.get("app_id") == app_id
                for c in checks.get("checks", []))
        and isinstance(reviews, dict)
        and not any(bypass.get(k) for k in ("users", "teams", "apps"))
        and (protection.get("enforce_admins") or {}).get("enabled") is True
        and (protection.get("allow_force_pushes") or {}).get("enabled") is False
        and (protection.get("allow_deletions") or {}).get("enabled") is False
    )


def validate_run(run, pr, workflow_id):
    """Require the latest run to correspond to this exact PR, workflow and commit."""
    return (
        run.get("event") == "pull_request"
        and run.get("path") == WORKFLOW
        and run.get("workflow_id") == workflow_id
        and run.get("name") == WORKFLOW_NAME
        and run.get("head_sha") == pr["head_sha"]
        and (run.get("head_repository") or {}).get("full_name") == pr["repository"]
        and any(p.get("number") == pr["number"]
                and (p.get("head") or {}).get("sha") == pr["head_sha"]
                and (p.get("base") or {}).get("ref") == "main"
                for p in run.get("pull_requests", []))
        and type(run.get("run_attempt")) is int and run["run_attempt"] > 0
        and passed(run)
    )


def validate_jobs(jobs, run, sha):
    """One full-gate job, every mandatory stage successful, on the latest attempt."""
    if len(jobs) != 1:
        return False
    job = jobs[0]
    if (job.get("name") != JOB or job.get("run_id") != run["id"]
            or job.get("run_attempt", run["run_attempt"]) != run["run_attempt"]
            or job.get("head_sha") != sha or not passed(job)):
        return False
    steps = job.get("steps") or []
    names = [s.get("name") for s in steps]
    return (len(names) == len(set(names))
            and all(name in names for name in STEPS)
            and [name for name in names if name in STEPS] == list(STEPS)
            and all(passed(step) for step in steps))


def verify(api, repo, pr):
    """Return refusal reasons, and the trusted run ID on success.

    Do not silently substitute an older successful run for a failed or pending
    newer one, or trust a run from a fork / push / alternate workflow.
    """
    prefix = f"repos/{repo}"
    try:
        if pr.get("head_repository") != repo or pr.get("base") != "main":
            return ["hosted verification requires a same-repository PR targeting main"], None
        sha = pr["head_sha"]
        if pr["repository"] != repo:
            return ["PR repository does not match origin"], None
        main = api(f"{prefix}/branches/main")["commit"]["sha"]
        if main != pr["base_sha"]:
            return ["main changed since the PR was read; refresh and verify again"], None
        comparison = api(f"{prefix}/compare/{main}...{sha}")
        if (comparison.get("behind_by") != 0
                or (comparison.get("merge_base_commit") or {}).get("sha") != main):
            return ["the PR head does not contain current main"], None

        workflow = api(f"{prefix}/actions/workflows/full-gate.yml")
        if (workflow.get("path") != WORKFLOW or workflow.get("name") != WORKFLOW_NAME
                or workflow.get("state") != "active"):
            return ["the trusted full-gate workflow is missing or inactive"], None
        workflow_id = workflow["id"]
        runs = rows(api, f"{prefix}/actions/workflows/{workflow_id}/runs",
                    "workflow_runs", event="pull_request", head_sha=sha)
        if not runs:
            return ["no hosted full-gate run for this exact PR head"], None
        # The API is filtered by workflow and head. Never skip a newer run to find a pass.
        newest = max(runs, key=lambda r: (r["run_number"], r["id"]))
        if not validate_run(newest, pr, workflow_id):
            return ["latest hosted full-gate run is not a successful exact-PR-head run"], None
        run_id = newest["id"]
        attempt = newest["run_attempt"]
        jobs = rows(api, f"{prefix}/actions/runs/{run_id}/attempts/{attempt}/jobs", "jobs")
        if not validate_jobs(jobs, newest, sha):
            return ["hosted full-gate job or a required stage did not pass on this attempt"], None
        suite = api(f"{prefix}/check-suites/{newest['check_suite_id']}")
        app = suite.get("app") or {}
        if app.get("slug") != "github-actions" or type(app.get("id")) is not int:
            return ["hosted result is not from the GitHub Actions app"], None
        # Read the actual server rule, not a local assertion that protection is configured.
        protection = api(f"{prefix}/branches/main/protection")
        if not strict_protection(protection, app["id"]):
            return ["main lacks strict app-pinned required check and existing PR protections"], None
        # A re-run/base advance during verification must be detected before merging.
        last_runs = rows(api, f"{prefix}/actions/workflows/{workflow_id}/runs",
                         "workflow_runs", event="pull_request", head_sha=sha)
        if not last_runs:
            return ["hosted run disappeared during verification; retry"], None
        last = max(last_runs, key=lambda r: (r["run_number"], r["id"]))
        if (last.get("id") != run_id or not validate_run(last, pr, workflow_id)
                or last.get("run_attempt") != attempt
                or api(f"{prefix}/branches/main")["commit"]["sha"] != main):
            return ["hosted run or main changed during verification; retry"], None
        return [], run_id
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        return [f"cannot verify hosted full gate: {exc}"], None
