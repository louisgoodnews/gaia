"""Unit tests for merge_gate.py: the rules in MERGE.md, checked without calling GitHub."""

import unittest

import merge_gate as mg

HEAD = "a" * 40
BODY = "Summary.\n\nItem: TASK-004\n"
PR = {"number": 42, "state": "open", "base": "main", "draft": False, "mergeable_state": "clean", "head_sha": HEAD,
      "author": "writer", "body": BODY, "title": "Add x"}
PASS = {"sha": HEAD, "status": "pass"}


def refusals(role="agent", files=("app/x.blood",), record=PASS, confirmed=False,
             use_hosted=False, hosted_reasons=(), **pr_changes):
    return mg.decide(dict(PR, **pr_changes), list(files), record, role, confirmed,
                     use_hosted, hosted_reasons)


CONFIRM = f"## 2026-12-25T10:00:00+00:00 | COORD | main | DECISION\n\nConfirm: PR 42 at {HEAD}\n"


class ProtectedPathTests(unittest.TestCase):
    def test_gate_contract_and_rules_are_protected(self):
        for path in ("scripts/ci/ci.py", "scripts/merge/merge_gate.py", "docs/rules/git.md",
                     "docs/agents/CONTRACT.md", "WORKFLOW.md", "project.toml",
                     "docs/engine/CONTRACT.md", "docs/adr/0002-dependency-sovereignty.md",
                     "docs/decisions/DEC-001.md", "scripts/deps/check_deps.py",
                     "scripts/source/check_source.py", ".githooks/pre-push",
                     "tools/manifest/check.blood", "tools/vkgen/main.blood",
                     ".github/workflows/full-gate.yml", ".github/actions/new/action.yml"):
            self.assertTrue(mg.is_protected(path), path)

    def test_ordinary_code_is_not_protected(self):
        self.assertFalse(mg.is_protected("crates/core/lib.blood"))
        self.assertFalse(mg.is_protected("docs/engine/CONTRACT.md.notes"))
        self.assertFalse(mg.is_protected("scripts-extra/check.py"))

    def test_renamed_protected_source_is_checked(self):
        files = mg.changed_paths([
            {"filename": "docs/archive/contract.md", "previous_filename": "docs/engine/CONTRACT.md"},
            {"filename": "crates/core/lib.blood"},
        ])
        self.assertIn("docs/engine/CONTRACT.md", files)
        self.assertTrue(any("protected paths" in r for r in refusals(files=files)))

    def test_renamed_protected_destination_is_checked(self):
        files = mg.changed_paths([
            {"filename": "scripts/check_new.py", "previous_filename": "archive/check.py"},
        ])
        self.assertTrue(any("protected paths" in r for r in refusals(files=files)))


class ItemTests(unittest.TestCase):
    def test_item_line_is_found(self):
        self.assertEqual(mg.item_of("text\nItem: TASK-004\n"), "TASK-004")

    def test_missing_item_is_none(self):
        self.assertIsNone(mg.item_of("no item here"))


class DecideTests(unittest.TestCase):
    def test_agent_merges_its_item_when_the_local_gate_passes(self):
        self.assertEqual(refusals(), [])

    def test_owner_merges_when_the_local_gate_passes(self):
        self.assertEqual(refusals(role="owner"), [])

    def test_no_approval_is_needed(self):
        # The rules do not look at reviews at all, so a PR with none still merges.
        self.assertEqual(refusals(role="agent"), [])

    def test_draft_is_refused(self):
        self.assertTrue(any("draft" in r for r in refusals(draft=True)))

    def test_pr_into_another_branch_is_refused(self):
        self.assertTrue(any("not 'main'" in r for r in refusals(base="dev")))

    def test_unclean_merge_state_is_refused(self):
        self.assertTrue(any("merge state" in r for r in refusals(mergeable_state="dirty")))

    def test_missing_record_is_refused(self):
        self.assertTrue(any("no local gate record" in r for r in refusals(record=None)))

    def test_record_for_another_commit_is_refused(self):
        self.assertTrue(any("no local gate record" in r
                            for r in refusals(record={"sha": "b" * 40, "status": "pass"})))

    def test_failed_gate_is_refused(self):
        self.assertTrue(any("failed" in r for r in refusals(record={"sha": HEAD, "status": "fail"})))

    def test_agent_needs_orchestrator_confirmation_for_protected_paths(self):
        reasons = refusals(role="agent", files=["scripts/ci/ci.py"])
        self.assertTrue(any("orchestrator must confirm first" in r for r in reasons))

    def test_agent_merges_protected_paths_once_confirmed(self):
        self.assertEqual(refusals(role="agent", files=["scripts/ci/ci.py"], confirmed=True), [])

    def test_confirmation_line_names_the_pr_and_head(self):
        self.assertTrue(mg.is_confirmed(CONFIRM, 42, HEAD))

    def test_confirmation_for_another_commit_does_not_count(self):
        self.assertFalse(mg.is_confirmed(CONFIRM.replace(HEAD, "b" * 40), 42, HEAD))

    def test_confirmation_for_another_pr_does_not_count(self):
        self.assertFalse(mg.is_confirmed(CONFIRM, 43, HEAD))

    def test_confirmation_by_an_agent_does_not_count(self):
        self.assertFalse(mg.is_confirmed(CONFIRM.replace("| COORD |", "| AGT-007 |"), 42, HEAD))

    def test_confirmation_that_is_not_a_decision_does_not_count(self):
        self.assertFalse(mg.is_confirmed(CONFIRM.replace("DECISION", "STATUS"), 42, HEAD))

    def test_owner_may_merge_protected_paths(self):
        self.assertEqual(refusals(role="owner", files=["docs/rules/git.md"]), [])

    def test_agent_needs_an_item(self):
        self.assertTrue(any("names its item" in r for r in refusals(body="no item")))

    def test_owner_does_not_need_an_item(self):
        self.assertEqual(refusals(role="owner", body="no item"), [])

    def test_hosted_success_replaces_local_record(self):
        self.assertEqual(refusals(record=None, use_hosted=True), [])

    def test_hosted_result_is_required_even_with_local_pass(self):
        self.assertTrue(any("no verified hosted" in r
                            for r in refusals(hosted_reasons=None)))

    def test_failed_hosted_result_is_not_overridden_by_local_pass(self):
        self.assertEqual(refusals(hosted_reasons=["hosted failed"]), ["hosted failed"])

    def test_hosted_does_not_override_protected_path_confirmation(self):
        self.assertTrue(any("orchestrator must confirm" in r for r in refusals(
            record=None, use_hosted=True, files=[".github/workflows/full-gate.yml"])))

    def test_renamed_workflow_remains_protected(self):
        files = mg.changed_paths([{"filename": "archive/gate.yml",
                                   "previous_filename": ".github/workflows/full-gate.yml"}])
        self.assertTrue(any("orchestrator must confirm" in r for r in refusals(
            record=None, use_hosted=True, files=files)))

    def test_unknown_role_is_refused(self):
        self.assertTrue(any("unknown role" in r for r in refusals(role="robot")))


if __name__ == "__main__":
    unittest.main()
