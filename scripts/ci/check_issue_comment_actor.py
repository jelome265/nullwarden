#!/usr/bin/env python3
"""Authorize an ICM recheck command from an authenticated repository writer."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")


def api_get(api_base: str, path: str, token: str) -> dict[str, object]:
    request = Request(
        f"{api_base.rstrip('/')}/{path.lstrip('/')}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "nullwarden-icm-recheck-authorizer",
        },
    )
    try:
        with urlopen(request, timeout=15) as response:
            value = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"GitHub API request failed closed: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("GitHub API returned a non-object response")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        actor_login = os.environ.get("GITHUB_ACTOR", "")
        actor_id = os.environ.get("GITHUB_ACTOR_ID", "")
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        api_base = os.environ.get("GITHUB_API_URL", "https://api.github.com")
        if not repo or "/" not in repo or not token:
            raise RuntimeError("repository identity or GitHub API token is unavailable")
        if not LOGIN_RE.fullmatch(actor_login) or not actor_id.isdigit():
            raise RuntimeError("authenticated GitHub actor identity is unavailable")
        event = json.loads(args.event.read_text(encoding="utf-8"))
        if not isinstance(event, dict) or event.get("action") not in ("created", "edited"):
            raise RuntimeError("event is not a supported issue-comment action")
        issue = event.get("issue")
        comment = event.get("comment")
        if not isinstance(issue, dict) or not isinstance(issue.get("pull_request"), dict):
            raise RuntimeError("issue-comment event does not target a pull request")
        if not isinstance(comment, dict) or comment.get("body", "").strip() != "/icm recheck":
            raise RuntimeError("comment must contain exactly /icm recheck")
        comment_user = comment.get("user")
        if not isinstance(comment_user, dict):
            raise RuntimeError("comment actor identity is unavailable")
        if comment_user.get("login", "").lower() != actor_login.lower():
            raise RuntimeError("comment author differs from authenticated workflow actor")
        if str(comment_user.get("id")) != actor_id:
            raise RuntimeError("comment author account ID differs from authenticated workflow actor")

        actor = api_get(api_base, f"users/{actor_login}", token)
        if actor.get("type") != "User" or str(actor.get("id")) != actor_id:
            raise RuntimeError("recheck actor must be a human GitHub User with matching account ID")
        permission = api_get(
            api_base, f"repos/{repo}/collaborators/{actor_login}/permission", token,
        )
        if permission.get("permission") not in ("write", "maintain", "admin"):
            raise RuntimeError("recheck command requires write, maintain or admin repository access")
        print(f"PASS: /icm recheck authorized for {actor_login} on PR #{issue['number']}.")
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, RuntimeError, TypeError, KeyError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
