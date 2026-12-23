#!/usr/bin/env python3
"""Resolve live pull-request metadata for a trusted ICM integration workflow."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr-number", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        if not re.fullmatch(r"[1-9][0-9]{0,8}", str(args.pr_number)):
            raise RuntimeError("pull request number is invalid")
        repo = os.environ.get("REPOSITORY") or os.environ.get("GITHUB_REPOSITORY", "")
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        api_base = os.environ.get("GH_API") or os.environ.get(
            "GITHUB_API_URL", "https://api.github.com"
        )
        if not repo or not token:
            raise RuntimeError("repository identity or GitHub token is unavailable")
        request = Request(
            f"{api_base.rstrip('/')}/repos/{repo}/pulls/{args.pr_number}",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "nullwarden-icm-trusted-workflow",
            },
        )
        with urlopen(request, timeout=15) as response:
            pull = json.loads(response.read().decode("utf-8"))
        if not isinstance(pull, dict) or pull.get("state") != "open":
            raise RuntimeError("pull request is unavailable or not open")
        base = pull.get("base")
        head = pull.get("head")
        head_repo = head.get("repo") if isinstance(head, dict) else None
        if not isinstance(base, dict) or base.get("ref") != "main":
            raise RuntimeError("ICM integration accepts only pull requests targeting main")
        if not isinstance(head_repo, dict) or head_repo.get("full_name") != repo:
            raise RuntimeError("trusted ICM currently requires a same-repository pull request")
        values = {
            "number": pull.get("number"),
            "base_sha": base.get("sha"),
            "head_sha": head.get("sha") if isinstance(head, dict) else None,
        }
        if not isinstance(values["base_sha"], str) or not re.fullmatch(
            r"[0-9a-f]{40}", values["base_sha"]
        ):
            raise RuntimeError("pull request base SHA is malformed")
        if not isinstance(values["head_sha"], str) or not re.fullmatch(
            r"[0-9a-f]{40}", values["head_sha"]
        ):
            raise RuntimeError("pull request head SHA is malformed")
        with open(args.output, "a", encoding="utf-8") as output:
            for key, value in values.items():
                output.write(f"{key}={value}\n")
        return 0
    except (OSError, UnicodeError, HTTPError, URLError, json.JSONDecodeError, RuntimeError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
