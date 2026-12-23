"""Tests for trusted ICM pull-request context resolution."""
from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "resolve_pr_context.py"
spec = importlib.util.spec_from_file_location("resolve_pr_context", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ResolvePullRequestContextTests(unittest.TestCase):
    def test_script_declares_fail_closed_validation(self) -> None:
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn('base.get("ref") != "main"', source)
        self.assertIn('pull.get("state") != "open"', source)
        self.assertNotIn('head_repo.get("full_name") != repo', source)


if __name__ == "__main__":
    unittest.main()
