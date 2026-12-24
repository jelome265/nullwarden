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
def validate_append_only_manifest(
    root: Path, manifest_file: Path, base_sha: str, head_sha: str,
    final_manifest: dict[str, Any],
) -> list[str]:
    """Require genesis plus exactly one immutable event append per manifest commit."""
    errors: list[str] = []
    relative = manifest_file.resolve().relative_to(root.resolve()).as_posix()
    exists_at_base = subprocess.run(
        ["git", "cat-file", "-e", f"{base_sha}:{relative}"],
        cwd=root, check=False, capture_output=True,
    ).returncode == 0
    if exists_at_base:
        return ["run manifest already exists at base revision; run IDs must be unique"]

    commits = git(root, "log", "--reverse", "--format=%H", f"{base_sha}..{head_sha}", "--", relative).splitlines()
    if not commits:
        return ["run manifest has no committed transition history"]

    previous: dict[str, Any] | None = None
    immutable_fields = (
        "schema_version", "run_id", "repository", "base_ref", "base_sha",
        "created_by", "security_relevant", "provenance_required",
    )

    for index, commit_sha in enumerate(commits, start=1):
        changed = git(
            root, "diff-tree", "--no-commit-id", "--name-only", "-r",
            "--first-parent", commit_sha,
        ).splitlines()
        if relative not in changed or len(changed) > 2:
            errors.append(
                f"manifest history commit {commit_sha} may change only {relative} and its newly recorded report; got {changed}"
            )
            continue
        try:
            raw = git(root, "show", f"{commit_sha}:{relative}")
            current = parse_json_no_duplicates(raw)
        except (ValueError, json.JSONDecodeError) as exc:
            errors.append(f"cannot parse manifest history at {commit_sha}: {exc}")
            continue
        if not isinstance(current, dict) or not isinstance(current.get("events"), list):
            errors.append(f"manifest history at {commit_sha} is malformed")
            continue

        if previous is None:
            if set(changed) != {relative}:
                errors.append("manifest genesis commit must create only the empty run manifest")
            if current["events"] != []:
                errors.append("manifest genesis must contain no completed stage events")
            if current.get("state") != "in_progress" or current.get("current_stage") != STAGES[0]:
                errors.append("manifest genesis must begin in_progress at Stage 01")
            if current.get("candidate_sha") is not None:
                errors.append("manifest genesis must not contain a candidate SHA")
        else:
            for field in immutable_fields:
                if current.get(field) != previous.get(field):
                    errors.append(f"manifest history changed immutable field {field}")
            previous_events = previous.get("events", [])
            current_events = current["events"]
            if len(current_events) != len(previous_events) + 1:
                errors.append(
                    f"manifest history commit {commit_sha} must append exactly one stage event"
                )
            elif current_events[:-1] != previous_events:
                errors.append(
                    f"manifest history commit {commit_sha} rewrote or removed a prior stage event"
                )
            else:
                new_artifact = current_events[-1].get("artifact")
                expected_changed = {relative}
                if isinstance(new_artifact, str) and new_artifact in changed:
                    expected_changed.add(new_artifact)
                if set(changed) != expected_changed:
                    errors.append(
                        f"manifest history commit {commit_sha} contains unrelated changes: {changed}"
                    )
            expected_candidate: str | None = None
            for recorded_event in current_events:
                if not isinstance(recorded_event, dict):
                    continue
                if recorded_event.get("stage") == "05-implement":
                    expected_candidate = recorded_event.get("candidate_sha")
                elif recorded_event.get("stage") == "07-remediate" and recorded_event.get("implementation_changed") is True:
                    expected_candidate = recorded_event.get("candidate_sha")
            if current.get("candidate_sha") != expected_candidate:
                errors.append(f"manifest history commit {commit_sha} has inconsistent candidate_sha")
            if current.get("state") != expected_state(current_events):
                errors.append(f"manifest history commit {commit_sha} has inconsistent state")
            if current.get("current_stage") != expected_next(current_events):
                errors.append(f"manifest history commit {commit_sha} has inconsistent current_stage")

            if len(current_events) == len(previous_events) + 1 and current_events[:-1] == previous_events:
                new_event = current_events[-1]
                new_artifact = new_event.get("artifact") if isinstance(new_event, dict) else None
                expected_digest = new_event.get("artifact_sha256") if isinstance(new_event, dict) else None
                if not isinstance(new_artifact, str) or not isinstance(expected_digest, str):
                    errors.append(f"manifest history commit {commit_sha} lacks artifact path/digest")
                else:
                    artifact_at_commit = subprocess.run(
                        ["git", "show", f"{commit_sha}:{new_artifact}"],
                        cwd=root, check=False, capture_output=True,
                    )
                    if artifact_at_commit.returncode != 0:
                        errors.append(
                            f"stage report {new_artifact} did not exist at manifest transition commit {commit_sha}"
                        )
                    elif hashlib.sha256(artifact_at_commit.stdout).hexdigest() != expected_digest:
                        errors.append(
                            f"stage report {new_artifact} digest does not match bytes at transition commit {commit_sha}"
                        )
        previous = current

    try:
        head_raw = git(root, "show", f"{head_sha}:{relative}")
        head_manifest = parse_json_no_duplicates(head_raw)
        if head_manifest != final_manifest:
            errors.append("working manifest does not match the committed PR-head manifest")
    except (ValueError, json.JSONDecodeError) as exc:
        errors.append(f"cannot parse PR-head manifest: {exc}")
    return errors


def validate_manifest(
    root: Path, manifest: dict[str, Any], manifest_file: Path, *, integration: bool = False,
    expected_head: str | None = None, expected_base: str | None = None,
) -> list[str]:
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    if manifest.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"unsupported manifest schema_version: {manifest.get('schema_version')!r}")
        return errors
    run_id = manifest.get("run_id")
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        errors.append("invalid run_id")
        return errors
    if manifest_file.resolve() != manifest_path(root, run_id).resolve():
        errors.append("manifest path does not match its run_id")
    if not isinstance(manifest.get("repository"), str) or "/" not in manifest["repository"]:
        errors.append("manifest repository must be owner/name")
    if manifest.get("base_ref") != "main":
        errors.append("base_ref must be main for integration")
    base_sha = manifest.get("base_sha")
    check(isinstance(base_sha, str) and is_commit(root, base_sha),
          "base_sha must identify an available commit")
    check(expected_base is None or base_sha == expected_base,
          "manifest base_sha does not match the current pull request base SHA")

    events = manifest.get("events")
    if not isinstance(events, list):
        errors.append("events must be an array")
        return errors
    check(len(events) <= MAX_EVENTS, f"run exceeds maximum event count ({MAX_EVENTS})")
    implementation_authors: set[str] = set()
    candidate_sha: str | None = None
    latest_audit_sha: str | None = None
    prior_events: list[dict[str, Any]] = []

    for index, event in enumerate(events):
        if not isinstance(event, dict):
            errors.append(f"event {index + 1} must be an object")
            break
        expected_stage = expected_next(prior_events)
        check(event.get("sequence") == index + 1,
              f"event {index + 1}: sequence must be {index + 1}")
        check(event.get("stage") == expected_stage,
              f"event {index + 1}: invalid transition; expected {expected_stage}, got {event.get('stage')}")
        stage = event.get("stage")
        if stage not in STAGES:
            errors.append(f"event {index + 1}: unknown stage {stage!r}")
            break
        actor = event.get("actor_login")
        check(isinstance(actor, str) and LOGIN_RE.fullmatch(actor) is not None,
              f"event {index + 1}: actor_login is invalid")
        check(event.get("executor_kind", "agent") in ("human", "agent", "automation"),
              f"event {index + 1}: executor_kind is invalid")
        if manifest.get("provenance_required") is True:
            check(
                isinstance(event.get("attestation_run_id"), str)
                and re.fullmatch(r"[1-9][0-9]{0,19}", event["attestation_run_id"]) is not None,
                f"event {index + 1}: authenticated stage attestation_run_id is required",
            )
        artifact = event.get("artifact")
        check(isinstance(artifact, str), f"event {index + 1}: artifact path is required")
        check(
            not any(prior.get("artifact") == artifact for prior in prior_events),
            f"event {index + 1}: stage artifact paths must be unique within a run",
        )
        inputs = event.get("inputs")
        expected_inputs = [
            {"sequence": prior["sequence"], "stage": prior["stage"],
             "artifact": prior["artifact"], "sha256": prior["artifact_sha256"]}
            for prior in prior_events
        ]
        check(inputs == expected_inputs, f"event {index + 1}: incomplete or altered handoff inputs")

        event_candidate = event.get("candidate_sha")
        reviewer_login = event.get("reviewer_login")
        implementation_changed = event.get("implementation_changed")
        result = event.get("result")
        try:
            _, actual_hash = validate_report(
                root, run_id, stage, artifact, event_candidate, reviewer_login,
                event.get("source_candidate_sha"),
            )
            check(event.get("artifact_sha256") == actual_hash,
                  f"event {index + 1}: artifact hash mismatch: {artifact}")
        except ValueError as exc:
            errors.append(f"event {index + 1}: {exc}")

        if stage == "05-implement":
            check(isinstance(event_candidate, str) and is_commit(root, event_candidate),
                  "Stage 05 must record an available candidate commit SHA")
            if isinstance(event_candidate, str) and is_commit(root, event_candidate):
                check(isinstance(base_sha, str) and is_ancestor(root, base_sha, event_candidate),
                      "Stage 05 candidate must descend from base_sha")
                if isinstance(base_sha, str):
                    try:
                        require_non_evidence_change(root, base_sha, event_candidate, run_id)
                    except ValueError as exc:
                        errors.append(str(exc))
                candidate_sha = event_candidate
                if isinstance(actor, str):
                    implementation_authors.add(actor.lower())
        elif stage == "06-audit":
            check(candidate_sha is not None and event_candidate == candidate_sha,
                  "Stage 06 must audit the current implementation candidate SHA")
            check(isinstance(reviewer_login, str) and LOGIN_RE.fullmatch(reviewer_login) is not None,
                  "Stage 06 must record reviewer_login")
            if isinstance(reviewer_login, str):
                check(reviewer_login.lower() not in implementation_authors,
                      "Stage 06 reviewer must differ from every declared implementation executor")
            if event_candidate == candidate_sha:
                latest_audit_sha = event_candidate
        elif stage == "07-remediate":
            check(isinstance(implementation_changed, bool),
                  "Stage 07 must declare implementation_changed as a boolean")
            check(event.get("source_candidate_sha") == candidate_sha,
                  "Stage 07 must identify the candidate SHA that its source audit covered")
            if implementation_changed is True:
                check(isinstance(event_candidate, str) and is_commit(root, event_candidate),
                      "code-changing remediation must record a new candidate SHA")
                check(event_candidate != candidate_sha,
                      "code-changing remediation must advance candidate SHA")
                if isinstance(event_candidate, str) and is_commit(root, event_candidate):
                    check(isinstance(base_sha, str) and is_ancestor(root, base_sha, event_candidate),
                          "remediation candidate must descend from base_sha")
                    if isinstance(base_sha, str):
                        try:
                            require_non_evidence_change(root, base_sha, event_candidate, run_id)
                        except ValueError as exc:
                            errors.append(str(exc))
                    candidate_sha = event_candidate
                    latest_audit_sha = None
                    if isinstance(actor, str):
                        implementation_authors.add(actor.lower())
            else:
                check(event_candidate == candidate_sha,
                      "non-code-changing remediation must preserve candidate SHA")
        elif stage == "08-verify":
            check(result in ("pass", "fail"), "Stage 08 result must be pass or fail")
            check(event_candidate == candidate_sha,
                  "Stage 08 must verify the current candidate SHA")
            check(latest_audit_sha == candidate_sha,
                  "Stage 08 requires a Stage 06 audit of the exact candidate after the latest code change")
        elif stage == "09-deliver":
            check(event_candidate == candidate_sha,
                  "Stage 09 must deliver the verified candidate SHA")
            check(bool(prior_events) and prior_events[-1].get("stage") == "08-verify"
                  and prior_events[-1].get("result") == "pass",
                  "Stage 09 requires a passing Stage 08 verification handoff")

        prior_events.append(event)

    computed_state = expected_state(events)
    check(manifest.get("state") == computed_state,
          f"manifest state must be {computed_state}, not {manifest.get('state')!r}")
    expected_current = expected_next(events)
    check(manifest.get("current_stage") == expected_current,
          f"current_stage must be {expected_current!r}")
    check(manifest.get("candidate_sha") == candidate_sha,
          "manifest candidate_sha does not match the event history")
    if candidate_sha:
        check(is_commit(root, candidate_sha), "candidate_sha must identify an available commit")
        check(isinstance(base_sha, str) and is_ancestor(root, base_sha, candidate_sha),
              "candidate_sha must descend from base_sha")
        head = expected_head or git(root, "rev-parse", "HEAD")
        check(is_ancestor(root, candidate_sha, head),
              "candidate_sha must be an ancestor of the PR head")

    if integration:
        if isinstance(base_sha, str) and is_commit(root, base_sha):
            head = expected_head or git(root, "rev-parse", "HEAD")
            try:
                errors.extend(validate_append_only_manifest(
                    root, manifest_file, base_sha, head, manifest,
                ))
            except ValueError as exc:
                errors.append(f"append-only manifest validation failed: {exc}")
        check(computed_state == "ready_for_integration",
              "integration blocked: all nine stages and a passing verification are required")
        check(expected_current is None,
              "integration blocked: ICM run has an incomplete stage transition")
        if candidate_sha and is_commit(root, candidate_sha):
            head = expected_head or git(root, "rev-parse", "HEAD")
            if is_commit(root, head) and is_ancestor(root, candidate_sha, head):
                changed_after_candidate = git(
                    root, "diff", "--name-only", f"{candidate_sha}..{head}"
                ).splitlines()
                allowed_manifest = manifest_file.relative_to(root).as_posix()
                allowed_reports = {
                    event.get("artifact") for event in events
                    if isinstance(event, dict) and isinstance(event.get("artifact"), str)
                }
                for changed_path in changed_after_candidate:
                    if changed_path != allowed_manifest and changed_path not in allowed_reports:
                        errors.append(
                            f"candidate SHA is stale: {changed_path} changed after the audited candidate"
                        )

    expected_repository = os.environ.get("GITHUB_REPOSITORY")
    if expected_repository and manifest.get("repository") != expected_repository:
        errors.append("manifest repository does not match GITHUB_REPOSITORY")
    return errors


def command_init(args: argparse.Namespace) -> int:
    root = args.root.resolve()
    run_id = args.run_id
    path = manifest_path(root, run_id)
    if path.exists():
        fail(f"run already exists: {path.relative_to(root)}")
    if not LOGIN_RE.fullmatch(args.actor_login):
        fail("actor login is invalid")
    head = git(root, "rev-parse", "HEAD")
    base_sha = args.base_sha or head
    if not is_commit(root, base_sha) or not is_ancestor(root, base_sha, head):
        fail("base_sha must identify a commit at or before the current HEAD")
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "repository": args.repository,
        "base_ref": args.base_ref,
        "base_sha": base_sha,
        "created_by": args.actor_login,
        "provenance_required": True,
        "security_relevant": args.security_relevant == "yes",
        "state": "in_progress",
        "current_stage": "01-select",
        "candidate_sha": None,
        "events": [],
    }
    write_manifest(path, manifest)
    print(f"Created ICM run: {path.relative_to(root)}")
    print(f"Next stage: 01-select; base SHA: {base_sha}")
    return 0


def command_complete(args: argparse.Namespace) -> int:
    root = args.root.resolve()
    path = args.manifest.resolve()
    manifest, _ = read_manifest(root, path)
    errors = validate_manifest(root, manifest, path)
    if errors:
        fail("existing run manifest is invalid:\n- " + "\n- ".join(errors))
    events: list[dict[str, Any]] = manifest["events"]
    next_stage = expected_next(events)
    if args.stage != next_stage:
        fail(f"invalid transition: expected {next_stage}, received {args.stage}")
    if not LOGIN_RE.fullmatch(args.actor_login):
        fail("executor attribution login is invalid")
    if args.executor_kind not in ("human", "agent", "automation"):
        fail("executor kind is invalid")
    if manifest.get("provenance_required") is True and not re.fullmatch(
        r"[1-9][0-9]{0,19}", args.attestation_run_id or "",
    ):
        fail("a trusted GitHub stage attestation is required; supply --attestation-run-id")
    if len(events) >= MAX_EVENTS:
        fail(f"run exceeds maximum event count ({MAX_EVENTS})")

    current_candidate = manifest.get("candidate_sha")
    candidate = args.candidate_sha
    reviewer_login: str | None = None
    implementation_changed: bool | None = None
    result: str | None = None
    source_candidate_sha: str | None = current_candidate

    if args.stage == "05-implement":
        candidate = candidate or git(root, "rev-parse", "HEAD")
        if not is_commit(root, candidate) or not is_ancestor(root, manifest["base_sha"], candidate):
            fail("Stage 05 candidate must be an available commit descending from base_sha")
        if candidate == manifest["base_sha"]:
            fail("Stage 05 candidate must include implementation changes after base_sha")
        require_non_evidence_change(root, manifest["base_sha"], candidate, manifest["run_id"])
    elif args.stage == "06-audit":
        candidate = candidate or current_candidate
        reviewer_login = args.reviewer_login or args.actor_login
        if not candidate or candidate != current_candidate:
            fail("Stage 06 must audit the exact current candidate SHA")
        implementation_authors = {
            event.get("actor_login", "").lower() for event in events
            if event.get("stage") == "05-implement"
        }
        implementation_authors.update(
            event.get("actor_login", "").lower() for event in events
            if event.get("stage") == "07-remediate" and event.get("implementation_changed") is True
        )
        if reviewer_login.lower() in implementation_authors:
            fail("Stage 06 requires an independent reviewer who did not author implementation changes")
        # Stage 06 reviewer identity is verified using the trusted GitHub
        # attestation artifact, not the local executor declaration.
    elif args.stage == "07-remediate":
        if args.implementation_changed not in ("yes", "no"):
            fail("Stage 07 requires --implementation-changed yes|no")
        implementation_changed = args.implementation_changed == "yes"
        if implementation_changed:
            if not candidate or not is_commit(root, candidate):
                fail("code-changing remediation requires --candidate-sha for the new commit")
            if candidate == current_candidate:
                fail("code-changing remediation must advance to a different candidate SHA")
            if not is_ancestor(root, manifest["base_sha"], candidate):
                fail("remediation candidate must descend from base_sha")
            require_non_evidence_change(root, manifest["base_sha"], candidate, manifest["run_id"])
        else:
            candidate = current_candidate
            if args.candidate_sha and args.candidate_sha != current_candidate:
                fail("non-code-changing remediation must preserve candidate SHA")
    elif args.stage == "08-verify":
        candidate = candidate or current_candidate
        result = args.result
        if result not in ("pass", "fail"):
            fail("Stage 08 requires --result pass|fail")
        if candidate != current_candidate:
            fail("Stage 08 must verify the current candidate SHA")
        latest_audit = next((e for e in reversed(events) if e.get("stage") == "06-audit"), None)
        if not latest_audit or latest_audit.get("candidate_sha") != candidate:
            fail("Stage 08 requires a Stage 06 audit of the exact candidate after the latest code change")
        if events[-1]["stage"] != "07-remediate" or events[-1].get("implementation_changed"):
            fail("Stage 08 must follow a no-code-change Stage 07 disposition")
    elif args.stage == "09-deliver":
        candidate = candidate or current_candidate
        if candidate != current_candidate or not events or events[-1].get("stage") != "08-verify" or events[-1].get("result") != "pass":
            fail("Stage 09 requires a passing Stage 08 report for the current candidate SHA")

    if args.stage in ("05-implement", "06-audit", "07-remediate", "08-verify", "09-deliver"):
        if not candidate or not is_commit(root, candidate):
            fail(f"{args.stage} requires a valid candidate SHA")
        if not is_ancestor(root, candidate, git(root, "rev-parse", "HEAD")):
            fail("candidate SHA must be an ancestor of the current HEAD")

    artifact_path, artifact_hash = validate_report(
        root, manifest["run_id"], args.stage, args.artifact, candidate, reviewer_login,
        source_candidate_sha if args.stage == "07-remediate" else None,
    )
    previous_inputs = [
        {"sequence": event["sequence"], "stage": event["stage"],
         "artifact": event["artifact"], "sha256": event["artifact_sha256"]}
        for event in events
    ]
    event: dict[str, Any] = {
        "sequence": len(events) + 1,
        "stage": args.stage,
        "artifact": artifact_path.relative_to(root).as_posix(),
        "artifact_sha256": artifact_hash,
        "actor_login": args.actor_login,
        "executor_kind": args.executor_kind,
        "attestation_run_id": args.attestation_run_id,
        "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "inputs": previous_inputs,
    }
    if args.stage in ("05-implement", "06-audit", "07-remediate", "08-verify", "09-deliver"):
        event["candidate_sha"] = candidate
    if args.stage == "06-audit":
        event["reviewer_login"] = reviewer_login
    if args.stage == "07-remediate":
        event["implementation_changed"] = implementation_changed
        event["source_candidate_sha"] = source_candidate_sha
    if args.stage == "08-verify":
        event["result"] = result
    events.append(event)
    manifest["events"] = events
    manifest["candidate_sha"] = candidate if args.stage in (
        "05-implement", "06-audit", "07-remediate", "08-verify", "09-deliver"
    ) else current_candidate
    manifest["state"] = expected_state(events)
    manifest["current_stage"] = expected_next(events)

    post_errors = validate_manifest(root, manifest, path)
    if post_errors:
        fail("transition rejected:\n- " + "\n- ".join(post_errors))
    write_manifest(path, manifest)
    print(f"Completed {args.stage}: {args.artifact}")
    print(f"Next stage: {manifest['current_stage'] or 'ready for integration'}")
    if args.stage == "09-deliver":
        print("Run is ready for integration checks; this is not merge approval.")
    return 0


def command_validate(args: argparse.Namespace) -> int:
    root = args.root.resolve()
    manifest, _ = read_manifest(root, args.manifest)
    errors = validate_manifest(
        root, manifest, args.manifest.resolve(), integration=args.integration,
        expected_head=args.head_sha, expected_base=args.base_sha,
    )
    if errors:
        for error in errors:
            print(f"BLOCKED: {error}", file=sys.stderr)
        return 1
    print(f"PASS: ICM run {manifest['run_id']} ({manifest['state']})")
    if args.integration:
        print(f"PASS: all stage evidence is bound to candidate SHA {manifest['candidate_sha']}")
    else:
        print(f"Next stage: {manifest['current_stage'] or 'ready for integration'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="create a run at Stage 01")
    init_parser.add_argument("--run-id", required=True)
    init_parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", "jelome265/nullwarden"))
    init_parser.add_argument("--base-ref", default="main", choices=("main",))
    init_parser.add_argument("--base-sha")
    init_parser.add_argument("--actor-login", required=True)
    init_parser.add_argument("--security-relevant", required=True, choices=("yes", "no"))
    init_parser.set_defaults(handler=command_init)

    complete_parser = subparsers.add_parser("complete", help="complete the current stage")
    complete_parser.add_argument("--manifest", type=Path, required=True)
    complete_parser.add_argument("--stage", required=True, choices=STAGES)
    complete_parser.add_argument("--artifact", required=True)
    complete_parser.add_argument("--actor-login", required=True,
                                 help="Declared executor attribution; not authenticated identity")
    complete_parser.add_argument("--executor-kind", choices=("human", "agent", "automation"), default="agent")
    complete_parser.add_argument("--attestation-run-id",
                                 help="GitHub Actions run ID from the trusted stage attestation workflow")
    complete_parser.add_argument("--candidate-sha")
    complete_parser.add_argument("--reviewer-login")
    complete_parser.add_argument("--implementation-changed", choices=("yes", "no"))
    complete_parser.add_argument("--result", choices=("pass", "fail"))
    complete_parser.set_defaults(handler=command_complete)

    validate_parser = subparsers.add_parser("validate", help="validate transition history and evidence")
    validate_parser.add_argument("--manifest", type=Path, required=True)
    validate_parser.add_argument("--integration", action="store_true")
    validate_parser.add_argument("--head-sha")
    validate_parser.add_argument("--base-sha")
    validate_parser.set_defaults(handler=command_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
