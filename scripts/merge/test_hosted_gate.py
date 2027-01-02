"""Simulated API responses for strict hosted verification; no network access."""
import copy
import unittest

import hosted_gate as hg

REPO = "owner/gaia"
PREFIX = f"repos/{REPO}"
HEAD = "a" * 40
BASE = "b" * 40
PR = dict(number=42, base="main", base_sha=BASE, head_sha=HEAD,
          repository=REPO, head_repository=REPO)
PASS = dict(status="completed", conclusion="success")


class HostedTests(unittest.TestCase):
    def setUp(self):
        self.run = dict(PASS, id=1, run_number=7, run_attempt=2, event="pull_request",
                        workflow_id=99, path=hg.WORKFLOW, name=hg.WORKFLOW_NAME,
                        head_sha=HEAD, head_repository={"full_name": REPO},
                        pull_requests=[{"number": 42, "head": {"sha": HEAD},
                                        "base": {"ref": "main"}}], check_suite_id=33)
        self.job = dict(PASS, name=hg.JOB, run_id=1, run_attempt=2, head_sha=HEAD,
                        steps=[dict(PASS, name=name) for name in hg.STEPS])
        self.protection = dict(
            required_status_checks=dict(strict=True, checks=[dict(context=hg.JOB, app_id=123)]),
            required_pull_request_reviews={}, enforce_admins={"enabled": True},
            allow_force_pushes={"enabled": False}, allow_deletions={"enabled": False})
        self.main = {"commit": {"sha": BASE}}
        self.compare = {"behind_by": 0, "merge_base_commit": {"sha": BASE}}
        self.workflow = dict(path=hg.WORKFLOW, name=hg.WORKFLOW_NAME, id=99, state="active")
        self.suite = {"app": {"slug": "github-actions", "id": 123}}
        self.runs = [self.run]
        self.jobs = [self.job]
        self.followup_runs = None
        self.calls = 0

    def api(self, path):
        endpoint = path.split("?")[0]
        if endpoint == f"{PREFIX}/branches/main":
            return copy.deepcopy(self.main)
        if endpoint == f"{PREFIX}/compare/{BASE}...{HEAD}":
            return self.compare
        if endpoint == f"{PREFIX}/actions/workflows/full-gate.yml":
            return self.workflow
        if endpoint == f"{PREFIX}/actions/workflows/99/runs":
            self.calls += 1
            self.assertIn(f"head_sha={HEAD}", path)
            self.assertIn("event=pull_request", path)
            return {"workflow_runs": self.followup_runs if self.calls > 1
                    and self.followup_runs is not None else self.runs}
        if endpoint == f"{PREFIX}/actions/runs/1/attempts/2/jobs":
            return {"jobs": self.jobs}
        if endpoint == f"{PREFIX}/check-suites/33":
            return self.suite
        if endpoint == f"{PREFIX}/branches/main/protection":
            return self.protection
        raise AssertionError(f"unexpected endpoint {path}")

    def check(self, **changes):
        return hg.verify(self.api, REPO, dict(PR, **changes))

    def refuse(self, **changes):
        self.assertTrue(self.check(**changes)[0])

    def test_successful_exact_head(self):
        self.assertEqual(self.check(), ([], 1))

    def test_fork_refused(self):
        self.refuse(head_repository="fork/gaia")

    def test_stale_base_refused(self):
        self.main["commit"]["sha"] = "c" * 40
        self.refuse()

    def test_head_behind_main_refused(self):
        self.compare["behind_by"] = 1
        self.refuse()

    def test_absent_run_refused(self):
        self.runs = []
        self.refuse()

    def test_latest_pending_or_failed_run_refused(self):
        for conclusion in (None, "failure", "cancelled", "skipped", "neutral", "stale"):
            with self.subTest(conclusion=conclusion):
                self.runs = [self.run, dict(self.run, id=2, run_number=8,
                                           status="queued" if conclusion is None else "completed",
                                           conclusion=conclusion)]
                self.refuse()

    def test_wrong_head_refused(self):
        self.run["head_sha"] = "c" * 40
        self.refuse()

    def test_wrong_event_refused(self):
        self.run["event"] = "push"
        self.refuse()

    def test_wrong_workflow_refused(self):
        self.run["path"] = ".github/workflows/other.yml"
        self.refuse()

    def test_unrelated_pr_refused(self):
        self.run["pull_requests"][0]["number"] = 99
        self.refuse()

    def test_missing_pr_association_refused(self):
        self.run["pull_requests"] = []
        self.refuse()

    def test_wrong_job_attempt_refused(self):
        self.job["run_attempt"] = 1
        self.refuse()

    def test_missing_stage_refused(self):
        self.job["steps"].pop()
        self.refuse()

    def test_skipped_stage_refused(self):
        self.job["steps"][-1]["conclusion"] = "skipped"
        self.refuse()

    def test_failed_stage_refused(self):
        self.job["steps"][-1]["conclusion"] = "failure"
        self.refuse()

    def test_extra_job_refused(self):
        self.jobs.append(dict(self.job))
        self.refuse()

    def test_wrong_app_refused(self):
        self.suite["app"]["slug"] = "other"
        self.refuse()

    def test_wrong_app_in_required_check_refused(self):
        self.protection["required_status_checks"]["checks"][0]["app_id"] = -1
        self.refuse()

    def test_non_strict_protection_refused(self):
        self.protection["required_status_checks"]["strict"] = False
        self.refuse()

    def test_missing_pr_protection_refused(self):
        self.protection["required_pull_request_reviews"] = None
        self.refuse()

    def test_review_bypass_actor_refused(self):
        self.protection["required_pull_request_reviews"]["bypass_pull_request_allowances"] = {
            "users": [{"login": "bot"}], "teams": [], "apps": []}
        self.refuse()

    def test_force_push_allowed_refused(self):
        self.protection["allow_force_pushes"]["enabled"] = True
        self.refuse()

    def test_main_deletion_allowed_refused(self):
        self.protection["allow_deletions"]["enabled"] = True
        self.refuse()

    def test_admin_bypass_refused(self):
        self.protection["enforce_admins"]["enabled"] = False
        self.refuse()

    def test_new_attempt_during_verification_refused(self):
        self.followup_runs = [dict(self.run, run_attempt=3, status="in_progress", conclusion=None)]
        self.refuse()

    def test_new_run_during_verification_refused(self):
        self.followup_runs = [self.run, dict(self.run, id=2, run_number=8,
                                            status="queued", conclusion=None)]
        self.refuse()

    def test_malformed_response_refused(self):
        self.run.pop("run_number")
        self.refuse()


if __name__ == "__main__":
    unittest.main()
