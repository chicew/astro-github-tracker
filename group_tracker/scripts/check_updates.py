#!/usr/bin/env python3
"""Weekly check helper for tracked GitHub orgs/repos & arXiv groups.

Checks watched GitHub organizations and repositories for:
  - Newly created public repositories (created within --days)
  - New releases published within --days
  - Significant recent pushes within --days

Usage:
    python3 check_updates.py [--days 8]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path("/home/antigravity/group_tracker")
WATCHLIST_PATH = BASE_DIR / "watchlist_groups.json"
JST = timezone(timedelta(hours=9))


def gh_get(path: str, token: str) -> dict | list | None:
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "gw-ai-group-tracker",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError):
        return None


def parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=8)
    args = parser.parse_args()

    cfg = json.loads(WATCHLIST_PATH.read_text(encoding="utf-8"))
    token = os.environ.get("GITHUB_TRACKER_TOKEN", "").strip()
    now_utc = datetime.now(timezone.utc)
    cutoff = now_utc - timedelta(days=args.days)

    new_org_repos: list[dict] = []
    new_releases: list[dict] = []
    active_repos: list[dict] = []

    seen_orgs: set[str] = set()
    seen_repos: set[str] = set()

    for direction in cfg.get("directions", []):
        for group in direction.get("groups", []):
            gid = f"{direction['id']}/{group['id']} {group['name']}"
            for org in group.get("github_orgs", []):
                if org in seen_orgs:
                    continue
                seen_orgs.add(org)
                repos = gh_get(f"/orgs/{org}/repos?sort=created&per_page=10", token)
                if isinstance(repos, list):
                    for r in repos:
                        created = parse_iso(r.get("created_at"))
                        if created and created >= cutoff:
                            new_org_repos.append(
                                {
                                    "group": gid,
                                    "full_name": r.get("full_name"),
                                    "html_url": r.get("html_url"),
                                    "created_at": r.get("created_at"),
                                    "description": r.get("description"),
                                }
                            )

            for slug in group.get("github_repos", []):
                if slug in seen_repos:
                    continue
                seen_repos.add(slug)
                info = gh_get(f"/repos/{slug}", token)
                if isinstance(info, dict):
                    pushed = parse_iso(info.get("pushed_at"))
                    if pushed and pushed >= cutoff:
                        active_repos.append(
                            {
                                "group": gid,
                                "slug": slug,
                                "pushed_at": info.get("pushed_at"),
                                "stars": info.get("stargazers_count"),
                                "html_url": info.get("html_url"),
                            }
                        )
                rels = gh_get(f"/repos/{slug}/releases?per_page=3", token)
                if isinstance(rels, list):
                    for rel in rels:
                        pub = parse_iso(rel.get("published_at"))
                        if pub and pub >= cutoff:
                            new_releases.append(
                                {
                                    "group": gid,
                                    "slug": slug,
                                    "tag": rel.get("tag_name"),
                                    "name": rel.get("name"),
                                    "published_at": rel.get("published_at"),
                                    "html_url": rel.get("html_url"),
                                }
                            )

    report = {
        "checked_at_jst": datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"),
        "window_days": args.days,
        "new_org_repos": new_org_repos,
        "new_releases": new_releases,
        "recently_pushed_repos": active_repos,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
