"""Tests for the trusted ICM workflow boundary."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class TrustedWorkflowBoundaryTests(unittest.TestCase):
    def test_trusted_workflow_does_not_use_pull_request_review_event(self) -> None:
        workflow = (ROOT / ".github/workflows/icm-integration.yml").read_text(encoding="utf-8")
        self.assertIn("pull_request_target:", workflow)
        self.assertIn("issue_comment:", workflow)
        self.assertNotIn("pull_request_review:", workflow)
        self.assertIn("edited", workflow)
        self.assertIn("refs/pull/", workflow)

    def test_candidate_workflow_is_read_only_and_untrusted(self) -> None:
        workflow = (ROOT / ".github/workflows/icm-candidate-ci.yml").read_text(encoding="utf-8")
        self.assertIn("pull_request:", workflow)
        self.assertIn("contents: read", workflow)
        self.assertIn("persist-credentials: false", workflow)

    def test_status_check_is_published_against_exact_pr_head(self) -> None:
        script = (ROOT / "scripts/ci/run_trusted_pr_gate.py").read_text(encoding="utf-8")
        self.assertIn('"head_sha": args.head_sha', script)
        self.assertIn('"checks"', (ROOT / ".github/workflows/icm-integration.yml").read_text(encoding="utf-8"))
        self.assertIn("checks: write", (ROOT / ".github/workflows/icm-integration.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
