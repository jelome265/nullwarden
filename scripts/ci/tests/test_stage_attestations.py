"""Tests for authenticated stage provenance validation."""
from __future__ import annotations

import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "check_stage_attestations.py"
spec = importlib.util.spec_from_file_location("check_stage_attestations", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class StageAttestationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.root / "README.md").write_text("test\n", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "-qm", "base")
        self.head = self.git("rev-parse", "HEAD")
        self.manifest = {"run_id": "test-run", "base_sha": self.head, "events": []}
        self.pr_author_id = 456
        self.event = {
            "sequence": 1, "stage": "01-select", "artifact": "report.md",
            "artifact_sha256": "b" * 64, "candidate_sha": None,
        }
        self.workflow_run = {
            "event": "workflow_dispatch", "head_branch": "main",
            "path": ".github/workflows/icm-stage-attestation.yml@refs/heads/main",
            "status": "completed", "conclusion": "success", "run_attempt": 1,
            "actor": {"login": "reviewer", "id": 123},
        }
        self.attestation = {
            "schema_version": 1, "repository": "owner/repo", "pull_request_number": 7,
            "pull_request_author_account_id": self.pr_author_id,
            "run_id": "test-run", "sequence": 1, "stage": "01-select",
            "artifact": "report.md", "artifact_sha256": "b" * 64,
            "candidate_sha": None, "base_sha": self.head, "pr_head_sha": self.head,
            "authenticated_actor": {
                "provider": "github", "account_id": 123, "login": "reviewer",
                "type": "User", "permission": "write",
            },
            "event": {
                "type": "workflow_dispatch", "workflow_run_id": 555,
                "workflow_run_attempt": 1,
                "workflow_ref": "owner/repo/.github/workflows/icm-stage-attestation.yml@refs/heads/main",
            },
        }

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True,
        )
        return result.stdout.strip()

    def evaluate(self):
        return module.validate_attestation_payload(
            self.attestation, self.workflow_run, repository="owner/repo",
            pr_number=7, manifest=self.manifest, event=self.event,
            workflow_run_id=555, current_head=self.head,
            pr_author_id=self.pr_author_id, implementation_actor_ids=set(), root=self.root,
        )

    def test_matching_authenticated_transition_passes(self) -> None:
        self.assertEqual(self.evaluate(), [])

    def test_forged_login_is_rejected(self) -> None:
        self.attestation["authenticated_actor"]["login"] = "forged"
        self.assertTrue(any("authenticated workflow-run actor" in item for item in self.evaluate()))

    def test_account_id_mismatch_is_rejected(self) -> None:
        self.attestation["authenticated_actor"]["account_id"] = 999
        self.assertTrue(any("account ID" in item for item in self.evaluate()))

    def test_wrong_pr_number_is_rejected(self) -> None:
        self.attestation["pull_request_number"] = 99
        self.assertTrue(any("pull_request_number" in item for item in self.evaluate()))

    def test_report_digest_mismatch_is_rejected(self) -> None:
        self.attestation["artifact_sha256"] = "c" * 64
        self.assertTrue(any("artifact_sha256" in item for item in self.evaluate()))

    def test_untrusted_workflow_path_is_rejected(self) -> None:
        self.workflow_run["path"] = ".github/workflows/untrusted.yml@refs/heads/main"
        self.assertTrue(any("trusted main-branch workflow" in item for item in self.evaluate()))

    def test_wrong_workflow_ref_is_rejected(self) -> None:
        self.attestation["event"]["workflow_ref"] = "owner/repo/.github/workflows/evil.yml@refs/heads/main"
        self.assertTrue(any("trusted main workflow ref" in item for item in self.evaluate()))

    def test_stage_six_rejects_pr_author_account(self) -> None:
        self.event["stage"] = "06-audit"
        self.event["reviewer_login"] = "reviewer"
        self.attestation["stage"] = "06-audit"
        self.attestation["authenticated_actor"]["account_id"] = self.pr_author_id
        self.workflow_run["actor"]["id"] = self.pr_author_id
        errors = self.evaluate()
        self.assertTrue(any("pull request author account" in item for item in errors))

    def test_stage_six_rejects_stage_five_attester(self) -> None:
        self.event["stage"] = "06-audit"
        self.event["reviewer_login"] = "reviewer"
        self.attestation["stage"] = "06-audit"
        errors = module.validate_attestation_payload(
            self.attestation, self.workflow_run, repository="owner/repo",
            pr_number=7, manifest=self.manifest, event=self.event,
            workflow_run_id=555, current_head=self.head, pr_author_id=self.pr_author_id,
            implementation_actor_ids={123}, root=self.root,
        )
        self.assertTrue(any("Stage 05/07 implementation actors" in item for item in errors))

    def test_stage_six_reviewer_must_be_authenticated_actor(self) -> None:
        self.event["stage"] = "06-audit"
        self.event["reviewer_login"] = "other-reviewer"
        self.event["candidate_sha"] = "d" * 40
        self.attestation["stage"] = "06-audit"
        self.attestation["candidate_sha"] = "d" * 40
        self.assertTrue(any("Stage 06 reviewer_login" in item for item in self.evaluate()))


if __name__ == "__main__":
    unittest.main()
