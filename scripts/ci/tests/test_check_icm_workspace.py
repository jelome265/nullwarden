"""Tests for the Nullwarden documentation/ICM checker."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "check-icm-workspace"


class LinkCheckerTests(unittest.TestCase):
    def run_checker(
        self, root: Path, *, links_only: bool = True
    ) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(SCRIPT), "--root", str(root)]
        if links_only:
            command.append("--links-only")
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_valid_local_and_external_links_pass(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "docs" / "guide.md").write_text("# Guide\n", encoding="utf-8")
            (root / "README.md").write_text(
                "[Guide](docs/guide.md) [Spec](https://example.com/spec) [Section](#top)\n",
                encoding="utf-8",
            )

            result = self.run_checker(root)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_missing_relative_link_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "[Missing](docs/missing.md)\n", encoding="utf-8"
            )

            result = self.run_checker(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing reference", result.stderr)

    def test_reference_outside_repository_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            (root / "README.md").write_text(
                "[Outside](../../outside.md)\n", encoding="utf-8"
            )

            result = self.run_checker(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("escapes repository", result.stderr)

    def test_links_inside_fenced_code_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text(
                "~~~md\n[Illustration](not-a-real-file.md)\n~~~\n",
                encoding="utf-8",
            )

            result = self.run_checker(root)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_missing_icm_structure_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# Fixture\n", encoding="utf-8")

            result = self.run_checker(root, links_only=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("required ICM/product path missing", result.stderr)
            self.assertIn("workspaces/nullwarden-engineering/stages/01-select/CONTEXT.md", result.stderr)


if __name__ == "__main__":
    unittest.main()
