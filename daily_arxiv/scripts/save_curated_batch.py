#!/usr/bin/env python3
"""Validate and merge a curated daily arXiv batch into persistent storage.

Also generates the daily Markdown archive report under `reports/<batch_date>.md`
and updates `data/state.json`. If a batch has 0 relevant papers, records the
batch in `state.json` (so it is not re-processed) WITHOUT adding an empty date
entry to `data/papers_db.json` or `reports/`.

Usage:
    python3 save_curated_batch.py --input /path/to/curated.json
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE_DIR = Path("/home/antigravity/daily_arxiv")
CONFIG_PATH = BASE_DIR / "config.json"
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
DB_PATH = DATA_DIR / "papers_db.json"
STATE_PATH = DATA_DIR / "state.json"

JST = timezone(timedelta(hours=9))
VALID_DIRECTIONS = {"A", "B", "C"}


def load_json(path: Path, default: dict) -> dict:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def format_stars(rating: int) -> str:
    r = max(1, min(5, int(rating)))
    return "★" * r + "☆" * (5 - r)


def render_markdown_report(batch_date: str, display_date_jst: str, papers: list[dict], config: dict) -> str:
    dir_meta = config.get("directions", {})
    lines = [
        f"# 每日 arXiv 论文精选 · {batch_date}",
        "",
        f"> 公告批次：`{batch_date}` ｜ 更新日期（东京时间）：`{display_date_jst}` ｜ 收录篇数：**{len(papers)} 篇**",
        "",
        "方向说明：`A` 引力波数据分析与参数估计 ｜ `B` AGN 与电磁对应体 ｜ `C` 机器学习、深度学习与贝叶斯推断",
        "",
        "---",
        "",
    ]

    for idx, p in enumerate(papers, start=1):
        d = p["direction"]
        d_name = dir_meta.get(d, {}).get("name", d)
        stars = format_stars(p["priority"])
        secondary = p.get("secondary_directions") or []
        tag_str = f"[{d}]" + (f" (+{'/'.join(secondary)})" if secondary else "")
        cats = ", ".join(p.get("categories") or [])
        arxiv_id = p["arxiv_id"]
        url = f"https://arxiv.org/abs/{arxiv_id}"

        lines.append(f"## {idx}. {tag_str} {p['title']}")
        lines.append("")
        lines.append(f"- **阅读优先级**：{stars} ({p['priority']}/5)")
        lines.append(f"- **研究方向**：`{d}` {d_name}")
        if cats:
            lines.append(f"- **arXiv 分类**：`{cats}`")
        lines.append("")
        lines.append("<details>")
        lines.append(f"<summary>展开查看主要内容与 arXiv 链接（arXiv:{arxiv_id}）</summary>")
        lines.append("")
        lines.append(f"**arXiv 编号与链接**：`arXiv:{arxiv_id}` — <a href=\"{url}\" target=\"_blank\" rel=\"noopener noreferrer\">{url}</a>")
        lines.append("")
        if p.get("authors"):
            lines.append(f"**作者**：{p['authors']}")
            lines.append("")
        lines.append("**主要内容**：")
        lines.append("")
        lines.append(p["summary_zh"].strip())
        if p.get("relevance_note"):
            lines.append("")
            lines.append(f"**推荐理由**：{p['relevance_note'].strip()}")
        lines.append("")
        lines.append("</details>")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append(
        "*数据来源：arXiv 官方每日公告（遵循 [arXiv API Terms of Use](https://info.arxiv.org/help/api/index.html)），具体论文版权以各自 arXiv 页面标注为准。*"
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Save curated daily arXiv batch.")
    parser.add_argument("--input", required=True, help="Path to curated batch JSON file.")
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    batch_date = str(payload.get("batch_date", "")).strip()
    if not batch_date:
        print("ERROR: missing batch_date in curated JSON.", file=sys.stderr)
        return 1

    now_jst = datetime.now(JST)
    display_date_jst = str(payload.get("display_date_jst") or now_jst.strftime("%Y-%m-%d")).strip()
    raw_papers = payload.get("papers", [])
    if not isinstance(raw_papers, list):
        print("ERROR: papers must be a list.", file=sys.stderr)
        return 1

    cleaned_papers: list[dict] = []
    seen_in_batch: set[str] = set()
    for p in raw_papers:
        arxiv_id = str(p.get("arxiv_id", "")).strip()
        if not arxiv_id or arxiv_id in seen_in_batch:
            continue
        seen_in_batch.add(arxiv_id)

        direction = str(p.get("direction", "")).strip().upper()
        if direction not in VALID_DIRECTIONS:
            print(f"ERROR: invalid direction '{direction}' for {arxiv_id}.", file=sys.stderr)
            return 1

        secondary = [
            str(x).strip().upper()
            for x in (p.get("secondary_directions") or [])
            if str(x).strip().upper() in VALID_DIRECTIONS and str(x).strip().upper() != direction
        ]

        priority = int(p.get("priority", 3))
        priority = max(1, min(5, priority))

        title = str(p.get("title", "")).strip()
        summary_zh = str(p.get("summary_zh", "")).strip()
        if not title or not summary_zh:
            print(f"ERROR: missing title or summary_zh for {arxiv_id}.", file=sys.stderr)
            return 1

        cleaned_papers.append(
            {
                "arxiv_id": arxiv_id,
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "title": title,
                "direction": direction,
                "secondary_directions": secondary,
                "priority": priority,
                "summary_zh": summary_zh,
                "relevance_note": str(p.get("relevance_note", "")).strip(),
                "authors": str(p.get("authors", "")).strip(),
                "categories": list(p.get("categories") or []),
                "announce_type": str(p.get("announce_type", "new")).strip(),
                "batch_date": batch_date,
                "rights": str(p.get("rights", "")).strip(),
            }
        )

    # Sort by priority desc, then direction A->B->C, then arxiv_id
    dir_order = {"A": 0, "B": 1, "C": 2}
    cleaned_papers.sort(key=lambda x: (-x["priority"], dir_order.get(x["direction"], 9), x["arxiv_id"]))

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    state = load_json(
        STATE_PATH,
        {"processed_batches": [], "seen_arxiv_ids": [], "last_checked_jst": None},
    )
    if batch_date not in state["processed_batches"]:
        state["processed_batches"].append(batch_date)
        state["processed_batches"].sort()

    # Record all IDs from raw batch if present, plus curated IDs
    raw_batch_path = DATA_DIR / "raw_batches" / f"{batch_date}_raw.json"
    all_seen = set(state.get("seen_arxiv_ids", []))
    if raw_batch_path.is_file():
        raw_data = json.loads(raw_batch_path.read_text(encoding="utf-8"))
        for rp in raw_data.get("papers", []):
            if rp.get("arxiv_id"):
                all_seen.add(rp["arxiv_id"])
    for cp in cleaned_papers:
        all_seen.add(cp["arxiv_id"])
    # Keep last 5000 seen IDs to keep state compact
    state["seen_arxiv_ids"] = sorted(all_seen)[-5000:]
    state["last_checked_jst"] = now_jst.isoformat(timespec="seconds")
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not cleaned_papers:
        print(
            json.dumps(
                {
                    "status": "skipped_empty",
                    "batch_date": batch_date,
                    "saved_count": 0,
                    "message": f"Batch {batch_date} had 0 relevant papers; recorded in state.json without adding an empty date entry.",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    config = load_json(CONFIG_PATH, {})
    db = load_json(
        DB_PATH,
        {
            "title": config.get("title", "Teri 科研仪表板"),
            "subtitle": config.get("subtitle", "每日论文 · arXiv"),
            "schedule_badge": config.get("schedule_badge", "工作日 东京 12:00 更新"),
            "updated_at_jst": None,
            "batches": [],
        },
    )

    new_batch_entry = {
        "batch_date": batch_date,
        "display_date_jst": display_date_jst,
        "updated_at_jst": now_jst.isoformat(timespec="seconds"),
        "count": len(cleaned_papers),
        "papers": cleaned_papers,
    }

    # Replace existing entry for same batch_date if re-curated, else append
    existing_batches = [b for b in db.get("batches", []) if b.get("batch_date") != batch_date]
    existing_batches.append(new_batch_entry)
    existing_batches.sort(key=lambda b: b["batch_date"], reverse=True)

    db["updated_at_jst"] = now_jst.isoformat(timespec="seconds")
    db["batches"] = existing_batches
    DB_PATH.write_text(json.dumps(db, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report_path = REPORTS_DIR / f"{batch_date}.md"
    report_md = render_markdown_report(batch_date, display_date_jst, cleaned_papers, config)
    report_path.write_text(report_md, encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "saved",
                "batch_date": batch_date,
                "display_date_jst": display_date_jst,
                "saved_count": len(cleaned_papers),
                "total_batches": len(existing_batches),
                "report_path": str(report_path),
                "db_path": str(DB_PATH),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
