#!/usr/bin/env python3
"""Create authenticated stage provenance from a trusted main-branch workflow event."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RUN_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
STAGES = (
    "01-select", "02-research", "03-investigate", "04-plan", "05-implement",
    "06-audit", "07-remediate", "08-verify", "09-deliver",
)
CANDIDATE_STAGES = set(STAGES[4:])


def fail(message: str) -> None:
    raise RuntimeError(message)


def api_get(api_base: str, path: str, token: str) -> dict[str, Any]:
    request = Request(
        f"{api_base.rstrip('/')}/{path.lstrip('/')}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "nullwarden-icm-stage-attestation",
        },
    )
    try:
        with urlopen(request, timeout=15) as response:
            value = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        fail(f"GitHub API request failed closed: {exc}")
    if not isinstance(value, dict):
        fail("GitHub API returned an invalid object")
    return value


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=root, check=False, capture_output=True, text=True,
    )
    if result.returncode != 0:
        fail(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--pr-number", type=int, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--sequence", type=int, required=True)
    parser.add_argument("--stage", choices=STAGES, required=True)
    parser.add_argument("--artifact", required=True)
    parser.add_argument("--candidate-sha")
    args = parser.parse_args()
    try:
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        actor_login = os.environ.get("GITHUB_ACTOR", "")
        actor_id_raw = os.environ.get("GITHUB_ACTOR_ID", "")
        workflow_ref = os.environ.get("GITHUB_WORKFLOW_REF", "")
        event_name = os.environ.get("GITHUB_EVENT_NAME", "")
        workflow_run_id = os.environ.get("GITHUB_RUN_ID", "")
        run_attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "")
        ref = os.environ.get("GITHUB_REF", "")
        if not repo or "/" not in repo or not token:
            fail("repository identity or GitHub API token is unavailable")
        if event_name != "workflow_dispatch" or ref != "refs/heads/main":
            fail("attestation must originate from workflow_dispatch on main")
        if not workflow_ref.endswith(
            "/.github/workflows/icm-stage-attestation.yml@refs/heads/main"
        ):
            fail("trusted main-branch attestation workflow did not initiate this run")
        if not LOGIN_RE.fullmatch(actor_login) or not actor_id_raw.isdigit():
            fail("authenticated GitHub actor identity is unavailable")
        if not workflow_run_id.isdigit() or not run_attempt.isdigit():
            fail("GitHub Actions run identity is unavailable")
        if not RUN_ID_RE.fullmatch(args.run_id) or args.sequence < 1:
            fail("ICM run ID or sequence is invalid")

        root = args.root.resolve()
        checkout_sha = git(root, "rev-parse", "HEAD")
        if not SHA_RE.fullmatch(checkout_sha):
            fail("PR checkout does not identify a valid commit")
        pull = api_get(api_base, f"repos/{repo}/pulls/{args.pr_number}", token)
        if pull.get("state") != "open":
            fail("target pull request must be open")
        base = pull.get("base")
        head = pull.get("head")
        author = pull.get("user")
        if not isinstance(base, dict) or base.get("ref") != "main":
            fail("ICM attestations are accepted only for pull requests targeting main")
        if not isinstance(head, dict) or head.get("sha") != checkout_sha:
            fail("PR head changed during attestation; restart against the current head")
        head_repo = head.get("repo")
        if not isinstance(head_repo, dict) or head_repo.get("full_name") != repo:
            fail("ICM attestations currently require a same-repository pull request")
        if (not isinstance(author, dict) or not isinstance(author.get("id"), int)
                or not isinstance(base.get("sha"), str)):
            fail("PR author or base identity is unavailable")

        manifest_path = (
            root / "workspaces" / "nullwarden-engineering" / "runs" / args.run_id / "run.json"
        )
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            fail(f"cannot read ICM manifest: {exc}")
        if not isinstance(manifest, dict) or manifest.get("run_id") != args.run_id:
            fail("ICM manifest identity differs from the requested run")
        if manifest.get("provenance_required") is not True:
            fail("only provenance-required ICM runs can receive trusted attestations")
        if manifest.get("repository") != repo or manifest.get("base_ref") != "main":
            fail("manifest repository/base branch differs from the pull request")
        if manifest.get("base_sha") != base["sha"]:
            fail("manifest base SHA differs from the live PR base SHA")
        events = manifest.get("events")
        if not isinstance(events, list) or len(events) + 1 != args.sequence:
            fail("requested sequence is not the next manifest transition")
        if manifest.get("current_stage") != args.stage:
            fail("requested stage is not the manifest's current stage")

        expected_dir = Path("workspaces/nullwarden-engineering/stages") / args.stage / "output"
        artifact_rel = Path(args.artifact)
        if (
            artifact_rel.is_absolute() or ".." in artifact_rel.parts
            or artifact_rel.parent != expected_dir
            or not artifact_rel.name.startswith(f"{args.run_id}-")
            or artifact_rel.suffix != ".md"
        ):
            fail("stage report is outside its required run-specific output directory")
        artifact_path = (root / artifact_rel).resolve()
        try:
            artifact_path.relative_to(root)
        except ValueError:
            fail("stage report path escapes the PR checkout")
        if not artifact_path.is_file():
            fail("stage report must already exist at the PR head")
        content = artifact_path.read_bytes()
        report = content.decode("utf-8")
        if args.run_id not in report:
            fail("stage report does not identify the ICM run")

        candidate_sha = args.candidate_sha
        if args.stage in CANDIDATE_STAGES:
            if not isinstance(candidate_sha, str) or not SHA_RE.fullmatch(candidate_sha):
                fail(f"{args.stage} requires a candidate SHA")
            if args.stage in ("06-audit", "08-verify", "09-deliver"):
                if candidate_sha != manifest.get("candidate_sha"):
                    fail(f"{args.stage} must attest the current manifest candidate SHA")
            git(root, "cat-file", "-e", f"{candidate_sha}^{{commit}}")
            ancestry = subprocess.run(
                ["git", "merge-base", "--is-ancestor", candidate_sha, checkout_sha],
                cwd=root, check=False, capture_output=True,
            )
            if ancestry.returncode != 0:
                fail("candidate SHA must be an ancestor of the attested PR head")
            if candidate_sha not in report:
                fail("stage report must explicitly reference the candidate SHA")
        elif candidate_sha:
            fail("Stages 01–04 must not attest a candidate SHA")
        if args.stage == "07-remediate":
            source_candidate = manifest.get("candidate_sha")
            if not isinstance(source_candidate, str) or source_candidate not in report:
                fail("Stage 07 report must identify the source audited candidate SHA")

        actor = api_get(api_base, f"users/{actor_login}", token)
        if actor.get("type") != "User" or str(actor.get("id")) != actor_id_raw:
            fail("authenticated actor must be a human GitHub User with a matching account ID")
        permission_response = api_get(
            api_base, f"repos/{repo}/collaborators/{actor_login}/permission", token,
        )
        permission = str(permission_response.get("permission", ""))
        if permission not in ("write", "maintain", "admin"):
            fail("authenticated actor must have write, maintain or admin permission")
        if args.stage == "06-audit":
            if actor_id_raw == str(author["id"]):
                fail("Stage 06 auditor must differ from the PR author account ID")
            if actor_login.lower() == str(author.get("login", "")).lower():
                fail("Stage 06 auditor must differ from the pull request author")
            if actor_login.lower() not in report.lower():
                fail("Stage 06 report must identify the authenticated auditor login")

        attestation = {
            "schema_version": 1,
            "repository": repo,
            "pull_request_number": args.pr_number,
            "pull_request_author_account_id": author["id"],
            "run_id": args.run_id,
            "sequence": args.sequence,
            "stage": args.stage,
            "artifact": artifact_rel.as_posix(),
            "artifact_sha256": hashlib.sha256(content).hexdigest(),
            "candidate_sha": candidate_sha,
            "base_sha": base["sha"],
            "pr_head_sha": checkout_sha,
            "authenticated_actor": {
                "provider": "github", "account_id": int(actor_id_raw),
                "login": actor_login, "type": actor.get("type"),
                "permission": permission,
            },
            "event": {
                "type": event_name, "workflow_run_id": int(workflow_run_id),
                "workflow_run_attempt": int(run_attempt), "workflow_ref": workflow_ref,
            },
        }
        output_dir = Path(os.environ.get("RUNNER_TEMP", "."))
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "attestation.json").write_text(
            json.dumps(attestation, indent=2, sort_keys=True) + "\n", encoding="utf-8",
        )
        print(f"Authenticated {args.stage} sequence {args.sequence} for PR #{args.pr_number}.")
        print(f"Actor: {actor_login}; GitHub account ID: {actor_id_raw}.")
        print(f"Attestation run ID: {workflow_run_id}.")
        return 0
    except (OSError, UnicodeError, RuntimeError, ValueError, KeyError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
