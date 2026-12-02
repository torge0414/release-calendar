"""Verify the Pages build and the live calendar JSON for a specific commit."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "torge0414/release-calendar"
SITE = "https://torge0414.github.io/release-calendar"
FILES = ("releases.json", "movies.json")


class LiveVerificationError(RuntimeError):
    pass


def fetch_json(url: str):
    if url.startswith("https://api.github.com/"):
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token and shutil.which("gh"):
            path = url.removeprefix("https://api.github.com/")
            return json.loads(subprocess.check_output(["gh", "api", path], text=True))
    else:
        token = None
    request = Request(url, headers={
        "User-Agent": "release-calendar-verifier",
        "Accept": "application/json",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def built_for_commit(builds: list[dict], commit: str) -> dict | None:
    return next(
        (build for build in builds if build.get("commit") == commit and build.get("status") == "built"),
        None,
    )


def wait_for_pages(commit: str, timeout: int, poll: int, fetcher=fetch_json) -> dict:
    deadline = time.monotonic() + timeout
    url = f"https://api.github.com/repos/{REPOSITORY}/pages/builds?per_page=30"
    while True:
        builds = fetcher(url)
        if not isinstance(builds, list):
            raise LiveVerificationError("Pages builds response must be a list")
        built = built_for_commit(builds, commit)
        if built:
            return built
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise LiveVerificationError(f"Pages build did not succeed for {commit} within {timeout}s")
        time.sleep(min(poll, remaining))


def assert_live_matches(root: Path, commit: str, fetcher=fetch_json) -> list[str]:
    matched = []
    for name in FILES:
        live = fetcher(f"{SITE}/{name}?verify={commit}")
        local = json.loads((root / name).read_text(encoding="utf-8"))
        if live != local:
            raise LiveVerificationError(f"live {name} does not match {commit}; resync and verify again")
        matched.append(name)
    return matched


def verify(root: Path, commit: str, timeout: int, poll: int, fetcher=fetch_json) -> dict:
    build = wait_for_pages(commit, timeout, poll, fetcher)
    matched = assert_live_matches(root, commit, fetcher)
    return {
        "commit": commit,
        "pages": build["status"],
        "pages_updated_at": build.get("updated_at"),
        "matched": matched,
        "verified_at": datetime.now(timezone.utc).isoformat(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--commit", help="full 40-character commit SHA; defaults to local HEAD")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--poll", type=int, default=15)
    args = parser.parse_args()
    commit = args.commit or subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=args.root, text=True
    ).strip()
    if len(commit) != 40 or any(char not in "0123456789abcdef" for char in commit):
        parser.error("--commit must be a full lowercase SHA-1 hash")
    try:
        result = verify(args.root.resolve(), commit, args.timeout, args.poll)
    except (LiveVerificationError, HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Live verification failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
