#!/usr/bin/env python3
"""Backfill a specific arXiv announcement batch from the past week.

Fetches `https://arxiv.org/list/<cat>/pastweek?skip=0&show=1000` across the
configured categories (with >= 3.5s delay between requests per arXiv Terms of
Use), extracts IDs belonging to the target date heading (e.g. `Fri, 25 Dec 2026`),
then retrieves full metadata + abstracts via arXiv Export API in batched requests.

Usage:
    python3 fetch_pastweek_batch.py --target-date 2026-12-25
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_daily_arxiv as fda

BASE_DIR = Path("/home/antigravity/daily_arxiv")
CONFIG_PATH = BASE_DIR / "config.json"
RAW_DIR = BASE_DIR / "data" / "raw_batches"
JST = timezone(timedelta(hours=9))
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

HEADERS = {
    "User-Agent": "TeriDailyArxivTracker/1.0 (https://info.arxiv.org/help/api/index.html)",
}


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def extract_ids_for_date(html: str, date_prefix: str) -> list[str]:
    # Split by <h3> headings; each day starts with <h3>Fri, 25 Dec 2026 (...)</h3>
    parts = re.split(r"(<h3[^>]*>.*?</h3>)", html, flags=re.DOTALL | re.IGNORECASE)
    ids: list[str] = []
    for i in range(1, len(parts), 2):
        heading = re.sub(r"<[^>]+>", "", parts[i]).strip()
        if heading.startswith(date_prefix):
            section = parts[i + 1] if i + 1 < len(parts) else ""
            # Match /abs/2612.xxxxx links (arXiv HTML uses `href ="/abs/..."` with space)
            found = re.findall(r'href\s*=\s*["\']/abs/(\d{4}\.\d{4,5})["\']', section)
            ids.extend(found)
            break
    return ids


def fetch_metadata_batch(arxiv_ids: list[str]) -> list[dict]:
    papers: list[dict] = []
    chunk_size = 50
    for start in range(0, len(arxiv_ids), chunk_size):
        chunk = arxiv_ids[start : start + chunk_size]
        if start > 0:
            time.sleep(3.5)
        params = urllib.parse.urlencode(
            {"id_list": ",".join(chunk), "max_results": len(chunk)}
        )
        url = f"https://export.arxiv.org/api/query?{params}"
        xml_bytes = http_get(url)
        root = ET.fromstring(xml_bytes)
        for entry in root.findall("atom:entry", ATOM_NS):
            raw_id = fda.clean_whitespace(entry.findtext("atom:id", "", ATOM_NS))
            aid = fda.extract_arxiv_id(raw_id, "")
            if not aid:
                continue
            title = fda.clean_whitespace(entry.findtext("atom:title", "", ATOM_NS))
            abstract = fda.clean_whitespace(entry.findtext("atom:summary", "", ATOM_NS))
            authors = ", ".join(
                fda.clean_whitespace(a.findtext("atom:name", "", ATOM_NS))
                for a in entry.findall("atom:author", ATOM_NS)
                if a.findtext("atom:name", "", ATOM_NS)
            )
            cats = [
                c.attrib.get("term", "").strip()
                for c in entry.findall("atom:category", ATOM_NS)
                if c.attrib.get("term", "").strip()
            ]
            published = fda.clean_whitespace(entry.findtext("atom:published", "", ATOM_NS))[:10]
            hints = fda.match_hints(title, abstract, cats)
            papers.append(
                {
                    "arxiv_id": aid,
                    "url": f"https://arxiv.org/abs/{aid}",
                    "title": title,
                    "abstract": abstract,
                    "authors": authors,
                    "categories": cats,
                    "primary_category": cats[0] if cats else "",
                    "announce_type": "new",
                    "submitted_date": published,
                    "rights": "http://arxiv.org/licenses/nonexclusive-distrib/1.0/",
                    "hint_directions": hints,
                }
            )
    return papers


def main() -> int:
    parser = argparse.ArgumentParser(description="Backfill a pastweek arXiv announcement batch.")
    parser.add_argument("--target-date", required=True, help="Target announcement date YYYY-MM-DD.")
    args = parser.parse_args()

    dt = datetime.strptime(args.target_date, "%Y-%m-%d")
    date_prefix = dt.strftime("%a, %d %b %Y").replace(" 0", " ")
    # arXiv headings format day as 2-digit or 1-digit (e.g., "Fri, 25 Dec 2026" or "Mon, 5 Jan 2026")
    # Build both variants for safety
    day_2 = dt.strftime("%a, %d %b %Y")

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    categories = config.get("categories", ["gr-qc", "astro-ph.HE", "astro-ph.GA", "astro-ph.IM", "astro-ph.CO"])

    all_ids: list[str] = []
    seen: set[str] = set()
    per_cat: dict[str, int] = {}

    for idx, cat in enumerate(categories):
        if idx > 0:
            time.sleep(3.5)
        url = f"https://arxiv.org/list/{cat}/pastweek?skip=0&show=1000"
        html = http_get(url).decode("utf-8", errors="ignore")
        ids = extract_ids_for_date(html, day_2) or extract_ids_for_date(html, date_prefix)
        per_cat[cat] = len(ids)
        for aid in ids:
            if aid not in seen:
                seen.add(aid)
                all_ids.append(aid)

    if not all_ids:
        print(
            json.dumps(
                {
                    "status": "no_entries_for_date",
                    "batch_date": args.target_date,
                    "heading_prefix": day_2,
                    "per_category": per_cat,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    time.sleep(3.5)
    papers = fetch_metadata_batch(all_ids)
    for p in papers:
        p["batch_date"] = args.target_date

    candidates = [p for p in papers if p["hint_directions"]]
    other_titles = [
        {"arxiv_id": p["arxiv_id"], "title": p["title"], "categories": p["categories"]}
        for p in papers
        if not p["hint_directions"]
    ]

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    now_jst = datetime.now(JST).isoformat(timespec="seconds")
    raw_out = RAW_DIR / f"{args.target_date}_raw.json"
    cand_out = RAW_DIR / f"{args.target_date}_candidates.json"

    raw_out.write_text(
        json.dumps(
            {
                "batch_date": args.target_date,
                "fetched_at_jst": now_jst,
                "per_category": per_cat,
                "total_new_and_cross": len(papers),
                "papers": papers,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    cand_out.write_text(
        json.dumps(
            {
                "batch_date": args.target_date,
                "fetched_at_jst": now_jst,
                "total_new_and_cross": len(papers),
                "candidate_count": len(candidates),
                "candidates": candidates,
                "other_titles_for_quick_scan": other_titles,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "status": "backfilled",
                "batch_date": args.target_date,
                "per_category": per_cat,
                "total_unique_papers": len(papers),
                "candidate_count": len(candidates),
                "other_titles_count": len(other_titles),
                "candidates_file": str(cand_out),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
