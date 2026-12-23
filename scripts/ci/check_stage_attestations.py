#!/usr/bin/env python3
"""Verify ICM transitions against trusted GitHub Actions attestation artifacts."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

RUN_ID_RE = re.compile(r"^[1-9][0-9]{0,19}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
WORKFLOW_PATH = ".github/workflows/icm-stage-attestation.yml"


def api_request(url: str, token: str, *, binary: bool = False) -> Any:
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "nullwarden-icm-provenance-validator",
        },
    )
    try:
        with urlopen(request, timeout=20) as response:
            body = response.read()
        if binary:
            return body
        return json.loads(body.decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"GitHub API request failed closed: {exc}") from exc


def validate_attestation_payload(
    attestation: dict[str, Any], workflow_run: dict[str, Any], *,
    repository: str, pr_number: int, manifest: dict[str, Any],
    event: dict[str, Any], workflow_run_id: int, current_head: str,
    pr_author_id: int, implementation_actor_ids: set[int], root: Path,
) -> list[str]:
    errors: list[str] = []
    actor = attestation.get("authenticated_actor")
    run_actor = workflow_run.get("actor")
    run_event = attestation.get("event")
    expected = {
        "repository": repository,
        "pull_request_number": pr_number,
        "pull_request_author_account_id": pr_author_id,
        "run_id": manifest.get("run_id"),
        "sequence": event.get("sequence"),
        "stage": event.get("stage"),
        "artifact": event.get("artifact"),
        "artifact_sha256": event.get("artifact_sha256"),
        "candidate_sha": event.get("candidate_sha"),
        "base_sha": manifest.get("base_sha"),
    }
    for key, value in expected.items():
        if attestation.get(key) != value:
            errors.append(f"attestation {key} does not match manifest/PR transition")
    if attestation.get("schema_version") != 1:
        errors.append("unsupported attestation schema")
    if workflow_run.get("event") != "workflow_dispatch":
        errors.append("attestation run was not triggered by workflow_dispatch")
    if workflow_run.get("head_branch") != "main":
        errors.append("attestation workflow did not execute from main")
    if not str(workflow_run.get("path", "")).startswith(WORKFLOW_PATH + "@"):
        errors.append("attestation did not use the trusted main-branch workflow")
    if workflow_run.get("status") != "completed" or workflow_run.get("conclusion") != "success":
        errors.append("attestation workflow run did not complete successfully")
    if not isinstance(run_actor, dict) or not isinstance(actor, dict):
        errors.append("authenticated actor metadata is missing")
    else:
        if actor.get("type") != "User":
            errors.append("authenticated stage actor is not a human GitHub User")
        if actor.get("login") != run_actor.get("login"):
            errors.append("attested login differs from authenticated workflow-run actor")
        if actor.get("account_id") != run_actor.get("id"):
            errors.append("attested account ID differs from authenticated workflow-run actor")
        if actor.get("permission") not in ("write", "maintain", "admin"):
            errors.append("authenticated actor did not have write-level permission")
    if not isinstance(run_event, dict) or run_event.get("type") != "workflow_dispatch":
        errors.append("attestation does not identify its authenticated event")
    else:
        if run_event.get("workflow_run_id") != workflow_run_id:
            errors.append("attestation references a different workflow run")
        if run_event.get("workflow_run_attempt") != workflow_run.get("run_attempt"):
            errors.append("attestation references a different workflow run attempt")
        workflow_ref = run_event.get("workflow_ref")
        if not isinstance(workflow_ref, str) or not workflow_ref.endswith(
            f"/{WORKFLOW_PATH}@refs/heads/main"
        ):
            errors.append("attestation did not originate from the trusted main workflow ref")
    attested_head = attestation.get("pr_head_sha")
    if not isinstance(attested_head, str) or not SHA_RE.fullmatch(attested_head):
        errors.append("attested PR head SHA is missing or malformed")
    else:
        result = subprocess.run(
            ["git", "merge-base", "--is-ancestor", attested_head, current_head],
            cwd=root, check=False, capture_output=True,
        )
        if result.returncode != 0:
            errors.append("attested PR head is not an ancestor of the current PR head")
    if event.get("stage") == "06-audit":
        expected_reviewer = str(event.get("reviewer_login", "")).lower()
        authenticated_login = str(actor.get("login", "")).lower() if isinstance(actor, dict) else ""
        if not expected_reviewer or expected_reviewer != authenticated_login:
            errors.append("Stage 06 reviewer_login must match authenticated workflow actor")
        if isinstance(actor, dict) and actor.get("account_id") == pr_author_id:
            errors.append("Stage 06 auditor must not be the pull request author account")
        if isinstance(actor, dict) and actor.get("account_id") in implementation_actor_ids:
            errors.append("Stage 06 auditor must differ from authenticated Stage 05/07 implementation actors")
    return errors


def verify_artifact(
    *, api_base: str, repo: str, token: str, run_id: int, artifact_name: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    run = api_request(f"{api_base.rstrip('/')}/repos/{repo}/actions/runs/{run_id}", token)
    if not isinstance(run, dict):
        raise RuntimeError(f"workflow run {run_id} returned invalid metadata")
    query = urlencode({"per_page": 100, "page": 1})
    collection = api_request(
        f"{api_base.rstrip('/')}/repos/{repo}/actions/runs/{run_id}/artifacts?{query}", token,
    )
    if not isinstance(collection, dict) or not isinstance(collection.get("artifacts"), list):
        raise RuntimeError(f"workflow run {run_id} returned invalid artifact metadata")
    matches = [
        item for item in collection["artifacts"]
        if isinstance(item, dict) and item.get("name") == artifact_name
    ]
    if len(matches) != 1:
        raise RuntimeError(f"expected exactly one {artifact_name} artifact in run {run_id}")
    metadata = matches[0]
    if metadata.get("expired") is True:
        raise RuntimeError(f"attestation artifact in workflow run {run_id} has expired")
    artifact_id = metadata.get("id")
    if not isinstance(artifact_id, int):
        raise RuntimeError("attestation artifact has no numeric ID")
    archive_url = metadata.get("archive_download_url")
    if not isinstance(archive_url, str):
        archive_url = f"{api_base.rstrip('/')}/repos/{repo}/actions/artifacts/{artifact_id}/zip"
    archive = api_request(archive_url, token, binary=True)
    digest = metadata.get("digest")
    if isinstance(digest, str) and digest.startswith("sha256:"):
        if hashlib.sha256(archive).hexdigest() != digest.removeprefix("sha256:"):
            raise RuntimeError("downloaded artifact digest differs from GitHub metadata")
    try:
        with zipfile.ZipFile(io.BytesIO(archive)) as zipped:
            names = [name for name in zipped.namelist() if name.endswith("attestation.json")]
            if len(names) != 1:
                raise RuntimeError("artifact must contain exactly one attestation.json")
            value = json.loads(zipped.read(names[0]).decode("utf-8"))
    except (zipfile.BadZipFile, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"cannot decode attestation artifact: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("attestation artifact root must be a JSON object")
    return run, value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--pr-number", type=int, required=True)
    parser.add_argument("--head-sha", required=True)
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict) or not isinstance(manifest.get("events"), list):
            raise RuntimeError("ICM manifest is malformed")
        if manifest.get("provenance_required") is not True:
            raise RuntimeError("legacy manifest has no trusted stage provenance; start a new run")
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        if not repo or not token:
            raise RuntimeError("repository identity or GitHub API token is unavailable")
        if not SHA_RE.fullmatch(args.head_sha):
            raise RuntimeError("current PR head SHA is malformed")
        pull = api_request(f"{api_base.rstrip('/')}/repos/{repo}/pulls/{args.pr_number}", token)
        if not isinstance(pull, dict) or pull.get("state") != "open":
            raise RuntimeError("target pull request is not open")
        pull_base, pull_head, pull_user = pull.get("base"), pull.get("head"), pull.get("user")
        if not isinstance(pull_base, dict) or pull_base.get("ref") != "main":
            raise RuntimeError("target pull request no longer targets main")
        if not isinstance(pull_base.get("sha"), str) or pull_base["sha"] != manifest.get("base_sha"):
            raise RuntimeError("live pull request base SHA differs from immutable ICM base SHA")
        if not isinstance(pull_head, dict) or pull_head.get("sha") != args.head_sha:
            raise RuntimeError("live pull request head differs from checked-out candidate")
        if not isinstance(pull_user, dict) or not isinstance(pull_user.get("id"), int):
            raise RuntimeError("pull request author account ID is unavailable")
        pr_author_id = pull_user["id"]
        implementation_actor_ids: set[int] = set()
        seen: set[str] = set()
        for event in manifest["events"]:
            if not isinstance(event, dict):
                raise RuntimeError("ICM manifest event is malformed")
            attestation_id = str(event.get("attestation_run_id", ""))
            if not RUN_ID_RE.fullmatch(attestation_id):
                raise RuntimeError(
                    f"stage {event.get('stage')} sequence {event.get('sequence')} has no attestation run ID"
                )
            if attestation_id in seen:
                raise RuntimeError("one workflow run cannot authenticate multiple stage transitions")
            seen.add(attestation_id)
            sequence = event.get("sequence")
            if not isinstance(sequence, int):
                raise RuntimeError("stage sequence must be an integer")
            artifact_name = f"icm-stage-attestation-{manifest.get('run_id')}-{sequence}"
            workflow_run, attestation = verify_artifact(
                api_base=api_base, repo=repo, token=token,
                run_id=int(attestation_id), artifact_name=artifact_name,
            )
            errors = validate_attestation_payload(
                attestation, workflow_run, repository=repo, pr_number=args.pr_number,
                manifest=manifest, event=event, workflow_run_id=int(attestation_id),
                current_head=args.head_sha, pr_author_id=pr_author_id,
                implementation_actor_ids=implementation_actor_ids, root=root,
            )
            if errors:
                raise RuntimeError(
                    f"stage {event.get('stage')} sequence {sequence} rejected: " + "; ".join(errors)
                )
            authenticated_actor = attestation.get("authenticated_actor")
            if isinstance(authenticated_actor, dict):
                account_id = authenticated_actor.get("account_id")
                if isinstance(account_id, int):
                    if event.get("stage") == "05-implement":
                        implementation_actor_ids.add(account_id)
                    elif event.get("stage") == "07-remediate" and event.get("implementation_changed") is True:
                        implementation_actor_ids.add(account_id)
        print(f"PASS: authenticated GitHub provenance verified for {len(seen)} ICM transitions")
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, RuntimeError, KeyError, TypeError, ValueError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
