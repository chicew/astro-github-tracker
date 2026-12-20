#!/usr/bin/env python3
"""Atomically sync github_tracker/ to a GitHub repo via the Git Data REST API.

Reads GITHUB_TRACKER_TOKEN from the environment (designed for proxy-swapped
Network Secrets using Authorization: Bearer). Never prints or persists the token.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

TRACKER_DIR = Path(__file__).resolve().parent.parent
DEFAULT_REPO = "chicew/astro-github-tracker"
DEFAULT_BRANCH = "main"
JST = ZoneInfo("Asia/Tokyo")
API_BASE = "https://api.github.com"

IGNORE_DIRS = {".git", "__pycache__"}
IGNORE_FILE_PATTERNS = (
    "*.pyc",
    "*.pyo",
    ".DS_Store",
    ".env",
    ".env.*",
    "*.tmp",
    "*.swp",
)


class GitHubAPIError(RuntimeError):
    """Raised when a GitHub REST API call fails."""

    def __init__(self, status: int, message: str) -> None:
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
    url = f"{API_BASE}{path}"
    data = (
        json.dumps(payload, ensure_ascii=False).encode("utf-8")
        if payload is not None
        else None
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "astro-github-tracker",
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
    return any(fnmatch.fnmatch(name, pat) for pat in IGNORE_FILE_PATTERNS)


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def collect_local_files(root: Path) -> list[dict]:
    files: list[dict] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fname in sorted(filenames):
            if is_ignored_file(fname):
                continue
            full_path = Path(dirpath) / fname
            if not full_path.is_file():
                continue
            rel_path = full_path.relative_to(root).as_posix()
            data = full_path.read_bytes()
            mode = (
                "100755"
                if full_path.suffix == ".py" and os.access(full_path, os.X_OK)
                else "100644"
            )
            files.append(
                {
                    "path": rel_path,
                    "mode": mode,
                    "sha": git_blob_sha1(data),
                    "data": data,
                }
            )
    files.sort(key=lambda item: item["path"])
    return files


def get_head_sha(repo: str, branch: str, token: str) -> str:
    encoded_branch = urllib.parse.quote(branch, safe="/")
    ref_path = f"/repos/{repo}/git/ref/heads/{encoded_branch}"
    try:
        ref = api_request("GET", ref_path, token)
        return str(ref["object"]["sha"])
    except GitHubAPIError as exc:
        if exc.status not in (404, 409):
            raise
        readme_path = TRACKER_DIR / "README.md"
        bootstrap_bytes = (
            readme_path.read_bytes()
            if readme_path.is_file()
            else f"# {repo}\n".encode("utf-8")
        )
        api_request(
            "PUT",
            f"/repos/{repo}/contents/README.md",
            token,
            payload={
                "message": "chore(tracker): bootstrap repository README",
                "content": base64.b64encode(bootstrap_bytes).decode("ascii"),
                "branch": branch,
            },
        )
        ref = api_request("GET", ref_path, token)
        return str(ref["object"]["sha"])


def main() -> int:
    now_jst = datetime.now(JST)
    default_msg = (
        f"chore(tracker): sync daily snapshot & report "
        f"{now_jst.strftime('%Y-%m-%d')} (JST)"
    )

    parser = argparse.ArgumentParser(
        description="Sync github_tracker/ to GitHub via the Git Data REST API."
    )
    parser.add_argument("--repo", default=DEFAULT_REPO, help="Target owner/repo.")
    parser.add_argument("--branch", default=DEFAULT_BRANCH, help="Target branch.")
    parser.add_argument("--message", default=default_msg, help="Commit message.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show files that would be added or updated without committing.",
    )
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TRACKER_TOKEN", "").strip()
    if not token:
        print(
            "ERROR: GITHUB_TRACKER_TOKEN environment variable is not set.",
            file=sys.stderr,
        )
        return 1

    local_files = collect_local_files(TRACKER_DIR)
    if not local_files:
        print(f"ERROR: No files found under {TRACKER_DIR}.", file=sys.stderr)
        return 1

    try:
        head_sha = get_head_sha(args.repo, args.branch, token)
        commit_obj = api_request(
            "GET", f"/repos/{args.repo}/git/commits/{head_sha}", token
        )
        base_tree_sha = str(commit_obj["tree"]["sha"])
        tree_obj = api_request(
            "GET",
            f"/repos/{args.repo}/git/trees/{base_tree_sha}?recursive=1",
            token,
        )
        remote_map: dict[str, tuple[str, str]] = {}
        for entry in tree_obj.get("tree", []):
            if entry.get("type") == "blob":
                remote_map[str(entry["path"])] = (
                    str(entry["sha"]),
                    str(entry["mode"]),
                )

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
            print(
                f"No changes to push; {args.repo}@{args.branch} is already up to date."
            )
            return 0

        if args.dry_run:
            print(
                f"Dry run for {args.repo}@{args.branch} "
                f"({len(changed_files)} file(s) would change):"
            )
            for item in changed_files:
                print(f"  [{item['status']}] {item['path']} ({item['mode']})")
            return 0

        tree_entries: list[dict] = []
        for item in changed_files:
            b64_content = base64.b64encode(item["data"]).decode("ascii")
            blob = api_request(
                "POST",
                f"/repos/{args.repo}/git/blobs",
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
            f"/repos/{args.repo}/git/trees",
            token,
            payload={"base_tree": base_tree_sha, "tree": tree_entries},
        )
        new_commit = api_request(
            "POST",
            f"/repos/{args.repo}/git/commits",
            token,
            payload={
                "message": args.message,
                "tree": str(new_tree["sha"]),
                "parents": [head_sha],
            },
        )
        new_commit_sha = str(new_commit["sha"])

        encoded_branch = urllib.parse.quote(args.branch, safe="/")
        api_request(
            "PATCH",
            f"/repos/{args.repo}/git/refs/heads/{encoded_branch}",
            token,
            payload={"sha": new_commit_sha, "force": False},
        )

        added = sum(1 for item in changed_files if item["status"] == "add")
        updated = sum(1 for item in changed_files if item["status"] == "update")
        print(
            f"Synced {args.repo}@{args.branch} | commit={new_commit_sha} "
            f"(+{added} added, ~{updated} updated)"
        )
        for item in changed_files:
            print(f"  [{item['status']}] {item['path']} ({item['mode']})")
        print(f"Commit URL: https://github.com/{args.repo}/commit/{new_commit_sha}")
        return 0
    except (GitHubAPIError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
