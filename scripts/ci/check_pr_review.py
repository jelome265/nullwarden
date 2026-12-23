#!/usr/bin/env python3
"""Require an independent, write-authorized human review of the exact PR head."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def api_get(url: str, token: str) -> Any:
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "nullwarden-icm-integration-gate",
        },
    )
    try:
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"GitHub API request failed closed: {exc}") from exc


def paged_get(api_base: str, path: str, token: str) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    page = 1
    while True:
        query = urlencode({"per_page": 100, "page": page})
        response = api_get(f"{api_base.rstrip('/')}/{path.lstrip('/')}?{query}", token)
        if not isinstance(response, list):
            raise RuntimeError(f"GitHub API returned an unexpected collection for {path}")
        results.extend(item for item in response if isinstance(item, dict))
        if len(response) < 100:
            return results
        page += 1
        if page > 100:
            raise RuntimeError(f"GitHub API pagination limit exceeded for {path}")


def load_manifest(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"cannot read validated ICM manifest {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("ICM manifest must be a JSON object")
    return value


def evaluate_review(
    *, event: dict[str, Any], manifest: dict[str, Any], reviews: list[dict[str, Any]],
    commits: list[dict[str, Any]], permission: str,
) -> list[str]:
    errors: list[str] = []
    pull_request = event.get("pull_request")
    if not isinstance(pull_request, dict):
        return ["workflow event does not contain a pull_request object"]
    head = pull_request.get("head")
    base = pull_request.get("base")
    author = pull_request.get("user")
    if not isinstance(head, dict) or not isinstance(head.get("sha"), str):
        errors.append("pull request head SHA is unavailable")
        head_sha = ""
    else:
        head_sha = head["sha"]
    if not isinstance(base, dict) or base.get("ref") != "main":
        errors.append("integration reviews are accepted only for pull requests targeting main")
    pr_author = author.get("login", "").lower() if isinstance(author, dict) else ""
    expected_audit = next(
        (entry for entry in reversed(manifest.get("events", []))
         if isinstance(entry, dict) and entry.get("stage") == "06-audit"),
        None,
    )
    if not isinstance(expected_audit, dict):
        errors.append("ICM run has no completed Stage 06 independent audit")
        expected_reviewer = ""
    else:
        expected_reviewer = str(expected_audit.get("reviewer_login", "")).lower()
        if expected_audit.get("candidate_sha") != manifest.get("candidate_sha"):
            errors.append("latest Stage 06 audit does not cover the final candidate SHA")

    contributors = {pr_author} if pr_author else set()
    if not commits:
        errors.append("pull request commit list is empty; contributor independence cannot be established")
    for index, commit in enumerate(commits, start=1):
        for identity_key in ("author", "committer"):
            identity = commit.get(identity_key)
            if not isinstance(identity, dict) or not isinstance(identity.get("login"), str) or not identity["login"]:
                errors.append(
                    f"commit {index} has no resolvable GitHub {identity_key}; cannot prove reviewer independence"
                )
                continue
            contributors.add(identity["login"].lower())

    latest_by_reviewer: dict[str, dict[str, Any]] = {}
    for review in reviews:
        user = review.get("user")
        login = user.get("login", "").lower() if isinstance(user, dict) else ""
        submitted_at = review.get("submitted_at")
        if not login or not submitted_at:
            continue
        previous = latest_by_reviewer.get(login)
        if previous is None or str(submitted_at) > str(previous.get("submitted_at", "")):
            latest_by_reviewer[login] = review

    for login, review in latest_by_reviewer.items():
        if review.get("state") == "CHANGES_REQUESTED":
            errors.append(f"reviewer {login} has an unresolved CHANGES_REQUESTED review")

    approved = [
        login for login, review in latest_by_reviewer.items()
        if review.get("state") == "APPROVED"
        and isinstance(review.get("user"), dict)
        and review["user"].get("type") == "User"
        and review.get("commit_id") == head_sha
        and login not in contributors
    ]
    if not approved:
        errors.append("no independent human approval exists for the exact current PR head SHA")
        return errors
    if expected_reviewer not in approved:
        errors.append("the Stage 06 auditor must approve the exact current PR head")
    if expected_reviewer in contributors:
        errors.append("Stage 06 auditor is also a PR author or commit contributor")
    if permission not in ("write", "maintain", "admin"):
        errors.append("independent reviewer must have write, maintain or admin permission")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        event_path = os.environ.get("GITHUB_EVENT_PATH")
        api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        if not repo or "/" not in repo:
            raise RuntimeError("GITHUB_REPOSITORY is missing or invalid")
        if not token:
            raise RuntimeError("GH_TOKEN/GITHUB_TOKEN is unavailable; refusing to skip review validation")
        if not event_path:
            raise RuntimeError("GITHUB_EVENT_PATH is unavailable")
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        if not isinstance(event, dict):
            raise RuntimeError("GitHub event payload must be an object")
        manifest = load_manifest(args.manifest)
        pull_request = event.get("pull_request")
        if not isinstance(pull_request, dict) or not isinstance(pull_request.get("number"), int):
            raise RuntimeError("event does not contain a pull request number")
        number = pull_request["number"]
        reviews = paged_get(api_base, f"repos/{repo}/pulls/{number}/reviews", token)
        commits = paged_get(api_base, f"repos/{repo}/pulls/{number}/commits", token)
        expected_audit = next(
            (entry for entry in reversed(manifest.get("events", []))
             if isinstance(entry, dict) and entry.get("stage") == "06-audit"),
            None,
        )
        reviewer = str(expected_audit.get("reviewer_login", "")) if expected_audit else ""
        permission = ""
        if reviewer:
            collaborator = api_get(
                f"{api_base.rstrip('/')}/repos/{repo}/collaborators/{reviewer}/permission", token,
            )
            if isinstance(collaborator, dict):
                permission = str(collaborator.get("permission", ""))
        errors = evaluate_review(
            event=event, manifest=manifest, reviews=reviews, commits=commits, permission=permission,
        )
        if errors:
            for error in errors:
                print(f"BLOCKED: {error}", file=sys.stderr)
            return 1
        print("PASS: independent Stage 06 auditor approved the exact PR head")
        return 0
    except (OSError, RuntimeError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
