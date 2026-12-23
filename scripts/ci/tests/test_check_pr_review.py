"""Pure policy tests for independent pull-request approval."""
from __future__ import annotations

import importlib.util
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


if __name__ == "__main__":
    unittest.main()
