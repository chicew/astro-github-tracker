#!/usr/bin/env python3
"""Additive sync of github_tracker/ to GitHub under `github_tracker/`.

Uses the GitHub Git Data REST API with `base_tree` so sibling directories
(`daily_arxiv/`, `group_tracker/`, `scripts/`) are NEVER modified or deleted.
Excludes personal local-only files (`profile.md`) and automatically updates the
Direction 1 timestamp index inside the repository's root `README.md` in the
same atomic commit.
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
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

TRACKER_DIR = Path(__file__).resolve().parent.parent
DEFAULT_REPO = "chicew/astro-github-tracker"
DEFAULT_BRANCH = "main"
DEFAULT_PREFIX = "github_tracker"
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
    "profile.md",
)
IGNORE_ROOT_FILES = {"README.md"}

WEEKDAYS_ZH = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
VISIBLE_LIMIT = 12
DOMAIN_LABELS = {
    "research_model": "科研模型",
    "systems_framework": "底层框架",
    "科研模型": "科研模型",
    "底层框架": "底层框架",
}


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


def is_ignored_file(name: str, rel_path: str) -> bool:
    if rel_path in IGNORE_ROOT_FILES:
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in IGNORE_FILE_PATTERNS)


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def collect_local_files(root: Path, prefix: str) -> list[dict]:
    files: list[dict] = []
    prefix_clean = prefix.strip("/")
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fname in sorted(filenames):
            full_path = Path(dirpath) / fname
            if not full_path.is_file():
                continue
            rel_path = full_path.relative_to(root).as_posix()
            if is_ignored_file(fname, rel_path):
                continue
            repo_path = f"{prefix_clean}/{rel_path}" if prefix_clean else rel_path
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


def fmt_date_link(date_str: str, rel_url: str) -> str:
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return f"[**`{date_str}`**]({rel_url}) ({WEEKDAYS_ZH[dt.weekday()]})"
    except ValueError:
        return f"[**`{date_str}`**]({rel_url})"


def build_readme_sections(root: Path, prefix: str) -> tuple[str, str]:
    prefix_clean = prefix.strip("/")
    p = f"{prefix_clean}/" if prefix_clean else ""
    reports_dir = root / "reports"
    snapshots_dir = root / "snapshots"
    report_files = sorted(
        (
            f
            for f in reports_dir.glob("20*.md")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.stem)
        ),
        key=lambda f: f.stem,
        reverse=True,
    )

    rows: list[str] = []
    latest_date = "—"
    latest_link = "暂无"
    latest_note = ""

    for idx, rpath in enumerate(report_files):
        date_str = rpath.stem
        snap_path = snapshots_dir / f"{date_str}.json"
        deep_dive_cell = "—"
        if snap_path.is_file():
            try:
                snap = json.loads(snap_path.read_text(encoding="utf-8"))
                dd = snap.get("deep_dive") or {}
                repo_name = (dd.get("repo") or "").strip()
                domain_raw = (dd.get("domain") or "").strip()
                domain_zh = DOMAIN_LABELS.get(domain_raw, domain_raw)
                if repo_name:
                    deep_dive_cell = (
                        f"{domain_zh} · `{repo_name}`" if domain_zh else f"`{repo_name}`"
                    )
            except (json.JSONDecodeError, OSError):
                pass

        report_rel = f"{p}reports/{rpath.name}"
        files_cell = (
            f"[研报]({report_rel}) · [JSON 快照]({p}snapshots/{date_str}.json)"
            if snap_path.is_file()
            else f"[研报]({report_rel})"
        )
        rows.append(
            f"| {fmt_date_link(date_str, report_rel)} | {deep_dive_cell} | {files_cell} |"
        )
        if idx == 0:
            latest_date = f"[`{date_str}`]({report_rel})"
            latest_link = f"[阅读 {date_str} 研报]({report_rel})"
            if deep_dive_cell != "—":
                latest_note = f"（导读：{deep_dive_cell}）"

    latest_row = (
        f"| **① 每日 GitHub & 天文科研前沿** | 每天 `12:00` | {latest_date} | "
        f"{latest_link}{latest_note} | [说明]({p}README.md) · [看板]({p}dashboard/index.html) |"
    )

    if not rows:
        return latest_row, "_暂无归档报告。_"

    header = (
        "| 时间戳（点击直达） | 当日深度源码导读 | 对应文件 |\n"
        "| :--- | :--- | :--- |"
    )
    visible = rows[:VISIBLE_LIMIT]
    hidden = rows[VISIBLE_LIMIT:]
    parts = [header, *visible]
    if hidden:
        parts.append("")
        parts.append(f"<details>\n<summary>展开查看更早归档（共 {len(hidden)} 期）</summary>\n")
        parts.append(header)
        parts.extend(hidden)
        parts.append("\n</details>")
    return latest_row, "\n".join(parts)


def patch_root_readme(
    readme_text: str, latest_row: str, index_block: str
) -> str | None:
    updated = readme_text

    # Patch the Direction 1 row inside LATEST_SUMMARY_START..END
    latest_pat = re.compile(
        r"(<!-- LATEST_SUMMARY_START -->\n)(.*?)(\n<!-- LATEST_SUMMARY_END -->)",
        re.DOTALL,
    )
    m_latest = latest_pat.search(updated)
    if not m_latest:
        return None
    table_lines = m_latest.group(2).splitlines()
    replaced_row = False
    for i, line in enumerate(table_lines):
        if line.startswith("| **①"):
            table_lines[i] = latest_row
            replaced_row = True
            break
    if not replaced_row:
        return None
    updated = (
        updated[: m_latest.start(2)]
        + "\n".join(table_lines)
        + updated[m_latest.end(2) :]
    )

    # Patch INDEX_GITHUB_TRACKER_START..END
    idx_pat = re.compile(
        r"(<!-- INDEX_GITHUB_TRACKER_START -->\n)(.*?)(\n<!-- INDEX_GITHUB_TRACKER_END -->)",
        re.DOTALL,
    )
    if not idx_pat.search(updated):
        return None
    updated = idx_pat.sub(lambda m: f"{m.group(1)}{index_block}{m.group(3)}", updated, count=1)
    return updated


def fetch_remote_readme(
    repo: str, remote_map: dict[str, tuple[str, str]], token: str
) -> str | None:
    entry = remote_map.get("README.md")
    if not entry:
        return None
    blob = api_request("GET", f"/repos/{repo}/git/blobs/{entry[0]}", token)
    raw = base64.b64decode(blob.get("content", ""))
    return raw.decode("utf-8")


def sync_once(
    repo: str,
    branch: str,
    prefix: str,
    message: str,
    token: str,
    dry_run: bool,
) -> int:
    local_files = collect_local_files(TRACKER_DIR, prefix)
    if not local_files:
        print(f"ERROR: No files found under {TRACKER_DIR}.", file=sys.stderr)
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
            remote_map[str(entry["path"])] = (
                str(entry["sha"]),
                str(entry["mode"]),
            )

    # Also refresh root README.md timestamp index in the same atomic commit
    try:
        remote_readme = fetch_remote_readme(repo, remote_map, token)
        if remote_readme is not None:
            latest_row, index_block = build_readme_sections(TRACKER_DIR, prefix)
            patched = patch_root_readme(remote_readme, latest_row, index_block)
            if patched is not None:
                readme_bytes = patched.encode("utf-8")
                local_files.append(
                    {
                        "path": "README.md",
                        "mode": "100644",
                        "sha": git_blob_sha1(readme_bytes),
                        "data": readme_bytes,
                    }
                )
    except (GitHubAPIError, RuntimeError, UnicodeDecodeError) as exc:
        print(f"WARN: skipped root README.md auto-index update: {exc}", file=sys.stderr)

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
            f"No changes to push; {repo}@{branch} ({prefix}/) is already up to date."
        )
        return 0

    if dry_run:
        print(
            f"Dry run for {repo}@{branch} "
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
        f"Synced {repo}@{branch} ({prefix}/) | commit={new_commit_sha} "
        f"(+{added} added, ~{updated} updated)"
    )
    for item in changed_files:
        print(f"  [{item['status']}] {item['path']} ({item['mode']})")
    print(f"Commit URL: https://github.com/{repo}/commit/{new_commit_sha}")
    return 0


def main() -> int:
    now_jst = datetime.now(JST)
    default_msg = (
        f"chore(tracker): sync daily snapshot & report "
        f"{now_jst.strftime('%Y-%m-%d')} (JST)"
    )

    parser = argparse.ArgumentParser(
        description="Additive sync of github_tracker/ to GitHub via the Git Data REST API."
    )
    parser.add_argument("--repo", default=DEFAULT_REPO, help="Target owner/repo.")
    parser.add_argument("--branch", default=DEFAULT_BRANCH, help="Target branch.")
    parser.add_argument("--prefix", default=DEFAULT_PREFIX, help="Target repo prefix.")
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
