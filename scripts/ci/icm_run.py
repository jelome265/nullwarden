#!/usr/bin/env python3
"""Enforce Nullwarden ICM run transitions and revision-bound evidence.

Uses only the Python standard library. This is governance tooling, not product runtime.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
WORKSPACE = Path("workspaces/nullwarden-engineering")
RUNS_DIR = WORKSPACE / "runs"
MAX_EVENTS = 64
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
RUN_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")

STAGES = (
    "01-select", "02-research", "03-investigate", "04-plan", "05-implement",
    "06-audit", "07-remediate", "08-verify", "09-deliver",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    "01-select": ("Requirement provenance", "Scope", "Security applicability",
                  "Success conditions", "Research questions"),
    "02-research": ("Evidence", "Decision analysis", "Research disposition"),
    "03-investigate": ("Current-state evidence", "Data flow and trust boundaries",
                       "Failure, concurrency and resource analysis", "Conclusion"),
    "04-plan": ("Requirements and exclusions", "Design and ownership",
                "Invariants and state transitions", "Tests and commands", "Definition of done"),
    "05-implement": ("Delivered changes", "Plan conformance", "Commands actually executed",
                     "Security tests and scanner evidence", "Diff review and new dependencies"),
    "06-audit": ("Authority and audit basis", "Requirement evidence matrix", "Findings",
                 "Residual risk", "Stage 07 handoff"),
    "07-remediate": ("Finding disposition", "Did implementation change?", "Tests/scans executed"),
    "08-verify": ("Gates", "Latest audit and remediation reconciliation",
                  "Unexecuted/unavailable checks", "Conclusion: PASS / PARTIAL / FAIL with reason"),
    "09-deliver": ("Summary and requirements completed", "Changed paths/components",
                   "Audit and verification references", "Human approvals actually received"),
}


def fail(message: str) -> None:
    raise ValueError(message)


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, check=False,
                            capture_output=True, text=True)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        fail(f"git {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def is_commit(root: Path, sha: str) -> bool:
    if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
        return False
    result = subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"],
                            cwd=root, check=False, capture_output=True)
    return result.returncode == 0


def is_ancestor(root: Path, ancestor: str, descendant: str) -> bool:
    result = subprocess.run(["git", "merge-base", "--is-ancestor", ancestor, descendant],
                            cwd=root, check=False, capture_output=True)
    return result.returncode == 0


def safe_relative_file(root: Path, relative: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        fail(f"artifact path must be repository-relative and traversal-free: {relative}")
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        fail(f"artifact path escapes repository: {relative}")
    if not resolved.is_file():
        fail(f"required artifact is missing or not a regular file: {relative}")
    return resolved


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_json_no_duplicates(raw: str) -> Any:
    def pairs_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        output: dict[str, Any] = {}
        for key, value in pairs:
            if key in output:
                fail(f"duplicate JSON key: {key}")
            output[key] = value
        return output
    return json.loads(raw, object_pairs_hook=pairs_hook)


def manifest_path(root: Path, run_id: str) -> Path:
    if not RUN_ID_RE.fullmatch(run_id):
        fail("run ID must match [a-z0-9][a-z0-9-]{2,63}")
    return root / RUNS_DIR / run_id / "run.json"


def read_manifest(root: Path, path: Path) -> tuple[dict[str, Any], str]:
    try:
        resolved = path.resolve()
        resolved.relative_to(root.resolve())
        raw = resolved.read_text(encoding="utf-8")
        manifest = parse_json_no_duplicates(raw)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        fail(f"cannot read run manifest {path}: {exc}")
    if not isinstance(manifest, dict):
        fail("run manifest root must be a JSON object")
    return manifest, raw


def write_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    temporary_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, prefix=".run-", suffix=".tmp",
            delete=False,
        ) as stream:
            temporary_name = stream.name
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, path)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)


def expected_next(events: list[dict[str, Any]]) -> str | None:
    if not events:
        return STAGES[0]
    last = events[-1]
    stage = last["stage"]
    if stage in STAGES[:5]:
        return STAGES[STAGES.index(stage) + 1]
    if stage == "06-audit":
        return "07-remediate"
    if stage == "07-remediate":
        return "06-audit" if last["implementation_changed"] else "08-verify"
    if stage == "08-verify":
        return "09-deliver" if last["result"] == "pass" else "07-remediate"
    return None


def expected_state(events: list[dict[str, Any]]) -> str:
    return "ready_for_integration" if events and events[-1]["stage"] == "09-deliver" else "in_progress"


def validate_report(
    root: Path, run_id: str, stage: str, artifact: str, candidate_sha: str | None,
    reviewer_login: str | None, source_candidate_sha: str | None = None,
) -> tuple[Path, str]:
    expected_dir = WORKSPACE / "stages" / stage / "output"
    path = safe_relative_file(root, artifact)
    relative = Path(artifact)
    if relative.parent != expected_dir or not relative.name.startswith(f"{run_id}-") or relative.suffix != ".md":
        fail(f"{stage} artifact must be named {expected_dir}/{run_id}-*.md; got {artifact}")
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeError as exc:
        fail(f"stage artifact is not UTF-8: {artifact}: {exc}")
    if run_id not in content:
        fail(f"stage artifact does not identify run ID {run_id}: {artifact}")
    headings = {
        line.lstrip("# ").strip().rstrip(":")
        for line in content.splitlines()
        if line.lstrip().startswith("## ")
    }
    missing = [heading for heading in REQUIRED_HEADINGS[stage] if heading not in headings]
    if missing:
        fail(f"{stage} artifact is missing required headings: {', '.join(missing)}")
    if candidate_sha and candidate_sha not in content:
        fail(f"{stage} artifact must explicitly reference candidate SHA {candidate_sha}")
    if source_candidate_sha and source_candidate_sha not in content:
        fail(f"{stage} artifact must explicitly reference source audit candidate SHA {source_candidate_sha}")
    if stage == "06-audit" and (
        not reviewer_login or reviewer_login.lower() not in content.lower()
    ):
        fail("Stage 06 artifact must identify its reviewer login")
    return path, sha256_file(path)


def require_non_evidence_change(root: Path, base_sha: str, candidate_sha: str, run_id: str) -> None:
    changed = git(root, "diff", "--name-only", f"{base_sha}...{candidate_sha}").splitlines()
    evidence_only = []
    for path in changed:
        is_run_manifest = path == f"{RUNS_DIR.as_posix()}/{run_id}/run.json"
        is_run_report = (
            path.startswith(f"{WORKSPACE.as_posix()}/stages/")
            and "/output/" in path
            and Path(path).name.startswith(f"{run_id}-")
            and path.endswith(".md")
        )
        if not is_run_manifest and not is_run_report:
            evidence_only.append(path)
    if not evidence_only:
        fail("candidate SHA must contain an engineering change beyond ICM evidence artifacts")
