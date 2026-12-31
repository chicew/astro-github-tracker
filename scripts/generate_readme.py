#!/usr/bin/env python3
"""Generate or update the root README.md homepage index for Astro Tracker.

Scans all three tracking directories:
  1. github_tracker/ (daily GitHub & astro ML reports + snapshots)
  2. daily_arxiv/    (weekday curated arXiv paper batches)
  3. group_tracker/  (weekly research group & author updates)

Outputs a clean, public-facing README.md with:
  - Project overview and scope
  - Quick-jump table to the latest update of each direction
  - Direct clickable timestamp archives for all three directions (newest first)
  - Clean directory map

Each direction's block is bounded by HTML markers so that any individual
sync_github.py script can update its own direction's timestamps in-place on
GitHub without needing local copies of the other two directories.
"""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parent.parent
WEEKDAYS_ZH = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
VISIBLE_LIMIT = 12

DOMAIN_LABELS = {
    "research_model": "科研模型",
    "systems_framework": "底层框架",
    "科研模型": "科研模型",
    "底层框架": "底层框架",
}


def fmt_date_link(date_str: str, rel_url: str) -> str:
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return f"[**`{date_str}`**]({rel_url}) ({WEEKDAYS_ZH[dt.weekday()]})"
    except ValueError:
        return f"[**`{date_str}`**]({rel_url})"


def build_github_tracker_sections(gt_dir: Path) -> tuple[str, str]:
    reports_dir = gt_dir / "reports"
    snapshots_dir = gt_dir / "snapshots"
    report_files = sorted(
        (p for p in reports_dir.glob("20*.md") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.stem)),
        key=lambda p: p.stem,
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

        report_rel = f"github_tracker/reports/{rpath.name}"
        files_cell = (
            f"[研报]({report_rel}) · [JSON 快照](github_tracker/snapshots/{date_str}.json)"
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
        f"{latest_link}{latest_note} | [说明](github_tracker/README.md) · [看板](github_tracker/dashboard/index.html) |"
    )

    if not rows:
        block = "_暂无归档报告。_"
        return latest_row, block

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


def build_daily_arxiv_sections(da_dir: Path) -> tuple[str, str]:
    reports_dir = da_dir / "reports"
    db_path = da_dir / "data" / "papers_db.json"
    batches_by_date: dict[str, dict] = {}
    if db_path.is_file():
        try:
            db = json.loads(db_path.read_text(encoding="utf-8"))
            for batch in db.get("batches", []):
                bdate = str(batch.get("batch_date") or "").strip()
                if bdate:
                    batches_by_date[bdate] = batch
        except (json.JSONDecodeError, OSError):
            pass

    report_files = sorted(
        (p for p in reports_dir.glob("20*.md") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.stem)),
        key=lambda p: p.stem,
        reverse=True,
    )

    rows: list[str] = []
    latest_date = "—"
    latest_link = "暂无"

    for idx, rpath in enumerate(report_files):
        date_str = rpath.stem
        batch = batches_by_date.get(date_str)
        count_str = "—"
        highlight = "—"

        if batch and isinstance(batch.get("papers"), list):
            papers = batch["papers"]
            count_str = f"{len(papers)} 篇"
            if papers:
                first_title = str(papers[0].get("title") or "").strip()
                if len(first_title) > 72:
                    first_title = first_title[:69].rstrip() + "..."
                highlight = first_title.replace("|", "\\|")
                if len(papers) > 1:
                    highlight += f" 等 {len(papers)} 篇"
        else:
            try:
                text = rpath.read_text(encoding="utf-8")
                headings = [
                    re.sub(r"^##\s+\d+\.\s*", "", line).strip()
                    for line in text.splitlines()
                    if re.match(r"^##\s+\d+\.\s+", line)
                ]
                if headings:
                    count_str = f"{len(headings)} 篇"
                    first_title = headings[0]
                    if len(first_title) > 72:
                        first_title = first_title[:69].rstrip() + "..."
                    highlight = first_title.replace("|", "\\|")
                    if len(headings) > 1:
                        highlight += f" 等 {len(headings)} 篇"
            except OSError:
                pass

        report_rel = f"daily_arxiv/reports/{rpath.name}"
        rows.append(
            f"| {fmt_date_link(date_str, report_rel)} | {count_str} | {highlight} |"
        )
        if idx == 0:
            latest_date = f"[`{date_str}`]({report_rel})"
            suffix = f"（{count_str}）" if count_str != "—" else ""
            latest_link = f"[阅读 {date_str} 精选{suffix}]({report_rel})"

    latest_row = (
        f"| **② 工作日每日 arXiv 精选** | 工作日 `12:00` | {latest_date} | "
        f"{latest_link} | [说明](daily_arxiv/README.md) · [看板](daily_arxiv/dashboard/index.html) |"
    )

    if not rows:
        return latest_row, "_暂无归档批次。_"

    header = (
        "| 时间戳（点击直达） | 精选篇数 | 当期焦点 |\n"
        "| :--- | :--- | :--- |"
    )
    visible = rows[:VISIBLE_LIMIT]
    hidden = rows[VISIBLE_LIMIT:]
    parts = [header, *visible]
    if hidden:
        parts.append("")
        parts.append(f"<details>\n<summary>展开查看更早批次（共 {len(hidden)} 期）</summary>\n")
        parts.append(header)
        parts.extend(hidden)
        parts.append("\n</details>")
    return latest_row, "\n".join(parts)


def build_group_tracker_sections(gr_dir: Path) -> tuple[str, str]:
    updates_dir = gr_dir / "updates"
    main_doc = gr_dir / "gw_ai_group_tracker.md"

    entries: list[dict[str, str]] = []
    seen_dates: set[str] = set()

    if updates_dir.is_dir():
        for upath in sorted(
            (p for p in updates_dir.glob("20*.md") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.stem)),
            key=lambda p: p.stem,
            reverse=True,
        ):
            date_str = upath.stem
            seen_dates.add(date_str)
            note = "每周增量更新"
            try:
                first_line = next(
                    (l.strip() for l in upath.read_text(encoding="utf-8").splitlines() if l.strip()),
                    "",
                )
                m = re.search(r"\(\+\d+[^)]*\)|（\+\d+[^）]*）", first_line)
                if m:
                    note = f"每周增量更新 {m.group(0)}"
            except OSError:
                pass
            primary_rel = f"group_tracker/updates/{upath.name}"
            entries.append(
                {
                    "date": date_str,
                    "primary_rel": primary_rel,
                    "kind": note,
                    "link": (
                        f"[独立周报]({primary_rel}) · "
                        f"[主汇总锚点](group_tracker/gw_ai_group_tracker.md#{date_str})"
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
            primary_rel = f"group_tracker/gw_ai_group_tracker.md#{date_str}"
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
        latest_link = "[查看主汇总](group_tracker/gw_ai_group_tracker.md)"

    latest_row = (
        f"| **③ 每周研究大组与作者追踪** | 每周六 `13:00` | {latest_date} | "
        f"{latest_link} | [说明](group_tracker/README.md) · [主文档](group_tracker/gw_ai_group_tracker.md) |"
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


def render_full_readme(repo_root: Path) -> str:
    gt_latest, gt_index = build_github_tracker_sections(repo_root / "github_tracker")
    da_latest, da_index = build_daily_arxiv_sections(repo_root / "daily_arxiv")
    gr_latest, gr_index = build_group_tracker_sections(repo_root / "group_tracker")

    return f"""# Astro Tracker · 天文科研与开源前沿自动追踪

> 面向 **引力波数据分析（地面 / 空间）**、**活动星系核（AGN）耀发与多信使电磁对应体**、**时域天文（ZTF / LSST）机器学习** 与 **前沿开源工程** 的自动化追踪归档库。

本仓库由 **3 条独立定时追踪管线** 持续维护（所有时间戳均采用东京时间 `Asia/Tokyo`, JST）。打开首页即可直接按日期跳转至任意方向的更新报告，无需逐层翻找文件夹。

**快速导航**：[最新一期直达](#latest) ｜ [① 每日 GitHub 与源码导读](#github-tracker) ｜ [② 每日 arXiv 论文精选](#daily-arxiv) ｜ [③ 每周研究大组动态](#group-tracker) ｜ [仓库目录结构](#structure)

---

<a id="latest"></a>
## ⚡ 最新一期直达

<!-- LATEST_SUMMARY_START -->
| 追踪方向 | 更新频率（JST） | 最新时间戳 | 直达最新内容 | 模块入口 |
| :--- | :--- | :--- | :--- | :--- |
{gt_latest}
{da_latest}
{gr_latest}
<!-- LATEST_SUMMARY_END -->

---

<a id="github-tracker"></a>
## 🛰️ 方向一：每日 GitHub & 天文科研前沿追踪

聚焦重点天文 ML 仓库（`ASTROMER`、`Astra-CLR`、`StarEmbed`、`DINGO`、`BilbyFlow` 等）24h 变化、待开源论文进展、全站高含金量开源/Rust 底层重构热点，以及每日 1 篇真实源码深度导读。

- 目录：[github_tracker/](github_tracker/) ｜ 模块说明：[github_tracker/README.md](github_tracker/README.md) ｜ 监控清单：[watchlist.json](github_tracker/watchlist.json) ｜ 离线交互看板：[dashboard/index.html](github_tracker/dashboard/index.html)

<!-- INDEX_GITHUB_TRACKER_START -->
{gt_index}
<!-- INDEX_GITHUB_TRACKER_END -->

---

<a id="daily-arxiv"></a>
## 📄 方向二：工作日每日 arXiv 论文精选

抓取 arXiv 官方每日公告（`gr-qc`、`astro-ph.HE/GA/IM/CO`），高信噪比筛选引力波数据分析、AGN 耀发与电磁对应体以及直接服务上述方向的 ML / 贝叶斯推断核心论文；无相关新论文的日期不生成空白报告。

- 目录：[daily_arxiv/](daily_arxiv/) ｜ 筛选规则与说明：[daily_arxiv/README.md](daily_arxiv/README.md) ｜ 论文数据库：[papers_db.json](daily_arxiv/data/papers_db.json) ｜ 离线交互看板：[dashboard/index.html](daily_arxiv/dashboard/index.html)

<!-- INDEX_DAILY_ARXIV_START -->
{da_index}
<!-- INDEX_DAILY_ARXIV_END -->

---

<a id="group-tracker"></a>
## 🧭 方向三：每周研究大组与作者前沿追踪

按 **地面引力波 AI / 空间引力波 AI / 引力波电磁对应体 / ZTF & LSST 光变曲线与 AGN** 四大方向维护核心大组、作者与开源生态基线，每周六检测新增论文、新开源仓库与重要 Release（无新增不写空白记录）。

- 目录：[group_tracker/](group_tracker/) ｜ 追踪范围说明：[group_tracker/README.md](group_tracker/README.md) ｜ 完整汇总主文档：[gw_ai_group_tracker.md](group_tracker/gw_ai_group_tracker.md) ｜ 大组清单：[watchlist_groups.json](group_tracker/watchlist_groups.json)

<!-- INDEX_GROUP_TRACKER_START -->
{gr_index}
<!-- INDEX_GROUP_TRACKER_END -->

---

<a id="structure"></a>
## 📂 仓库目录结构

```text
astro-github-tracker/
├── README.md                              # 仓库首页：总览 + 三大方向时间戳直达入口（自动维护）
├── github_tracker/                        # 方向一：每日 GitHub & 天文科研前沿追踪
│   ├── README.md                          #   模块说明
│   ├── watchlist.json                     #   监控仓库与待开源论文清单
│   ├── reports/YYYY-MM-DD.md              #   每日中文深度研报归档
│   ├── snapshots/YYYY-MM-DD.json          #   每日结构化采集快照与 24h Diff
│   ├── dashboard/index.html               #   独立离线交互式看板
│   └── scripts/                           #   抓取、渲染与自动同步脚本
├── daily_arxiv/                           # 方向二：工作日每日 arXiv 论文精选
│   ├── README.md                          #   筛选范围与排除规则
│   ├── config.json                        #   arXiv 频道与筛选配置
│   ├── reports/YYYY-MM-DD.md              #   按公告批次日期归档的精选论文
│   ├── data/                              #   papers_db.json & state.json
│   ├── dashboard/index.html               #   独立离线 arXiv 仪表板
│   └── scripts/                           #   抓取、入库、渲染与自动同步脚本
├── group_tracker/                         # 方向三：每周研究大组与作者前沿追踪
│   ├── README.md                          #   四大方向追踪说明
│   ├── gw_ai_group_tracker.md             #   大组基线与每周增量主文档
│   ├── updates/YYYY-MM-DD.md              #   每周有新增时的按日独立周报
│   ├── watchlist_groups.json              #   追踪大组、作者与去重清单
│   └── scripts/                           #   GitHub 活跃检测与自动同步脚本
└── scripts/
    └── generate_readme.py                 # 首页 README 时间戳索引全量生成脚本
```

### 自动化同步说明

三条管线分别通过各自的 `sync_github.py`（GitHub Git Data REST API 增量提交模式）向 `github_tracker/`、`daily_arxiv/`、`group_tracker/` 独立推送更新，并在同一次原子提交中自动刷新本页对应方向的时间戳直达入口，互不覆盖。
"""


def main() -> int:
    readme_text = render_full_readme(REPO_ROOT)
    out_path = REPO_ROOT / "README.md"
    out_path.write_text(readme_text, encoding="utf-8")
    print(f"Updated {out_path} ({len(readme_text)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
