#!/usr/bin/env python3
"""Additive sync of group_tracker/ to GitHub under `group_tracker/`.

Uses the GitHub Git Data REST API with `base_tree` so sibling directories in
`chicew/astro-github-tracker` (`github_tracker/`, `daily_arxiv/`, `scripts/`)
are NEVER modified or deleted. Automatically refreshes the Direction 3
timestamp index inside root `README.md` in the same atomic commit and retries
on 409/422 race conditions.

Usage:
    python3 sync_github.py [--message "..."] [--dry-run]
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timedelta, timezone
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

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_REPO = "chicew/astro-github-tracker"
DEFAULT_BRANCH = "main"
DEFAULT_PREFIX = "group_tracker"
JST = timezone(timedelta(hours=9))

IGNORE_DIRS = {"__pycache__", ".git", "tmp"}
IGNORE_FILES = {"*.pyc", "*.tmp", ".DS_Store"}

WEEKDAYS_ZH = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
VISIBLE_LIMIT = 12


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
        "User-Agent": "gw-ai-group-tracker",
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
            remote_path = f"{prefix_clean}/{rel}" if prefix_clean else rel
            data = full_path.read_bytes()
            mode = (
                "100755"
                if full_path.suffix == ".py" and os.access(full_path, os.X_OK)
                else "100644"
            )
            files.append(
                {
                    "path": remote_path,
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
    updates_dir = root / "updates"
    main_doc = root / "gw_ai_group_tracker.md"

    entries: list[dict[str, str]] = []
    seen_dates: set[str] = set()

    if updates_dir.is_dir():
        for upath in sorted(
            (
                f
                for f in updates_dir.glob("20*.md")
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.stem)
            ),
            key=lambda f: f.stem,
            reverse=True,
        ):
            date_str = upath.stem
            seen_dates.add(date_str)
            note = "每周增量更新"
            try:
                first_line = next(
                    (
                        l.strip()
                        for l in upath.read_text(encoding="utf-8").splitlines()
                        if l.strip()
                    ),
                    "",
                )
                m = re.search(r"\(\+\d+[^)]*\)|（\+\d+[^）]*）", first_line)
                if m:
                    note = f"每周增量更新 {m.group(0)}"
            except OSError:
                pass
            primary_rel = f"{p}updates/{upath.name}"
            entries.append(
                {
                    "date": date_str,
                    "primary_rel": primary_rel,
                    "kind": note,
                    "link": (
                        f"[独立周报]({primary_rel}) · "
                        f"[主汇总锚点]({p}gw_ai_group_tracker.md#{date_str})"
                    ),
                    "latest_link": f"[查看 {date_str} 周报]({primary_rel})",
                    "desc": "四大研究方向大组与作者本周新增论文 / 新开源仓库",
                }
            )

    if main_doc.is_file():
        text = main_doc.read_text(encoding="utf-8")
        for m in re.finditer(
            r"^\|\s*`(\d{4}-\d{2}-\d{2})`\s*\|\s*([^|]+?)\s*\|", text, re.MULTILINE
        ):
            date_str = m.group(1).strip()
            kind = m.group(2).strip()
            if date_str in seen_dates:
                continue
            seen_dates.add(date_str)
            is_baseline = "基础" in kind or "基线" in kind
            primary_rel = f"{p}gw_ai_group_tracker.md#{date_str}"
            entries.append(
                {
                    "date": date_str,
                    "primary_rel": primary_rel,
                    "kind": kind,
                    "link": f"[主汇总 #{date_str}]({primary_rel})",
                    "latest_link": f"[查看 {date_str} {kind}]({primary_rel})",
                    "desc": (
                        "地面引力波 AI / 空间引力波 AI / 电磁对应体 / ZTF-LSST 光变与 AGN 四大方向核心大组基线"
                        if is_baseline
                        else "四大研究方向大组增量归档"
                    ),
                }
            )

    entries.sort(key=lambda item: item["date"], reverse=True)

    rows = [
        f"| {fmt_date_link(e['date'], e['primary_rel'])} | {e['kind']} | {e['desc']} | {e['link']} |"
        for e in entries
    ]

    if entries:
        latest = entries[0]
        latest_date = f"[`{latest['date']}`]({latest['primary_rel']})"
        latest_link = latest["latest_link"]
    else:
        latest_date = "—"
        latest_link = f"[查看主汇总]({p}gw_ai_group_tracker.md)"

    latest_row = (
        f"| **③ 每周研究大组与作者追踪** | 每周六 `13:00` | {latest_date} | "
        f"{latest_link} | [说明]({p}README.md) · [主文档]({p}gw_ai_group_tracker.md) |"
    )

    if not rows:
        return latest_row, "_暂无归档记录。_"

    header = (
        "| 时间戳（点击直达） | 类型 | 覆盖内容 | 对应文件 |\n"
        "| :--- | :--- | :--- | :--- |"
    )
    visible = rows[:VISIBLE_LIMIT]
    hidden = rows[VISIBLE_LIMIT:]
    parts = [header, *visible]
    if hidden:
        parts.append("")
        parts.append(f"<details>\n<summary>展开查看更早周报（共 {len(hidden)} 期）</summary>\n")
        parts.append(header)
        parts.extend(hidden)
        parts.append("\n</details>")
    return latest_row, "\n".join(parts)


def patch_root_readme(
    readme_text: str, latest_row: str, index_block: str
) -> str | None:
    updated = readme_text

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
        if line.startswith("| **③"):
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

    idx_pat = re.compile(
        r"(<!-- INDEX_GROUP_TRACKER_START -->\n)(.*?)(\n<!-- INDEX_GROUP_TRACKER_END -->)",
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


def push_once(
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
        "GET", f"/repos/{repo}/git/trees/{base_tree_sha}?recursive=1", token
    )

    remote_map: dict[str, tuple[str, str]] = {}
    for entry in tree_obj.get("tree", []):
        if entry.get("type") == "blob":
            remote_map[str(entry["path"])] = (str(entry["sha"]), str(entry["mode"]))

    try:
        remote_readme = fetch_remote_readme(repo, remote_map, token)
        if remote_readme is not None:
            latest_row, index_block = build_readme_sections(BASE_DIR, prefix)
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
        print(f"No changes to push; {repo}@{branch} ({prefix}/) is already up to date.")
        return 0

    if dry_run:
        print(f"Dry run for {repo}@{branch} ({len(changed_files)} file(s)):")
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
        print(f"  [{item['status']}] {item['path']}")
    print(f"Commit URL: https://github.com/{repo}/commit/{new_commit_sha}")
    return 0


def main() -> int:
    now_jst = datetime.now(JST)
    default_msg = (
        f"chore(group-tracker): sync weekly landscape {now_jst.strftime('%Y-%m-%d')} (JST)"
    )
    parser = argparse.ArgumentParser(
        description="Additive sync of group_tracker/ to GitHub."
    )
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--message", default=default_msg)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TRACKER_TOKEN", "").strip()
    if not token:
        print("ERROR: GITHUB_TRACKER_TOKEN is not set.", file=sys.stderr)
        return 1

    for attempt in range(1, 4):
        try:
            return push_once(
                args.repo, args.branch, args.prefix, args.message, token, args.dry_run
            )
        except GitHubAPIError as exc:
            if exc.status in (409, 422) and attempt < 3:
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
