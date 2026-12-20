#!/usr/bin/env python3
"""Fetch daily GitHub & arXiv snapshots for github_tracker without api.github.com.

Uses GitHub HTML pages, Atom feeds (releases.atom / commits.atom), the arXiv
Export API, and GitHub Trending HTML to avoid unauthenticated REST API rate limits.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import html as html_lib
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

TRACKER_DIR = Path(__file__).resolve().parent.parent
WATCHLIST_PATH = TRACKER_DIR / "watchlist.json"
SNAPSHOTS_DIR = TRACKER_DIR / "snapshots"
JST = ZoneInfo("Asia/Tokyo")

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}
ARXIV_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}

ORG_NAV_EXCLUDES = {
    "repositories",
    "people",
    "teams",
    "projects",
    "packages",
    "settings",
    "sponsors",
    "stargazers",
    "followers",
    "following",
    "new",
    "invite",
    "discussions",
    "security",
    "insights",
}

CODE_LINK_RE = re.compile(
    r"https?://(?:github\.com|gitlab\.com|huggingface\.co)/[^\s)<>\"']+"
)


def fetch_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def strip_tags(raw: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html_lib.unescape(cleaned)).strip()


def clean_url_match(url: str) -> str:
    return url.rstrip(".,;:]}\"'")


def extract_repo_stats(page_html: str) -> dict:
    def parse_int(pattern: str) -> int | None:
        m = re.search(pattern, page_html)
        return int(m.group(1)) if m else None

    stars = parse_int(r'"stargazerCount"\s*:\s*(\d+)')
    forks = parse_int(r'"forksCount"\s*:\s*(\d+)')
    watchers = parse_int(r'"watcherCount"\s*:\s*(\d+)')

    desc_match = re.search(
        r'<meta\s+name="description"\s+content="([^"]+)"', page_html
    )
    description = html_lib.unescape(desc_match.group(1)).strip() if desc_match else None

    return {
        "stars": stars,
        "forks": forks,
        "watchers": watchers,
        "description": description,
    }


def parse_releases_atom(atom_xml: str) -> dict | None:
    root = ET.fromstring(atom_xml)
    entry = root.find("atom:entry", ATOM_NS)
    if entry is None:
        return None
    title_el = entry.find("atom:title", ATOM_NS)
    updated_el = entry.find("atom:updated", ATOM_NS)
    link_el = entry.find("atom:link", ATOM_NS)
    return {
        "tag": title_el.text.strip() if title_el is not None and title_el.text else None,
        "published_at": (
            updated_el.text.strip()
            if updated_el is not None and updated_el.text
            else None
        ),
        "url": link_el.attrib.get("href") if link_el is not None else None,
    }


def parse_commits_atom(atom_xml: str, limit: int = 5) -> list[dict]:
    root = ET.fromstring(atom_xml)
    commits: list[dict] = []
    for entry in root.findall("atom:entry", ATOM_NS)[:limit]:
        title_el = entry.find("atom:title", ATOM_NS)
        updated_el = entry.find("atom:updated", ATOM_NS)
        author_el = entry.find("atom:author/atom:name", ATOM_NS)
        link_el = entry.find("atom:link", ATOM_NS)
        title = (
            re.sub(r"\s+", " ", title_el.text).strip()
            if title_el is not None and title_el.text
            else ""
        )
        commits.append(
            {
                "title": title,
                "updated_at": (
                    updated_el.text.strip()
                    if updated_el is not None and updated_el.text
                    else None
                ),
                "author": (
                    author_el.text.strip()
                    if author_el is not None and author_el.text
                    else None
                ),
                "url": link_el.attrib.get("href") if link_el is not None else None,
            }
        )
    return commits


def fetch_single_repo(item: dict) -> dict:
    slug = item["slug"]
    result = {
        "id": item["id"],
        "name": item["name"],
        "slug": slug,
        "url": f"https://github.com/{slug}",
        "category": item["category"],
        "tags": item.get("tags", []),
        "notes": item.get("notes", ""),
        "stars": None,
        "forks": None,
        "watchers": None,
        "description": None,
        "latest_release": None,
        "latest_commit": None,
        "recent_commits": [],
        "fetch_error": None,
        "feed_errors": {},
    }
    try:
        page_html = fetch_text(f"https://github.com/{slug}")
        stats = extract_repo_stats(page_html)
        result.update(stats)
    except Exception as exc:  # noqa: BLE001
        result["fetch_error"] = f"repo_page: {exc}"
        return result

    try:
        releases_xml = fetch_text(f"https://github.com/{slug}/releases.atom")
        result["latest_release"] = parse_releases_atom(releases_xml)
    except Exception as exc:  # noqa: BLE001
        result["feed_errors"]["releases"] = str(exc)

    try:
        commits_xml = fetch_text(f"https://github.com/{slug}/commits.atom")
        commits = parse_commits_atom(commits_xml, limit=5)
        result["recent_commits"] = commits
        result["latest_commit"] = commits[0] if commits else None
    except Exception as exc:  # noqa: BLE001
        result["feed_errors"]["commits"] = str(exc)

    if not result["feed_errors"]:
        del result["feed_errors"]

    return result


def fetch_org_repos(org: str) -> list[str]:
    org_html = fetch_text(f"https://github.com/orgs/{org}/repositories")
    pattern = re.compile(rf'href="/({re.escape(org)}/([A-Za-z0-9._-]+))"')
    found: set[str] = set()
    for match in pattern.finditer(org_html):
        full_slug = match.group(1)
        repo_name = match.group(2)
        if repo_name.lower() in ORG_NAV_EXCLUDES:
            continue
        found.add(full_slug)
    return sorted(found)


def fetch_arxiv_metadata(arxiv_ids: list[str]) -> dict[str, dict]:
    if not arxiv_ids:
        return {}
    url = f"https://export.arxiv.org/api/query?id_list={','.join(arxiv_ids)}"
    xml_text = fetch_text(url, timeout=25)
    root = ET.fromstring(xml_text)
    parsed: dict[str, dict] = {}
    for entry in root.findall("atom:entry", ARXIV_NS):
        id_el = entry.find("atom:id", ARXIV_NS)
        if id_el is None or not id_el.text:
            continue
        raw_id = id_el.text.strip().rsplit("/", 1)[-1]
        base_id = re.sub(r"v\d+$", "", raw_id)
        title_el = entry.find("atom:title", ARXIV_NS)
        published_el = entry.find("atom:published", ARXIV_NS)
        updated_el = entry.find("atom:updated", ARXIV_NS)
        summary_el = entry.find("atom:summary", ARXIV_NS)
        comment_el = entry.find("arxiv:comment", ARXIV_NS)

        summary = (
            re.sub(r"\s+", " ", summary_el.text).strip()
            if summary_el is not None and summary_el.text
            else ""
        )
        comment = (
            re.sub(r"\s+", " ", comment_el.text).strip()
            if comment_el is not None and comment_el.text
            else ""
        )
        links = sorted(
            {
                clean_url_match(m.group(0))
                for m in CODE_LINK_RE.finditer(f"{summary}\n{comment}")
            }
        )
        parsed[base_id] = {
            "versioned_id": raw_id,
            "title": (
                re.sub(r"\s+", " ", title_el.text).strip()
                if title_el is not None and title_el.text
                else None
            ),
            "published_at": (
                published_el.text.strip()
                if published_el is not None and published_el.text
                else None
            ),
            "updated_at": (
                updated_el.text.strip()
                if updated_el is not None and updated_el.text
                else None
            ),
            "comment": comment or None,
            "summary": summary,
            "detected_github_links": links,
        }
    return parsed


def fetch_papers(paper_watches: list[dict]) -> list[dict]:
    arxiv_ids = [p["arxiv_id"] for p in paper_watches if p.get("arxiv_id")]
    arxiv_data: dict[str, dict] = {}
    arxiv_error: str | None = None
    try:
        arxiv_data = fetch_arxiv_metadata(arxiv_ids)
    except Exception as exc:  # noqa: BLE001
        arxiv_error = str(exc)

    org_cache: dict[str, tuple[list[str], str | None]] = {}
    papers: list[dict] = []
    for item in paper_watches:
        arxiv_id = item["arxiv_id"]
        meta = arxiv_data.get(arxiv_id, {})
        record = {
            "id": item["id"],
            "name": item["name"],
            "arxiv_id": arxiv_id,
            "arxiv_url": f"https://arxiv.org/abs/{arxiv_id}",
            "category": item.get("category"),
            "related_repo": item.get("related_repo"),
            "watch_org": item.get("watch_org"),
            "code_status": item.get("code_status"),
            "notes": item.get("notes", ""),
            "versioned_id": meta.get("versioned_id"),
            "title": meta.get("title"),
            "published_at": meta.get("published_at"),
            "updated_at": meta.get("updated_at"),
            "comment": meta.get("comment"),
            "summary": meta.get("summary"),
            "detected_github_links": meta.get("detected_github_links", []),
            "org_repos": [],
            "fetch_error": None,
        }
        errors: list[str] = []
        if arxiv_error:
            errors.append(f"arxiv: {arxiv_error}")
        elif not meta:
            errors.append(f"arxiv: missing entry for {arxiv_id}")

        watch_org = item.get("watch_org")
        if watch_org:
            if watch_org not in org_cache:
                try:
                    org_cache[watch_org] = (fetch_org_repos(watch_org), None)
                except Exception as exc:  # noqa: BLE001
                    org_cache[watch_org] = ([], str(exc))
            org_repos, org_err = org_cache[watch_org]
            record["org_repos"] = org_repos
            if org_err:
                errors.append(f"org_{watch_org}: {org_err}")

        if errors:
            record["fetch_error"] = "; ".join(errors)
        papers.append(record)
    return papers


def parse_trending_html(page_html: str, limit: int = 10) -> list[dict]:
    articles = re.findall(
        r'<article\s+class="Box-row">(.*?)</article>', page_html, flags=re.S
    )
    items: list[dict] = []
    for block in articles[:limit]:
        h2_match = re.search(
            r"<h2[^>]*>.*?<a[^>]*href=\"/([^\"/?#]+/[^\"/?#]+)\"",
            block,
            flags=re.S,
        )
        if not h2_match:
            continue
        slug = h2_match.group(1).strip()

        desc_match = re.search(r"<p[^>]*>(.*?)</p>", block, flags=re.S)
        description = strip_tags(desc_match.group(1)) if desc_match else None

        lang_match = re.search(
            r'itemprop="programmingLanguage"[^>]*>(.*?)</span>', block, flags=re.S
        )
        language = strip_tags(lang_match.group(1)) if lang_match else None

        today_match = re.search(r"([\d,]+\s+stars?\s+today)", block, flags=re.I)
        stars_today = (
            re.sub(r"\s+", " ", today_match.group(1)).strip() if today_match else None
        )

        items.append(
            {
                "slug": slug,
                "url": f"https://github.com/{slug}",
                "language": language,
                "stars_today": stars_today,
                "description": description,
            }
        )
    return items


def fetch_trending() -> dict:
    urls = {
        "overall_daily": "https://github.com/trending?since=daily",
        "rust_daily": "https://github.com/trending/rust?since=daily",
        "python_daily": "https://github.com/trending/python?since=daily",
    }
    trending: dict[str, list[dict] | dict] = {}
    for key, url in urls.items():
        try:
            page_html = fetch_text(url, timeout=20)
            trending[key] = parse_trending_html(page_html, limit=10)
        except Exception as exc:  # noqa: BLE001
            trending[key] = {"error": str(exc), "items": []}
    return trending


def find_previous_snapshot(target_date: str) -> tuple[str | None, dict | None]:
    if not SNAPSHOTS_DIR.exists():
        return None, None
    candidates: list[tuple[str, Path]] = []
    for path in SNAPSHOTS_DIR.glob("*.json"):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", path.stem) and path.stem < target_date:
            candidates.append((path.stem, path))
    if not candidates:
        return None, None
    candidates.sort(key=lambda item: item[0], reverse=True)
    prev_date, prev_path = candidates[0]
    with prev_path.open("r", encoding="utf-8") as fh:
        return prev_date, json.load(fh)


def compute_diffs(
    repos: list[dict], papers: list[dict], prev_snapshot: dict | None
) -> None:
    if not prev_snapshot:
        return

    prev_repos = {r["slug"]: r for r in prev_snapshot.get("repos", [])}
    for repo in repos:
        prev = prev_repos.get(repo["slug"])
        if not prev:
            repo["diff"] = {"is_new_in_watchlist": True}
            continue

        stars_delta = (
            repo["stars"] - prev["stars"]
            if isinstance(repo.get("stars"), int) and isinstance(prev.get("stars"), int)
            else None
        )
        forks_delta = (
            repo["forks"] - prev["forks"]
            if isinstance(repo.get("forks"), int) and isinstance(prev.get("forks"), int)
            else None
        )

        cur_rel_tag = (repo.get("latest_release") or {}).get("tag")
        prev_rel_tag = (prev.get("latest_release") or {}).get("tag")
        release_changed = cur_rel_tag != prev_rel_tag

        prev_commit_time = (prev.get("latest_commit") or {}).get("updated_at")
        new_commits: list[dict] = []
        if prev_commit_time:
            for c in repo.get("recent_commits", []):
                if c.get("updated_at") and c["updated_at"] > prev_commit_time:
                    new_commits.append(c)

        repo["diff"] = {
            "stars_delta": stars_delta,
            "forks_delta": forks_delta,
            "release_changed": release_changed,
            "previous_release_tag": prev_rel_tag,
            "new_commits": new_commits,
        }

    prev_papers = {p["id"]: p for p in prev_snapshot.get("papers", [])}
    for paper in papers:
        prev = prev_papers.get(paper["id"])
        if not prev:
            paper["diff"] = {"is_new_in_watchlist": True}
            continue

        cur_links = set(paper.get("detected_github_links", []))
        prev_links = set(prev.get("detected_github_links", []))
        cur_org = set(paper.get("org_repos", []))
        prev_org = set(prev.get("org_repos", []))

        paper["diff"] = {
            "arxiv_updated": (
                paper.get("updated_at") is not None
                and paper.get("updated_at") != prev.get("updated_at")
            ),
            "previous_updated_at": prev.get("updated_at"),
            "new_github_links": sorted(cur_links - prev_links),
            "new_org_repos": sorted(cur_org - prev_org),
        }


def print_summary(snapshot: dict) -> None:
    print(
        f"Snapshot date (JST): {snapshot['date_jst']} | "
        f"baseline={snapshot['is_baseline']} | "
        f"previous={snapshot['previous_snapshot_date']}"
    )
    print("-" * 92)
    print(f"{'REPO SLUG':<36} {'STARS':>7} {'FORKS':>6} {'RELEASE':<14} {'LATEST COMMIT':<12} {'ERR'}")
    print("-" * 92)
    for r in snapshot["repos"]:
        rel = (r.get("latest_release") or {}).get("tag") or "-"
        cmt = ((r.get("latest_commit") or {}).get("updated_at") or "-")[:10]
        stars = str(r["stars"]) if r["stars"] is not None else "ERR"
        forks = str(r["forks"]) if r["forks"] is not None else "-"
        err = r.get("fetch_error") or ""
        if len(rel) > 13:
            rel = rel[:12] + "…"
        print(f"{r['slug']:<36} {stars:>7} {forks:>6} {rel:<14} {cmt:<12} {err}")

    print("-" * 92)
    print("PAPER WATCHES:")
    for p in snapshot["papers"]:
        upd = (p.get("updated_at") or "-")[:10]
        org_cnt = len(p.get("org_repos", []))
        link_cnt = len(p.get("detected_github_links", []))
        err = p.get("fetch_error") or "ok"
        print(
            f"  - {p['name']} (arXiv:{p['arxiv_id']}, updated={upd}, "
            f"links={link_cnt}, org_repos={org_cnt}, status={err})"
        )

    trending = snapshot.get("trending") or {}
    if trending:
        print("TRENDING COUNTS:")
        for key, val in trending.items():
            if isinstance(val, list):
                print(f"  - {key}: {len(val)} items")
            else:
                print(f"  - {key}: ERROR ({val.get('error')})")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Capture daily GitHub & arXiv snapshot for github_tracker."
    )
    parser.add_argument(
        "--date",
        help="Target snapshot date in YYYY-MM-DD (JST). Defaults to today in Asia/Tokyo.",
    )
    parser.add_argument(
        "--baseline",
        action="store_true",
        help="Mark this snapshot as the initial baseline (is_baseline: true).",
    )
    parser.add_argument(
        "--skip-trending",
        action="store_true",
        help="Skip fetching GitHub Trending HTML pages.",
    )
    args = parser.parse_args()

    now_jst = datetime.now(JST)
    target_date = args.date or now_jst.strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", target_date):
        print(f"Invalid --date format: {target_date}", file=sys.stderr)
        return 2

    with WATCHLIST_PATH.open("r", encoding="utf-8") as fh:
        watchlist = json.load(fh)

    repo_items = watchlist.get("repos", [])
    paper_items = watchlist.get("paper_watches", [])

    repos_by_slug: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        future_map = {
            pool.submit(fetch_single_repo, item): item["slug"] for item in repo_items
        }
        for future in as_completed(future_map):
            slug = future_map[future]
            try:
                repos_by_slug[slug] = future.result()
            except Exception as exc:  # noqa: BLE001
                repos_by_slug[slug] = {
                    "slug": slug,
                    "fetch_error": f"worker_error: {exc}",
                }

    # Preserve watchlist ordering
    repos = [repos_by_slug[item["slug"]] for item in repo_items]
    papers = fetch_papers(paper_items)
    trending = {} if args.skip_trending else fetch_trending()

    prev_date, prev_snapshot = find_previous_snapshot(target_date)
    compute_diffs(repos, papers, prev_snapshot)

    snapshot = {
        "schema_version": 1,
        "date_jst": target_date,
        "captured_at_jst": now_jst.isoformat(timespec="seconds"),
        "is_baseline": bool(args.baseline),
        "previous_snapshot_date": prev_date,
        "previous_deep_dive": (
            prev_snapshot.get("deep_dive") if prev_snapshot else None
        ),
        "deep_dive": {
            "domain": None,
            "repo": None,
            "files": [],
        },
        "discoveries": [],
        "repos": repos,
        "papers": papers,
        "trending": trending,
    }

    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = SNAPSHOTS_DIR / f"{target_date}.json"
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(snapshot, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print_summary(snapshot)
    print(f"Saved snapshot -> {out_path}")

    repo_errors = [r["slug"] for r in repos if r.get("fetch_error")]
    paper_errors = [p["id"] for p in papers if p.get("fetch_error")]
    if repo_errors or paper_errors:
        print(
            f"WARNING: errors encountered (repos={repo_errors}, papers={paper_errors})",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
