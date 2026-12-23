#!/usr/bin/env python3
"""Run trusted ICM validators and publish one check on the exact PR head SHA."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


CHECK_NAME = "ICM trusted / Integration gate"


def api_request(
    api_base: str, repo: str, token: str, method: str, path: str,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{api_base.rstrip('/')}/repos/{repo}/{path.lstrip('/')}",
        data=body,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "nullwarden-icm-trusted-gate",
            "Content-Type": "application/json",
        },
    )
    try:
        with urlopen(request, timeout=20) as response:
            value = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"GitHub Checks API {method} failed closed: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("GitHub Checks API returned a non-object response")
    return value


def run_command(
    name: str, command: list[str], cwd: Path, *, timeout: int,
) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            command, cwd=cwd, check=False, capture_output=True, text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return False, f"## {name}\nTimed out after {timeout} seconds.\n\n{stdout}\n{stderr}"
    output = (result.stdout + "\n" + result.stderr).strip()
    if len(output) > 12000:
        output = output[-12000:]
    status = "PASS" if result.returncode == 0 else f"FAIL (exit {result.returncode})"
    return result.returncode == 0, f"## {name}: {status}\n\n{output or '(no output)'}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trusted-root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--pr-number", type=int, required=True)
    parser.add_argument("--base-sha", required=True)
    parser.add_argument("--head-sha", required=True)
    args = parser.parse_args()

    check_run_id: int | None = None
    api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    summary: list[str] = []
    passed = False
    try:
        if not repo or "/" not in repo or not token:
            raise RuntimeError("repository identity or GitHub token is unavailable")
        if len(args.base_sha) != 40 or len(args.head_sha) != 40:
            raise RuntimeError("PR base/head SHA is malformed")
        trusted = args.trusted_root.resolve()
        candidate = args.candidate_root.resolve()
        manifest = args.manifest.resolve()
        try:
            manifest.relative_to(candidate)
        except ValueError as exc:
            raise RuntimeError("manifest path must remain inside the candidate data directory") from exc
        if not (trusted / "scripts" / "ci" / "icm_run.py").is_file():
            raise RuntimeError("trusted validator is missing from the protected base checkout")
        if not (candidate / ".git").exists() and not (candidate / ".git").is_file():
            raise RuntimeError("candidate data checkout has no Git metadata")

        pull = api_request(
            api_base, repo, token, "GET", f"pulls/{args.pr_number}",
        )
        base, head = pull.get("base"), pull.get("head")
        if pull.get("state") != "open":
            raise RuntimeError("pull request is not open")
        if not isinstance(base, dict) or base.get("ref") != "main" or base.get("sha") != args.base_sha:
            raise RuntimeError("live PR base branch/SHA differs from the resolved candidate context")
        if not isinstance(head, dict) or head.get("sha") != args.head_sha:
            raise RuntimeError("live PR head changed before trusted validation")
        head_repo = head.get("repo")
        if not isinstance(head_repo, dict) or head_repo.get("full_name") != repo:
            raise RuntimeError("trusted ICM integration currently requires a same-repository PR")
        checkout = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=candidate,
            check=False, capture_output=True, text=True,
        )
        if checkout.returncode != 0 or checkout.stdout.strip() != args.head_sha:
            raise RuntimeError("candidate checkout does not match the live PR head")

        created = api_request(
            api_base, repo, token, "POST", "check-runs",
            {
                "name": CHECK_NAME,
                "head_sha": args.head_sha,
                "status": "in_progress",
                "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "external_id": (
                    f"{os.environ.get('GITHUB_RUN_ID', '0')}:"
                    f"{os.environ.get('GITHUB_RUN_ATTEMPT', '1')}"
                ),
                "output": {
                    "title": "Trusted ICM validation running",
                    "summary": "Executing protected-base validators against PR content as untrusted data.",
                },
            },
        )
        check_run_id = created.get("id")
        if not isinstance(check_run_id, int):
            raise RuntimeError("GitHub did not return a check-run ID")

        commands = [
            (
                "Trusted governance unit tests",
                [sys.executable, "-m", "unittest", "discover", "-s", "scripts/ci/tests", "-v"],
                trusted, 120,
            ),
            (
                "ICM lifecycle, handoff and candidate validation",
                [
                    sys.executable, str(trusted / "scripts/ci/icm_run.py"),
                    "--root", str(candidate), "validate",
                    "--manifest", str(manifest),
                    "--integration", "--base-sha", args.base_sha, "--head-sha", args.head_sha,
                ],
                trusted, 60,
            ),
            (
                "Exact-head independent review validation",
                [
                    sys.executable, str(trusted / "scripts/ci/check_pr_review.py"),
                    "--root", str(candidate), "--manifest", str(manifest),
                    "--pr-number", str(args.pr_number),
                ],
                trusted, 60,
            ),
            (
                "Authenticated stage-provenance validation",
                [
                    sys.executable, str(trusted / "scripts/ci/check_stage_attestations.py"),
                    "--root", str(candidate), "--manifest", str(manifest),
                    "--pr-number", str(args.pr_number), "--head-sha", args.head_sha,
                ],
                trusted, 120,
            ),
        ]
        failures = False
        for name, command, cwd, timeout in commands:
            ok, detail = run_command(name, command, cwd, timeout=timeout)
            summary.append(detail)
            if not ok:
                failures = True
                break
        passed = not failures
        return_code = 0 if passed else 1
    except (OSError, UnicodeError, RuntimeError, ValueError, TypeError) as exc:
        summary.append(f"## Trusted ICM gate error\n\n{exc}")
        return_code = 1

    if check_run_id is not None:
        conclusion = "success" if passed else "failure"
        output_summary = "\n\n".join(summary)
        if len(output_summary) > 60000:
            output_summary = output_summary[-60000:]
        try:
            api_request(
                api_base, repo, token or "", "PATCH", f"check-runs/{check_run_id}",
                {
                    "status": "completed",
                    "conclusion": conclusion,
                    "completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "output": {
                        "title": "Trusted ICM gate passed" if passed else "Trusted ICM gate blocked",
                        "summary": output_summary or "No validation output was produced.",
                    },
                },
            )
        except RuntimeError as exc:
            print(f"BLOCKED: unable to finalize trusted check run: {exc}", file=sys.stderr)
            return 2
    else:
        print("BLOCKED: no trusted check run was created; required check remains absent.", file=sys.stderr)

    for item in summary:
        print(item)
    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
