import os
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

import worktrees

TEMPLATE = "# Agent forum\n\n<!-- Entries start below this line. -->\n"
DEPLOY = ("## 2026-12-02T14:00:00+01:00 | COORD | main | DEPLOY TASK-001\n\n"
          "agent: AGT-001\nworktree: task-001-x\nbranch: task/task-001-x\n")
DONE = "## 2026-12-02T15:00:00+01:00 | AGT-001 | task-001-x | DONE TASK-001\n\nPR: 1\n"


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        cwd=cwd, check=True, capture_output=True, text=True, env=worktrees.git_environment(),
    )


def commit_file(cwd: pathlib.Path, name: str) -> None:
    (cwd / name).write_text(name + "\n", encoding="utf-8")
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", f"Add {name}")


class RemoveMergedTests(unittest.TestCase):
    def setUp(self):
        # Git exports repository-local variables to pre-push hooks. Never let a temporary
        # fixture inherit those variables or it can initialise or commit in the real checkout.
        environment = mock.patch.dict(os.environ, worktrees.git_environment(), clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        commit_file(self.root, "README.md")
        (self.root / "docs" / "agents").mkdir(parents=True)
        (self.root / "docs" / "agents" / "FORUM.template.md").write_text(TEMPLATE, encoding="utf-8")
        (self.root / "docs" / "agents" / "FORUM.md").write_text(TEMPLATE + "\n" + DEPLOY + "\n" + DONE,
                                                                encoding="utf-8")
        (self.root / "worktrees").mkdir()
        git(self.root, "worktree", "add", "-q", "worktrees/task-001-x",
            "-b", "task/task-001-x", "main")
        self.worktree = self.root / "worktrees" / "task-001-x"

    def tearDown(self):
        self._tmp.cleanup()

    def merge_worktree_work(self):
        commit_file(self.worktree, "feature.txt")
        git(self.root, "merge", "-q", "--ff-only", "task/task-001-x")

    def test_merged_worktree_is_removed_and_recorded(self):
        self.merge_worktree_work()
        self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=False), 1)
        self.assertFalse(self.worktree.exists())
        branch = subprocess.run(["git", "branch", "--list", "task/task-001-x"],
                                cwd=self.root, capture_output=True, text=True).stdout
        self.assertEqual(branch.strip(), "")
        forum_text = (self.root / "docs" / "agents" / "FORUM.md").read_text(encoding="utf-8")
        self.assertIn("| task-001-x | REMOVED", forum_text)

    def test_dirty_worktree_is_kept(self):
        self.merge_worktree_work()
        (self.worktree / "scratch.txt").write_text("unsaved\n", encoding="utf-8")
        self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=False), 0)
        self.assertTrue(self.worktree.exists())

    def test_unmerged_branch_is_kept(self):
        commit_file(self.worktree, "feature.txt")
        self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=False), 0)
        self.assertTrue(self.worktree.exists())

    def test_branch_with_no_commits_and_no_done_entry_is_kept(self):
        # A freshly deployed worktree has no commits, so its branch is an ancestor of main.
        # Without a DONE entry the agent has not finished, and the worktree must stay.
        forum_path = self.root / "docs" / "agents" / "FORUM.md"
        forum_path.write_text(TEMPLATE + "\n" + DEPLOY, encoding="utf-8")
        self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=False), 0)
        self.assertTrue(self.worktree.exists())

    def merged_pr(self, **changes):
        def sha(path):
            return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()
        pr = {"headRefName": "task/task-001-x", "baseRefName": "main",
              "headRefOid": sha(self.worktree), "mergeCommit": {"oid": sha(self.root)},
              "isCrossRepository": False}
        pr.update(changes)
        return pr

    def pr_is_merged(self, pr, base="main"):
        with mock.patch.object(worktrees, "merged_prs", return_value=[pr]):
            return worktrees.merged_by_pull_request(self.root, "task/task-001-x", base)

    def test_merged_pr_must_match_exact_tip_base_and_repository(self):
        commit_file(self.worktree, "feature.txt")
        self.assertTrue(self.pr_is_merged(self.merged_pr()))
        self.assertFalse(self.pr_is_merged(self.merged_pr(baseRefName="dev")))
        self.assertFalse(self.pr_is_merged(self.merged_pr(isCrossRepository=True)))
        self.assertFalse(self.pr_is_merged(self.merged_pr(mergeCommit=None)))
        self.assertFalse(self.pr_is_merged(self.merged_pr(mergeCommit={"oid": "a" * 40})))

    def test_a_merged_pr_for_an_old_tip_does_not_authorise_deletion(self):
        commit_file(self.worktree, "feature.txt")
        old_pr = self.merged_pr()
        commit_file(self.worktree, "later.txt")
        self.assertFalse(self.pr_is_merged(old_pr))
        with mock.patch.object(worktrees, "merged_prs", return_value=[old_pr]):
            self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=False), 0)
        self.assertTrue(self.worktree.exists())
        self.assertTrue((self.worktree / "later.txt").exists())

    def test_exact_squash_pr_head_can_be_removed(self):
        commit_file(self.worktree, "feature.txt")
        # A distinct commit on main represents the squash result.
        commit_file(self.root, "squashed.txt")
        pr = self.merged_pr()
        with mock.patch.object(worktrees, "merged_prs", return_value=[pr]):
            self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=False), 1)
        self.assertFalse(self.worktree.exists())

    def test_git_environment_does_not_redirect_worktree_operations(self):
        # A Git hook can supply GIT_DIR and GIT_WORK_TREE for the root checkout, even
        # though the operation explicitly targets another worktree by cwd.
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.root / ".git"),
                                         "GIT_WORK_TREE": str(self.root)}):
            self.assertEqual(worktrees.branch_of(self.worktree), "task/task-001-x")
            self.assertNotIn("GIT_DIR", worktrees.git_environment())
            self.assertNotIn("GIT_WORK_TREE", worktrees.git_environment())
        self.assertEqual(worktrees.branch_of(self.root), "main")

    def test_dry_run_removes_nothing(self):
        self.merge_worktree_work()
        self.assertEqual(worktrees.remove_merged(self.root, "main", dry_run=True), 1)
        self.assertTrue(self.worktree.exists())


if __name__ == "__main__":
    unittest.main()
