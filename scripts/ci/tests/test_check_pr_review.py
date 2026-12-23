"""Pure policy tests for independent pull-request approval."""
from __future__ import annotations

import importlib.util
import json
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
                "base": {"ref": "main", "sha": "d" * 40},
                "user": {"login": "implementer"},
            }
        }
        self.manifest = {
            "base_sha": "d" * 40,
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

    def test_evidence_commits_before_candidate_are_not_implementation_contributors(self) -> None:
        manifest_path = self.root / "workspaces/nullwarden-engineering/runs/icm-review/run.json"
        manifest_path.parent.mkdir(parents=True)
        manifest_path.write_text("{}\n", encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", "initialize run manifest")
        genesis = self.git("rev-parse", "HEAD")

        report = self.root / "workspaces/nullwarden-engineering/stages/01-select/output/icm-review-01-select.md"
        report.parent.mkdir(parents=True)
        report.write_text("Run ID: icm-review\n", encoding="utf-8")
        self.git("add", "--all")
        subprocess.run(
            ["git", "-c", "user.name=Auditor", "-c", "user.email=auditor@example.invalid",
             "commit", "-qm", "record selection evidence"],
            cwd=self.root, check=True, capture_output=True, text=True,
        )
        evidence = self.git("rev-parse", "HEAD")

        source = self.root / "src" / "implementation.py"
        source.parent.mkdir()
        source.write_text("VALUE = 1\n", encoding="utf-8")
        candidate = self.commit("implement feature")
        commits = [
            {"sha": genesis, "author": {"login": "implementer"}, "committer": {"login": "implementer"}},
            {"sha": evidence, "author": {"login": "independent-reviewer"}, "committer": {"login": "independent-reviewer"}},
            {"sha": candidate, "author": {"login": "implementer"}, "committer": {"login": "implementer"}},
        ]
        manifest = {
            "run_id": "icm-review", "candidate_sha": candidate,
            "events": [{"stage": "05-implement", "candidate_sha": candidate, "actor_login": "implementer"}],
        }
        filtered = module.implementation_commits_only(commits, manifest, self.root)
        self.assertEqual([commit["sha"] for commit in filtered], [candidate])

    def test_git_attribution_does_not_authenticate_stage_executor(self) -> None:
        source = self.root / "src" / "implementation.py"
        source.parent.mkdir()
        source.write_text("VALUE = 1\n", encoding="utf-8")
        candidate = self.commit("implement feature")
        commits = [{"sha": candidate, "author": {"login": "someone-else"},
                    "committer": {"login": "someone-else"}}]
        manifest = {
            "run_id": "icm-review", "candidate_sha": candidate,
            "events": [{"stage": "05-implement", "candidate_sha": candidate,
                        "actor_login": "declared-executor"}],
        }
        filtered = module.implementation_commits_only(commits, manifest, self.root)
        self.assertEqual([item["sha"] for item in filtered], [candidate])



class StageActorCommitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Developer"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.email", "developer@example.invalid"], cwd=self.root, check=True)
        (self.root / "README.md").write_text("# Fixture\n", encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD")
        self.manifest_path = self.root / "workspaces/nullwarden-engineering/runs/icm-review/run.json"
        self.manifest_path.parent.mkdir(parents=True)
        self.manifest = {
            "schema_version": 1, "run_id": "icm-review", "repository": "jelome265/nullwarden",
            "base_ref": "main", "base_sha": self.base, "created_by": "developer-one",
            "security_relevant": True, "state": "in_progress", "current_stage": "01-select",
            "candidate_sha": None, "events": [],
        }
        self.manifest_path.write_text(json.dumps(self.manifest) + "\n", encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", "create manifest")
        self.genesis = self.git("rev-parse", "HEAD")
        self.manifest["events"] = [{"sequence": 1, "stage": "01-select", "actor_login": "reviewer-two"}]
        self.manifest["current_stage"] = "02-research"
        self.manifest_path.write_text(json.dumps(self.manifest) + "\n", encoding="utf-8")
        self.git("add", "--all")
        self.git("commit", "-qm", "complete Stage 01")
        self.transition = self.git("rev-parse", "HEAD")
        self.commits = [
            {"sha": self.genesis, "author": {"login": "developer-one"}, "committer": {"login": "developer-one"}},
            {"sha": self.transition, "author": {"login": "reviewer-two"}, "committer": {"login": "reviewer-two"}},
        ]

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=self.root, check=True, text=True, capture_output=True)
        return result.stdout.strip()

    def test_stage_actors_match_github_commit_identities(self) -> None:
        self.assertEqual(module.validate_stage_actor_commits(self.commits, self.manifest, self.root), [])

    def test_forged_stage_actor_is_rejected(self) -> None:
        self.commits[-1]["author"]["login"] = "unrelated-agent"
        self.commits[-1]["committer"]["login"] = "unrelated-agent"
        errors = module.validate_stage_actor_commits(self.commits, self.manifest, self.root)
        self.assertTrue(any("identity does not match its declared actor" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
