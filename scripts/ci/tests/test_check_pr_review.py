"""Pure policy tests for independent pull-request approval."""
from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "check_pr_review.py"
spec = importlib.util.spec_from_file_location("check_pr_review", MODULE_PATH)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PullRequestReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.event = {
            "pull_request": {
                "number": 12,
                "head": {"sha": "a" * 40},
                "base": {"ref": "main"},
                "user": {"login": "implementer"},
            }
        }
        self.manifest = {
            "candidate_sha": "b" * 40,
            "events": [{"stage": "06-audit", "reviewer_login": "independent-reviewer",
                         "candidate_sha": "b" * 40}],
        }
        self.reviews = [{
            "user": {"login": "independent-reviewer", "type": "User"},
            "state": "APPROVED",
            "commit_id": "a" * 40,
            "submitted_at": "2026-12-23T12:00:00Z",
        }]
        self.commits = [{
            "author": {"login": "implementer"},
            "committer": {"login": "implementer"},
        }]

    def evaluate(self, permission: str = "write") -> list[str]:
        return module.evaluate_review(
            event=self.event, manifest=self.manifest, reviews=self.reviews,
            commits=self.commits, permission=permission,
        )

    def test_approved_independent_reviewer_on_exact_head_passes(self) -> None:
        self.assertEqual(self.evaluate(), [])

    def test_self_approval_is_rejected(self) -> None:
        self.reviews[0]["user"]["login"] = "implementer"
        self.manifest["events"][-1]["reviewer_login"] = "implementer"
        self.assertTrue(any("no independent human approval" in error for error in self.evaluate()))

    def test_commit_contributor_cannot_be_independent_reviewer(self) -> None:
        self.commits.append({"author": {"login": "independent-reviewer"}, "committer": None})
        self.assertTrue(any("no independent human approval" in error for error in self.evaluate()))

    def test_stale_approval_is_rejected(self) -> None:
        self.reviews[0]["commit_id"] = "c" * 40
        self.assertTrue(any("exact current PR head" in error for error in self.evaluate()))

    def test_audit_reviewer_must_match_approver(self) -> None:
        self.manifest["events"][-1]["reviewer_login"] = "someone-else"
        self.assertTrue(any("Stage 06 auditor" in error for error in self.evaluate()))

    def test_unresolved_changes_requested_blocks_integration(self) -> None:
        self.reviews.append({
            "user": {"login": "second-reviewer", "type": "User"},
            "state": "CHANGES_REQUESTED", "commit_id": "a" * 40,
            "submitted_at": "2026-12-23T12:01:00Z",
        })
        self.assertTrue(any("CHANGES_REQUESTED" in error for error in self.evaluate()))

    def test_bot_review_is_not_human_approval(self) -> None:
        self.reviews[0]["user"]["type"] = "Bot"
        errors = self.evaluate()
        self.assertTrue(any("no independent human approval" in item for item in errors), errors)

    def test_reviewer_without_write_permission_is_rejected(self) -> None:
        self.assertTrue(any("write, maintain or admin" in error for error in self.evaluate("read")))

    def test_unresolved_commit_identity_fails_closed(self) -> None:
        self.commits[0]["author"] = None
        self.assertTrue(any("no resolvable GitHub author" in error for error in self.evaluate()))

    def test_latest_review_per_user_controls(self) -> None:
        self.reviews.append({
            "user": {"login": "independent-reviewer", "type": "User"},
            "state": "CHANGES_REQUESTED", "commit_id": "a" * 40,
            "submitted_at": "2026-12-23T12:01:00Z",
        })
        self.assertTrue(any("CHANGES_REQUESTED" in error for error in self.evaluate()))



class ImplementationCommitFilteringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "ICM Test")
        self.git("config", "user.email", "icm-test@example.invalid")
        (self.root / "README.md").write_text("# Fixture\n", encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", "initial")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=self.root, check=True, text=True, capture_output=True)
        return result.stdout.strip()

    def commit(self, message: str) -> str:
        self.git("add", "--all")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def test_evidence_commit_after_candidate_is_not_an_implementation_contributor(self) -> None:
        source = self.root / "src" / "implementation.py"
        source.parent.mkdir()
        source.write_text("VALUE = 1\n", encoding="utf-8")
        candidate = self.commit("implement feature")
        report = self.root / "workspaces/nullwarden-engineering/stages/06-audit/output/icm-review-01.md"
        report.parent.mkdir(parents=True)
        report.write_text("Run ID: icm-review\n", encoding="utf-8")
        (self.root / "workspaces/nullwarden-engineering/runs/icm-review").mkdir(parents=True)
        (self.root / "workspaces/nullwarden-engineering/runs/icm-review/run.json").write_text("{}\n", encoding="utf-8")
        evidence_commit = self.commit("record audit evidence")
        commits = [
            {"sha": candidate, "author": {"login": "implementer"}, "committer": {"login": "implementer"}},
            {"sha": evidence_commit, "author": {"login": "auditor"}, "committer": {"login": "auditor"}},
        ]
        manifest = {
            "run_id": "icm-review", "candidate_sha": candidate,
            "events": [{"stage": "05-implement", "candidate_sha": candidate, "actor_login": "implementer"}],
        }
        filtered = module.implementation_commits_only(commits, manifest, self.root)
        self.assertEqual([commit["sha"] for commit in filtered], [candidate])

    def test_candidate_actor_must_match_github_commit_identity(self) -> None:
        source = self.root / "src" / "implementation.py"
        source.parent.mkdir()
        source.write_text("VALUE = 1\n", encoding="utf-8")
        candidate = self.commit("implement feature")
        commits = [{"sha": candidate, "author": {"login": "someone-else"},
                    "committer": {"login": "someone-else"}}]
        manifest = {
            "run_id": "icm-review", "candidate_sha": candidate,
            "events": [{"stage": "05-implement", "candidate_sha": candidate, "actor_login": "implementer"}],
        }
        with self.assertRaisesRegex(RuntimeError, "does not match the GitHub identity"):
            module.implementation_commits_only(commits, manifest, self.root)


if __name__ == "__main__":
    unittest.main()
