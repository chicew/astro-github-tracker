#!/usr/bin/env python3
"""Fetch the latest daily arXiv announcement batch via official arXiv RSS.

Respects arXiv Terms of Use (single RSS request, polite User-Agent, >=3s delay
if fallback/detail calls are ever needed). Only ingests `new` and `cross`
announcement types (excluding pure `replace` / `replace-cross`).

Usage:
    python3 fetch_daily_arxiv.py [--force]
"""

from __future__ import annotations

import argparse
import email.utils
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE_DIR = Path("/home/antigravity/daily_arxiv")
CONFIG_PATH = BASE_DIR / "config.json"
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw_batches"
STATE_PATH = DATA_DIR / "state.json"

JST = timezone(timedelta(hours=9))
NS = {
    "arxiv": "http://arxiv.org/schemas/atom",
    "dc": "http://purl.org/dc/elements/1.1/",
}

# Broad, high-recall keyword patterns for pre-filtering candidates across A, B, C.
# The AI agent reviews ALL candidate abstracts (plus optionally remaining titles)
# for high-precision classification and rating.
KEYWORD_GROUPS = {
    "A": [
        r"\bgravitation(?:al)?[- ]wave",
        r"\bligo\b",
        r"\bvirgo\b",
        r"\bkagra\b",
        r"\blvk\b",
        r"\bgwosc\b",
        r"\bgwtc\b",
        r"\bbinary black hole",
        r"\bbbh\b",
        r"\bcompact binary",
        r"\bcbc\b",
        r"\binspiral\b",
        r"\bringdown\b",
        r"\bquasinormal mode",
        r"\bwaveform",
        r"\bpower spectral density\b",
        r"\bpsd\b",
        r"\bwhiten(?:ing|ed)\b",
        r"\bglitch(?:es)?\b",
        r"\bparameter estimation\b",
        r"\bmatched filter",
        r"\btests? of (?:general relativity|gr|gravity)\b",
        r"\bmodified gravity\b",
        r"\bgw\d{6}",
        r"\blisa\b",
        r"\beinstein telescope\b",
        r"\bcosmic explorer\b",
        r"\bpta\b",
        r"\bpulsar timing array",
    ],
    "B": [
        r"\bagn\b",
        r"\bagns\b",
        r"\bactive galactic nucle",
        r"\bquasar",
        r"\bseyfert\b",
        r"\bblazar",
        r"\baccretion dis[kc]",
        r"\bsmbh\b",
        r"\bsupermassive black hole",
        r"\belectromagnetic counterpart",
        r"\bem counterpart",
        r"\bmulti[- ]messenger",
        r"\bhost galax",
        r"\bkilonova",
        r"\btransient",
        r"\bztf\b",
        r"\bzwicky transient",
        r"\blsst\b",
        r"\brubin\b",
        r"\bdesi\b",
        r"\btidal disruption",
        r"\btde\b",
        r"\bchanging[- ]look",
        r"\bhierarchical bayesian",
        r"\bpopulation (?:inference|analysis|synthesis|modeling|modelling)",
        r"\bagn channel\b",
        r"\bstandard siren",
        r"\bdark siren",
        r"\bflare\b",
        r"\bvariability\b",
        r"\blight[- ]?curve",
    ],
    "C": [
        r"\bneural posterior estimation\b",
        r"\bnpe\b",
        r"\bsimulation[- ]based inference\b",
        r"\bsbi\b",
        r"\blikelihood[- ]free inference\b",
        r"\bnormalizing flow",
        r"\bflow matching\b",
        r"\bdiffusion model",
        r"\bmcmc\b",
        r"\bmarkov chain monte carlo\b",
        r"\bnested sampling\b",
        r"\bdynesty\b",
        r"\bbilby\b",
        r"\bposterior\b",
        r"\bbayesian\b",
        r"\bcoverage test",
        r"\bposterior calibration\b",
        r"\bcalibration\b",
        r"\bmachine learning\b",
        r"\bdeep learning\b",
        r"\bneural network",
        r"\btransformer\b",
        r"\bfoundation model",
        r"\bgaussian process",
        r"\bvariational inference\b",
        r"\bhamiltonian monte carlo\b",
        r"\bimportance sampling\b",
        r"\bsurrogate model",
        r"\bemulator\b",
        r"\btime[- ]series\b",
    ],
}

COMPILED_PATTERNS = {
    k: [re.compile(pat, re.IGNORECASE) for pat in pats]
    for k, pats in KEYWORD_GROUPS.items()
}


def load_json(path: Path, default: dict) -> dict:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()


def extract_arxiv_id(link: str, guid: str) -> str:
    for candidate in (link, guid):
        m = re.search(r"(\d{4}\.\d{4,5})(?:v\d+)?", candidate or "")
        if m:
            return m.group(1)
        m_old = re.search(r"([a-z-]+(?:\.[A-Z]{2})?/\d{7})(?:v\d+)?", candidate or "")
        if m_old:
            return m_old.group(1)
    return ""


def parse_abstract(description: str) -> str:
    if not description:
        return ""
    m = re.search(r"Abstract:\s*(.*)", description, flags=re.DOTALL | re.IGNORECASE)
    if m:
        return clean_whitespace(m.group(1))
    return clean_whitespace(description)


def parse_pubdate_to_iso(pubdate_str: str) -> str:
    if not pubdate_str:
        return datetime.now(JST).strftime("%Y-%m-%d")
    try:
        dt = email.utils.parsedate_to_datetime(pubdate_str)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return datetime.now(JST).strftime("%Y-%m-%d")


def match_hints(title: str, abstract: str, categories: list[str]) -> list[str]:
    blob = f"{title}\n{abstract}"
    hits: list[str] = []
    for direction, patterns in COMPILED_PATTERNS.items():
        if any(p.search(blob) for p in patterns):
            hits.append(direction)
    return hits


def fetch_rss(categories: list[str]) -> bytes:
    url = f"https://rss.arxiv.org/rss/{'+'.join(categories)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TeriDailyArxivTracker/1.0 (https://info.arxiv.org/help/api/index.html)",
            "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch latest daily arXiv RSS batch.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Process even if this announcement batch_date is already in state.json.",
    )
    parser.add_argument(
        "--rss-file",
        type=str,
        default="",
        help="Optional local RSS XML file path instead of fetching from network.",
    )
    args = parser.parse_args()

    config = load_json(CONFIG_PATH, {})
    categories = config.get("categories", ["gr-qc", "astro-ph.HE", "astro-ph.GA", "astro-ph.IM", "astro-ph.CO"])
    allowed_types = set(config.get("announce_types", ["new", "cross"]))

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    state = load_json(
        STATE_PATH,
        {
            "processed_batches": [],
            "seen_arxiv_ids": [],
            "last_checked_jst": None,
        },
    )

    if args.rss_file:
        xml_bytes = Path(args.rss_file).read_bytes()
    else:
        try:
            xml_bytes = fetch_rss(categories)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            print(json.dumps({"status": "error", "error": f"Failed to fetch arXiv RSS: {exc}"}, ensure_ascii=False))
            return 1

    root = ET.fromstring(xml_bytes)
    channel = root.find("channel")
    if channel is None:
        print(json.dumps({"status": "error", "error": "Invalid RSS XML: missing <channel>"}, ensure_ascii=False))
        return 1

    channel_pubdate = clean_whitespace(channel.findtext("pubDate", ""))
    batch_date = parse_pubdate_to_iso(channel_pubdate)
    now_jst = datetime.now(JST).isoformat(timespec="seconds")

    already_processed = batch_date in state.get("processed_batches", [])
    if already_processed and not args.force:
        state["last_checked_jst"] = now_jst
        STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {
                    "status": "already_processed",
                    "batch_date": batch_date,
                    "channel_pubdate": channel_pubdate,
                    "message": f"Batch {batch_date} was already processed (weekend/holiday or duplicate run).",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    seen_ids = set(state.get("seen_arxiv_ids", []))
    raw_papers: list[dict] = []
    batch_seen: set[str] = set()
    skipped_replace = 0
    skipped_seen = 0

    for item in channel.findall("item"):
        announce_type = clean_whitespace(item.findtext("arxiv:announce_type", "", NS)).lower()
        if announce_type and announce_type not in allowed_types:
            skipped_replace += 1
            continue

        link = clean_whitespace(item.findtext("link", ""))
        guid = clean_whitespace(item.findtext("guid", ""))
        arxiv_id = extract_arxiv_id(link, guid)
        if not arxiv_id or arxiv_id in batch_seen:
            continue
        batch_seen.add(arxiv_id)

        if arxiv_id in seen_ids and not args.force:
            skipped_seen += 1
            continue

        title = clean_whitespace(item.findtext("title", ""))
        description = item.findtext("description", "") or ""
        abstract = parse_abstract(description)
        cats = [clean_whitespace(c.text or "") for c in item.findall("category") if (c.text or "").strip()]
        authors = clean_whitespace(item.findtext("dc:creator", "", NS))
        rights = clean_whitespace(item.findtext("dc:rights", "", NS))
        item_pubdate = parse_pubdate_to_iso(clean_whitespace(item.findtext("pubDate", "")))

        hints = match_hints(title, abstract, cats)

        raw_papers.append(
            {
                "arxiv_id": arxiv_id,
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "title": title,
                "abstract": abstract,
                "authors": authors,
                "categories": cats,
                "primary_category": cats[0] if cats else "",
                "announce_type": announce_type or "new",
                "batch_date": item_pubdate or batch_date,
                "rights": rights,
                "hint_directions": hints,
            }
        )

    candidates = [p for p in raw_papers if p["hint_directions"]]
    non_candidates_titles = [
        {
            "arxiv_id": p["arxiv_id"],
            "title": p["title"],
            "categories": p["categories"],
        }
        for p in raw_papers
        if not p["hint_directions"]
    ]

    raw_out = RAW_DIR / f"{batch_date}_raw.json"
    cand_out = RAW_DIR / f"{batch_date}_candidates.json"

    raw_payload = {
        "batch_date": batch_date,
        "channel_pubdate": channel_pubdate,
        "fetched_at_jst": now_jst,
        "total_new_and_cross": len(raw_papers),
        "skipped_replace": skipped_replace,
        "skipped_previously_seen": skipped_seen,
        "papers": raw_papers,
    }
    cand_payload = {
        "batch_date": batch_date,
        "channel_pubdate": channel_pubdate,
        "fetched_at_jst": now_jst,
        "total_new_and_cross": len(raw_papers),
        "candidate_count": len(candidates),
        "candidates": candidates,
        "other_titles_for_quick_scan": non_candidates_titles,
    }

    raw_out.write_text(json.dumps(raw_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cand_out.write_text(json.dumps(cand_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "status": "new_batch",
        "batch_date": batch_date,
        "channel_pubdate": channel_pubdate,
        "total_new_and_cross": len(raw_papers),
        "skipped_replace": skipped_replace,
        "skipped_previously_seen": skipped_seen,
        "candidate_count": len(candidates),
        "other_titles_count": len(non_candidates_titles),
        "candidates_file": str(cand_out),
        "raw_file": str(raw_out),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
