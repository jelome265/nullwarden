#!/usr/bin/env python3
"""Require an independent, write-authorized human review of the exact PR head."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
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


def implementation_commits_only(
    commits: list[dict[str, Any]], manifest: dict[str, Any], root: Path,
) -> list[dict[str, Any]]:
    """Return source-contributing commits up to the final candidate, excluding run evidence commits."""
    candidate_sha = manifest.get("candidate_sha")
    run_id = manifest.get("run_id")
    if not isinstance(candidate_sha, str) or not isinstance(run_id, str):
        raise RuntimeError("ICM manifest lacks a candidate SHA or run ID")

    candidate_index = next(
        (index for index, commit in enumerate(commits) if commit.get("sha") == candidate_sha),
        None,
    )
    if candidate_index is None:
        raise RuntimeError("final ICM candidate SHA is absent from the pull request commit list")

    candidate_event = next(
        (entry for entry in reversed(manifest.get("events", []))
         if isinstance(entry, dict)
         and entry.get("stage") in ("05-implement", "07-remediate")
         and entry.get("candidate_sha") == candidate_sha),
        None,
    )
    if not isinstance(candidate_event, dict):
        raise RuntimeError("manifest has no implementation event for its final candidate")
    declared_actor = str(candidate_event.get("actor_login", "")).lower()
    contributors: list[dict[str, Any]] = []

    for index, commit in enumerate(commits[:candidate_index + 1], start=1):
        commit_sha = commit.get("sha")
        if not isinstance(commit_sha, str):
            raise RuntimeError(f"pull request commit {index} has no SHA")
        result = subprocess.run(
            ["git", "diff-tree", "--no-commit-id", "--name-only", "-r", "--first-parent", commit_sha],
            cwd=root, check=False, capture_output=True, text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"cannot inspect changed paths for PR commit {commit_sha}")
        changed_paths = [line for line in result.stdout.splitlines() if line]
        if not changed_paths:
            raise RuntimeError(f"PR commit {commit_sha} has no inspectable changed paths")

        def is_run_evidence(path: str) -> bool:
            if path == f"workspaces/nullwarden-engineering/runs/{run_id}/run.json":
                return True
            relative = Path(path)
            return (
                path.startswith("workspaces/nullwarden-engineering/stages/")
                and "/output/" in path
                and relative.name.startswith(f"{run_id}-")
                and relative.suffix == ".md"
            )

        evidence_only = all(is_run_evidence(path) for path in changed_paths)
        if evidence_only:
            continue

        for identity_key in ("author", "committer"):
            identity = commit.get(identity_key)
            if not isinstance(identity, dict) or not isinstance(identity.get("login"), str) or not identity["login"]:
                raise RuntimeError(
                    f"implementation commit {commit_sha} has no resolvable GitHub {identity_key}"
                )
        if commit_sha == candidate_sha:
            identities = {
                str(commit.get(key, {}).get("login", "")).lower()
                for key in ("author", "committer")
                if isinstance(commit.get(key), dict)
            }
            if declared_actor not in identities:
                raise RuntimeError("Stage 05/07 actor does not match the GitHub identity on the candidate commit")
        contributors.append(commit)

    if not contributors:
        raise RuntimeError("candidate contains no inspectable implementation commits")
    return contributors


def validate_stage_actor_commits(
    commits: list[dict[str, Any]], manifest: dict[str, Any], root: Path,
) -> list[str]:
    """Bind every manifest transition actor to the GitHub identity on its append commit."""
    errors: list[str] = []
    run_id = manifest.get("run_id")
    base_sha = manifest.get("base_sha")
    if not isinstance(run_id, str) or not isinstance(base_sha, str):
        return ["manifest run identity/base revision is missing"]
    relative = f"workspaces/nullwarden-engineering/runs/{run_id}/run.json"
    commit_by_sha = {
        str(commit.get("sha")): commit for commit in commits
        if isinstance(commit.get("sha"), str)
    }
    history = subprocess.run(
        ["git", "log", "--reverse", "--format=%H", f"{base_sha}..HEAD", "--", relative],
        cwd=root, check=False, capture_output=True, text=True,
    )
    if history.returncode != 0 or not history.stdout.strip():
        return ["cannot identify committed ICM manifest transition history"]
    previous_events: list[dict[str, Any]] = []

    for index, commit_sha in enumerate(history.stdout.splitlines(), start=1):
        commit = commit_by_sha.get(commit_sha)
        if not isinstance(commit, dict):
            errors.append(f"manifest transition commit {commit_sha} is absent from the PR commit API")
            continue
        try:
            raw = subprocess.run(
                ["git", "show", f"{commit_sha}:{relative}"],
                cwd=root, check=True, capture_output=True, text=True,
            ).stdout
            state = json.loads(raw)
        except (subprocess.SubprocessError, json.JSONDecodeError) as exc:
            errors.append(f"cannot inspect manifest transition commit {commit_sha}: {exc}")
            continue
        if not isinstance(state, dict) or not isinstance(state.get("events"), list):
            errors.append(f"manifest transition commit {commit_sha} is malformed")
            continue
        if index == 1:
            if state["events"]:
                errors.append("ICM manifest genesis must not contain completed stage events")
            expected_actor = state.get("created_by")
        else:
            current_events = state["events"]
            if len(current_events) != len(previous_events) + 1 or current_events[:-1] != previous_events:
                errors.append(f"manifest commit {commit_sha} does not append exactly one immutable event")
                previous_events = current_events
                continue
            event = current_events[-1]
            expected_actor = event.get("actor_login") if isinstance(event, dict) else None
        identities = {
            str(identity.get("login", "")).lower()
            for key in ("author", "committer")
            if isinstance((identity := commit.get(key)), dict)
        }
        if not isinstance(expected_actor, str) or expected_actor.lower() not in identities:
            errors.append(
                f"manifest transition commit {commit_sha} identity does not match its declared actor"
            )
        previous_events = state["events"]

    return errors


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
    elif base.get("sha") != manifest.get("base_sha"):
        errors.append("pull request base SHA differs from the immutable ICM run base SHA")
    author_login = author.get("login") if isinstance(author, dict) else None
    pr_author = author_login.lower() if isinstance(author_login, str) else ""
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
    if not pr_author:
        errors.append("pull request author identity is unavailable; cannot establish reviewer independence")
    if not commits:
        errors.append("pull request contains no inspectable implementation commits")
    for index, commit in enumerate(commits, start=1):
        for identity_key in ("author", "committer"):
            identity = commit.get(identity_key)
            if not isinstance(identity, dict) or not isinstance(identity.get("login"), str) or not identity["login"]:
                errors.append(
                    f"implementation commit {index} has no resolvable GitHub {identity_key}; cannot prove reviewer independence"
                )
                continue
            contributors.add(identity["login"].lower())

    latest_by_reviewer: dict[str, dict[str, Any]] = {}
    for review in reviews:
        user = review.get("user")
        review_login = user.get("login") if isinstance(user, dict) else None
        login = review_login.lower() if isinstance(review_login, str) else ""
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
        current_pull_request = api_get(
            f"{api_base.rstrip('/')}/repos/{repo}/pulls/{number}", token,
        )
        if not isinstance(current_pull_request, dict):
            raise RuntimeError("GitHub API returned an invalid current pull request")
        current_head = current_pull_request.get("head")
        if not isinstance(current_head, dict) or not isinstance(current_head.get("sha"), str):
            raise RuntimeError("GitHub API did not return the current PR head SHA")
        checkout = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=Path.cwd(),
            check=False, capture_output=True, text=True,
        )
        if checkout.returncode != 0 or checkout.stdout.strip() != current_head["sha"]:
            raise RuntimeError("checked-out PR revision is stale; refusing to evaluate review approval")
        event["pull_request"] = current_pull_request
        reviews = paged_get(api_base, f"repos/{repo}/pulls/{number}/reviews", token)
        commits = paged_get(api_base, f"repos/{repo}/pulls/{number}/commits", token)
        implementation_commits = implementation_commits_only(
            commits, manifest, Path.cwd(),
        )
        actor_errors = validate_stage_actor_commits(commits, manifest, Path.cwd())
        if actor_errors:
            for error in actor_errors:
                print(f"BLOCKED: {error}", file=sys.stderr)
            return 1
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
            event=event, manifest=manifest, reviews=reviews, commits=implementation_commits, permission=permission,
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
