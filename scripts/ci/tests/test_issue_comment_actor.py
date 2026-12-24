"""Tests for authenticated maintainer ICM recheck authorization."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "check_issue_comment_actor.py"
spec = importlib.util.spec_from_file_location("check_issue_comment_actor", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class IssueCommentActorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.event_path = Path(self.temp.name) / "event.json"
        self.event = {
            "action": "created",
            "issue": {"number": 12, "pull_request": {"url": "https://api.github.com/repos/owner/repo/pulls/12"}},
            "comment": {
                "body": "/icm recheck",
                "user": {"login": "maintainer", "id": 123},
            },
        }
        self.event_path.write_text(json.dumps(self.event), encoding="utf-8")
        self.environment = {
            "GITHUB_REPOSITORY": "owner/repo",
            "GITHUB_ACTOR": "maintainer",
            "GITHUB_ACTOR_ID": "123",
            "GITHUB_API_URL": "https://api.github.com",
            "GH_TOKEN": "test-token",
        }

    def tearDown(self) -> None:
        self.temp.cleanup()

    def invoke(self, api_responses):
        output = io.StringIO()
        with patch.dict(os.environ, self.environment, clear=False):
            with patch.object(module, "api_get", side_effect=api_responses):
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    return module.main(["--event", str(self.event_path)]), output.getvalue()

    def test_authorized_writer_can_request_recheck(self) -> None:
        code, output = self.invoke([
            {"type": "User", "id": 123},
            {"permission": "write"},
        ])
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_rejects_actor_id_mismatch(self) -> None:
        code, output = self.invoke([{"type": "User", "id": 999}])
        self.assertEqual(code, 1)
        self.assertIn("matching account ID", output)

    def test_rejects_read_only_commenter(self) -> None:
        code, output = self.invoke([
            {"type": "User", "id": 123},
            {"permission": "read"},
        ])
        self.assertEqual(code, 1)
        self.assertIn("requires write", output)

    def test_rejects_issue_comment_not_on_pull_request(self) -> None:
        self.event["issue"].pop("pull_request")
        self.event_path.write_text(json.dumps(self.event), encoding="utf-8")
        code, output = self.invoke([])
        self.assertEqual(code, 1)
        self.assertIn("does not target a pull request", output)

    def test_rejects_other_comment_commands(self) -> None:
        self.event["comment"]["body"] = "/icm approve"
        self.event_path.write_text(json.dumps(self.event), encoding="utf-8")
        code, output = self.invoke([])
        self.assertEqual(code, 1)
        self.assertIn("exactly /icm recheck", output)


if __name__ == "__main__":
    unittest.main()
