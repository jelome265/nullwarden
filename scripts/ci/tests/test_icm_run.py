"""Tests for ICM transitions, handoffs and revision-bound evidence."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "icm_run.py"
spec = importlib.util.spec_from_file_location("icm_run", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
RUN_ID = "icm-enforcement-test"
IMPLEMENTER = "developer-one"
AUDITOR = "reviewer-two"

HEADINGS = {
    "01-select": ["Requirement provenance", "Scope", "Security applicability", "Success conditions", "Research questions"],
    "02-research": ["Evidence", "Decision analysis", "Research disposition"],
    "03-investigate": ["Current-state evidence", "Data flow and trust boundaries", "Failure, concurrency and resource analysis", "Conclusion"],
    "04-plan": ["Requirements and exclusions", "Design and ownership", "Invariants and state transitions", "Tests and commands", "Definition of done"],
    "05-implement": ["Delivered changes", "Plan conformance", "Commands actually executed", "Security tests and scanner evidence", "Diff review and new dependencies"],
    "06-audit": ["Authority and audit basis", "Requirement evidence matrix", "Findings", "Residual risk", "Stage 07 handoff"],
    "07-remediate": ["Finding disposition", "Did implementation change?", "Tests/scans executed"],
    "08-verify": ["Gates", "Latest audit and remediation reconciliation", "Unexecuted/unavailable checks", "Conclusion: PASS / PARTIAL / FAIL with reason"],
    "09-deliver": ["Summary and requirements completed", "Changed paths/components", "Audit and verification references", "Human approvals actually received"],
}


class IcmRunTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "ICM Test")
        self.git("config", "user.email", "icm-test@example.invalid")
        (self.root / "README.md").write_text("# Fixture\n", encoding="utf-8")
        self.commit("initial")
        self.base_sha = self.git("rev-parse", "HEAD")
        result = self.run_cli(
            "init", "--run-id", RUN_ID, "--actor-login", IMPLEMENTER,
            "--security-relevant", "yes", "--base-sha", self.base_sha,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.manifest = Path("workspaces/nullwarden-engineering/runs") / RUN_ID / "run.json"
        self.commit("initialize run")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=self.root, check=True, text=True, capture_output=True)
        return result.stdout.strip()

    def commit(self, message: str) -> str:
        self.git("add", "--all")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root), *args],
            cwd=self.root, check=False, text=True, capture_output=True,
        )

    def write_stage(self, stage: str, candidate: str | None = None, reviewer: str | None = None) -> str:
        manifest = json.loads((self.root / self.manifest).read_text(encoding="utf-8"))
        headings = "\n".join(f"## {heading}" for heading in HEADINGS[stage])
        lines = [f"# {stage} report", f"Run ID: {RUN_ID}"]
        if stage == "06-audit":
            lines.append(f"Auditor: {reviewer}")
        if candidate:
            lines.append(f"Candidate revision: {candidate}")
        if stage == "07-remediate":
            lines.append(f"Source audit candidate: {manifest['candidate_sha']}")
        lines.append(headings)
        attempt = sum(1 for event in manifest["events"] if event["stage"] == stage) + 1
        relative = Path("workspaces/nullwarden-engineering/stages") / stage / "output" / f"{RUN_ID}-{stage}-{attempt:02d}.md"
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n\n".join(lines) + "\n", encoding="utf-8")
        return relative.as_posix()

    def complete(self, stage: str, *, actor: str = IMPLEMENTER, candidate: str | None = None,
                 reviewer: str | None = None, changed: str | None = None,
                 result: str | None = None) -> subprocess.CompletedProcess[str]:
        artifact = self.write_stage(stage, candidate=candidate, reviewer=reviewer)
        state = json.loads((self.root / self.manifest).read_text(encoding="utf-8"))
        attestation_id = str(1000 + len(state["events"]))
        args = ["complete", "--manifest", self.manifest.as_posix(), "--stage", stage,
                "--artifact", artifact, "--actor-login", actor,
                "--attestation-run-id", attestation_id]
        if candidate:
            args.extend(["--candidate-sha", candidate])
        if reviewer:
            args.extend(["--reviewer-login", reviewer])
        if changed:
            args.extend(["--implementation-changed", changed])
        if result:
            args.extend(["--result", result])
        completed = self.run_cli(*args)
        if completed.returncode == 0:
            self.commit(f"complete {stage}")
        else:
            Path(self.root / artifact).unlink(missing_ok=True)
        return completed

    def complete_to_stage_04(self) -> None:
        for stage in HEADINGS:
            if stage == "05-implement":
                break
            result = self.complete(stage)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def create_candidate(self) -> str:
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "implementation.py").write_text("VALUE = 1\n", encoding="utf-8")
        return self.commit("implement candidate")

    def complete_full_run(self) -> str:
        self.complete_to_stage_04()
        candidate = self.create_candidate()
        result = self.complete("05-implement", candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("06-audit", actor=AUDITOR, reviewer=AUDITOR, candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("07-remediate", candidate=candidate, changed="no")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("08-verify", candidate=candidate, result="pass")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("09-deliver", candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return candidate

    def test_cannot_skip_stage(self) -> None:
        result = self.run_cli(
            "complete", "--manifest", self.manifest.as_posix(), "--stage", "02-research",
            "--artifact", "missing.md", "--actor-login", IMPLEMENTER,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected 01-select", result.stderr)

    def test_missing_artifact_blocks_transition(self) -> None:
        args = ["complete", "--manifest", self.manifest.as_posix(), "--stage", "01-select",
                "--artifact", f"workspaces/nullwarden-engineering/stages/01-select/output/{RUN_ID}-missing.md",
                "--actor-login", IMPLEMENTER, "--attestation-run-id", "1000"]
        result = self.run_cli(*args)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing", result.stderr)

    def test_artifact_hash_detects_post_completion_edit(self) -> None:
        result = self.complete("01-select")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        manifest = json.loads((self.root / self.manifest).read_text(encoding="utf-8"))
        artifact = self.root / manifest["events"][0]["artifact"]
        artifact.write_text(artifact.read_text(encoding="utf-8") + "tampered\n", encoding="utf-8")
        result = self.run_cli("validate", "--manifest", self.manifest.as_posix())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("artifact hash mismatch", result.stderr)

    def test_stage_06_rejects_implementation_author(self) -> None:
        self.complete_to_stage_04()
        candidate = self.create_candidate()
        result = self.complete("05-implement", candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("06-audit", actor=IMPLEMENTER, reviewer=IMPLEMENTER, candidate=candidate)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("independent reviewer", result.stderr)

    def test_stage_08_rejects_audit_for_different_candidate(self) -> None:
        self.complete_to_stage_04()
        candidate = self.create_candidate()
        result = self.complete("05-implement", candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("06-audit", actor=AUDITOR, reviewer=AUDITOR, candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        other_candidate = self.git("rev-parse", "HEAD")
        result = self.complete("07-remediate", candidate=other_candidate, changed="no")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("preserve candidate SHA", result.stderr)

    def test_full_run_passes_revision_and_state_validation(self) -> None:
        candidate = self.complete_full_run()
        result = self.run_cli("validate", "--manifest", self.manifest.as_posix(), "--integration")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn(candidate, result.stdout)

    def test_integration_rejects_incomplete_run(self) -> None:
        self.complete_to_stage_04()
        result = self.run_cli("validate", "--manifest", self.manifest.as_posix(), "--integration")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("all nine stages", result.stderr)


    def test_validate_rejects_a_different_pr_base_sha(self) -> None:
        result = self.run_cli(
            "validate", "--manifest", self.manifest.as_posix(), "--base-sha", "1" * 40,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("does not match the current pull request base SHA", result.stderr)

    def test_integration_rejects_code_changes_after_candidate(self) -> None:
        candidate = self.complete_full_run()
        (self.root / "src" / "implementation.py").write_text("VALUE = 2\n", encoding="utf-8")
        self.commit("unreviewed code change")
        result = self.run_cli("validate", "--manifest", self.manifest.as_posix(), "--integration")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("candidate SHA is stale", result.stderr)
        self.assertEqual(len(candidate), 40)

    def test_code_changing_remediation_requires_reaudit(self) -> None:
        self.complete_to_stage_04()
        candidate = self.create_candidate()
        result = self.complete("05-implement", candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("06-audit", actor=AUDITOR, reviewer=AUDITOR, candidate=candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        (self.root / "src" / "implementation.py").write_text("VALUE = 2\n", encoding="utf-8")
        new_candidate = self.commit("remediate implementation")
        result = self.complete("07-remediate", candidate=new_candidate, changed="yes")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("08-verify", candidate=new_candidate, result="pass")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected 06-audit", result.stderr)
        result = self.complete("06-audit", actor=AUDITOR, reviewer=AUDITOR, candidate=new_candidate)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("07-remediate", candidate=new_candidate, changed="no")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        result = self.complete("08-verify", candidate=new_candidate, result="pass")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)



    def test_stage_report_must_exist_at_manifest_transition_commit(self) -> None:
        manifest_path = self.root / self.manifest
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        report_relative = (
            Path("workspaces/nullwarden-engineering/stages/01-select/output")
            / f"{RUN_ID}-01-select.md"
        )
        report_content = f"# Stage 01 report\n\nRun ID: {RUN_ID}\n"
        manifest["events"] = [{
            "sequence": 1,
            "stage": "01-select",
            "artifact": report_relative.as_posix(),
            "artifact_sha256": __import__("hashlib").sha256(report_content.encode("utf-8")).hexdigest(),
            "actor_login": IMPLEMENTER,
            "completed_at": "2026-12-23T00:00:00Z",
            "inputs": [],
        }]
        manifest["current_stage"] = "02-research"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.commit("append Stage 01 before artifact exists")

        report_path = self.root / report_relative
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report_content, encoding="utf-8")
        head = self.commit("add delayed stage report")

        errors = module.validate_append_only_manifest(
            self.root, manifest_path, self.base_sha, head, manifest,
        )
        self.assertTrue(
            any("did not exist at manifest transition commit" in error for error in errors),
            errors,
        )

    def test_append_only_history_rejects_rewriting_a_previous_event(self) -> None:
        manifest_path = self.root / self.manifest
        base_sha = self.base_sha
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["events"] = [{"sequence": 1, "stage": "01-select", "actor_login": IMPLEMENTER}]
        manifest["current_stage"] = "02-research"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        self.commit("append Stage 01 event")

        manifest["events"][0]["actor_login"] = "forged-actor"
        manifest["events"].append({"sequence": 2, "stage": "02-research", "actor_login": IMPLEMENTER})
        manifest["current_stage"] = "03-investigate"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        head_sha = self.commit("rewrite prior event")

        errors = module.validate_append_only_manifest(
            self.root, manifest_path, base_sha, head_sha, manifest,
        )
        self.assertTrue(any("rewrote or removed a prior stage event" in error for error in errors), errors)

if __name__ == "__main__":
    unittest.main()
