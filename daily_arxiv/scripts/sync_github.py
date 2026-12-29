#!/usr/bin/env python3
"""Additive sync of /home/antigravity/daily_arxiv/ to GitHub under `daily_arxiv/`.

Uses the GitHub Git Data REST API with `base_tree` so sibling directories in
`chicew/astro-github-tracker` (such as `reports/`, `snapshots/`, `scripts/`)
are NEVER modified or deleted. Includes retry on non-fast-forward race (409/422)
in case the sibling 12:00 JST task pushes at the same moment.

Usage:
    python3 sync_github.py [--message "..."] [--dry-run]
"""

from __future__ import annotations

import argparse
import base64
import fnmatch
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE_DIR = Path("/home/antigravity/daily_arxiv")
DEFAULT_REPO = "chicew/astro-github-tracker"
DEFAULT_BRANCH = "main"
DEFAULT_PREFIX = "daily_arxiv"
JST = timezone(timedelta(hours=9))

IGNORE_DIRS = {"__pycache__", ".git", "raw_batches"}
IGNORE_FILES = {"*.pyc", "*.tmp", ".DS_Store", "artifact_data_block.txt"}


class GitHubAPIError(RuntimeError):
    def __init__(self, status: int, message: str):
        super().__init__(f"GitHub API HTTP {status}: {message}")
        self.status = status
        self.message = message


def api_request(
    method: str,
    path: str,
    token: str,
    payload: dict | None = None,
    timeout: int = 30,
) -> dict:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "daily-arxiv-tracker",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        msg = exc.reason or "request failed"
        try:
            parsed = json.loads(body)
            if isinstance(parsed, dict) and parsed.get("message"):
                msg = str(parsed["message"])
        except json.JSONDecodeError:
            if body.strip():
                msg = body.strip()[:200]
        raise GitHubAPIError(exc.code, msg) from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error contacting GitHub API: {exc.reason}") from None


def is_ignored_file(name: str) -> bool:
    return any(fnmatch.fnmatch(name, pat) for pat in IGNORE_FILES)


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def collect_local_files(root: Path, prefix: str) -> list[dict]:
    files: list[dict] = []
    prefix_clean = prefix.strip("/")
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fname in sorted(filenames):
            if is_ignored_file(fname):
                continue
            full_path = Path(dirpath) / fname
            if not full_path.is_file():
                continue
            rel = full_path.relative_to(root).as_posix()
            repo_path = f"{prefix_clean}/{rel}" if prefix_clean else rel
            data = full_path.read_bytes()
            mode = (
                "100755"
                if full_path.suffix == ".py" and os.access(full_path, os.X_OK)
                else "100644"
            )
            files.append(
                {
                    "path": repo_path,
                    "mode": mode,
                    "sha": git_blob_sha1(data),
                    "data": data,
                }
            )
    files.sort(key=lambda item: item["path"])
    return files


def sync_once(
    repo: str,
    branch: str,
    prefix: str,
    message: str,
    token: str,
    dry_run: bool,
) -> int:
    local_files = collect_local_files(BASE_DIR, prefix)
    if not local_files:
        print(f"ERROR: No files found under {BASE_DIR}.", file=sys.stderr)
        return 1

    encoded_branch = urllib.parse.quote(branch, safe="/")
    ref = api_request("GET", f"/repos/{repo}/git/ref/heads/{encoded_branch}", token)
    head_sha = str(ref["object"]["sha"])
    commit_obj = api_request("GET", f"/repos/{repo}/git/commits/{head_sha}", token)
    base_tree_sha = str(commit_obj["tree"]["sha"])
    tree_obj = api_request(
        "GET",
        f"/repos/{repo}/git/trees/{base_tree_sha}?recursive=1",
        token,
    )

    remote_map: dict[str, tuple[str, str]] = {}
    for entry in tree_obj.get("tree", []):
        if entry.get("type") == "blob":
            remote_map[str(entry["path"])] = (str(entry["sha"]), str(entry["mode"]))

    changed_files: list[dict] = []
    for item in local_files:
        remote_entry = remote_map.get(item["path"])
        if remote_entry is None:
            status = "add"
        elif (item["sha"], item["mode"]) != remote_entry:
            status = "update"
        else:
            continue
        changed_files.append({**item, "status": status})

    if not changed_files:
        print(f"No changes to push; {repo}@{branch}:{prefix}/ is already up to date.")
        return 0

    if dry_run:
        print(f"Dry run for {repo}@{branch} ({len(changed_files)} file(s) would change):")
        for item in changed_files:
            print(f"  [{item['status']}] {item['path']} ({item['mode']})")
        return 0

    tree_entries: list[dict] = []
    for item in changed_files:
        b64_content = base64.b64encode(item["data"]).decode("ascii")
        blob = api_request(
            "POST",
            f"/repos/{repo}/git/blobs",
            token,
            payload={"content": b64_content, "encoding": "base64"},
        )
        tree_entries.append(
            {
                "path": item["path"],
                "mode": item["mode"],
                "type": "blob",
                "sha": str(blob["sha"]),
            }
        )

    new_tree = api_request(
        "POST",
        f"/repos/{repo}/git/trees",
        token,
        payload={"base_tree": base_tree_sha, "tree": tree_entries},
    )
    new_commit = api_request(
        "POST",
        f"/repos/{repo}/git/commits",
        token,
        payload={
            "message": message,
            "tree": str(new_tree["sha"]),
            "parents": [head_sha],
        },
    )
    new_commit_sha = str(new_commit["sha"])

    api_request(
        "PATCH",
        f"/repos/{repo}/git/refs/heads/{encoded_branch}",
        token,
        payload={"sha": new_commit_sha, "force": False},
    )

    added = sum(1 for item in changed_files if item["status"] == "add")
    updated = sum(1 for item in changed_files if item["status"] == "update")
    print(
        f"Synced {repo}@{branch} | commit={new_commit_sha} "
        f"(+{added} added, ~{updated} updated)"
    )
    for item in changed_files:
        print(f"  [{item['status']}] {item['path']} ({item['mode']})")
    print(f"Commit URL: https://github.com/{repo}/commit/{new_commit_sha}")
    return 0


def main() -> int:
    now_jst = datetime.now(JST)
    default_msg = f"chore(daily-arxiv): sync curated batch {now_jst.strftime('%Y-%m-%d')} (JST)"

    parser = argparse.ArgumentParser(description="Sync daily_arxiv/ to GitHub.")
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--message", default=default_msg)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TRACKER_TOKEN", "").strip()
    if not token:
        print("ERROR: GITHUB_TRACKER_TOKEN environment variable is not set.", file=sys.stderr)
        return 1

    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            return sync_once(
                args.repo,
                args.branch,
                args.prefix,
                args.message,
                token,
                args.dry_run,
            )
        except GitHubAPIError as exc:
            if exc.status in (409, 422) and attempt < max_attempts:
                time.sleep(2 * attempt)
                continue
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
