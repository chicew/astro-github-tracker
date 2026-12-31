#!/usr/bin/env python3
"""Render streamlined standalone offline HTML dashboard (no categories, no stars)
and emit the updated JSON data block for syncing into the Antigravity HTML Artifact.

Usage:
    python3 render_dashboard.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

BASE_DIR = Path("/home/antigravity/daily_arxiv")
CONFIG_PATH = BASE_DIR / "config.json"
DB_PATH = BASE_DIR / "data" / "papers_db.json"
DASHBOARD_DIR = BASE_DIR / "dashboard"
STANDALONE_HTML_PATH = DASHBOARD_DIR / "index.html"
SNIPPET_PATH = BASE_DIR / "data" / "artifact_data_block.txt"


def safe_json_for_script(obj: dict) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def build_payload(db: dict, config: dict) -> dict:
    return {
        "title": db.get("title") or config.get("title", "Teri 科研仪表板"),
        "subtitle": db.get("subtitle") or config.get("subtitle", "每日论文 · arXiv"),
        "schedule_badge": db.get("schedule_badge") or config.get("schedule_badge", "工作日 东京 12:00 更新"),
        "updated_at_jst": db.get("updated_at_jst"),
        "batches": db.get("batches", []),
    }


STANDALONE_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Teri 科研仪表板 · 每日 arXiv</title>
  <style>
    :root {
      color-scheme: dark;
      --bg: #141413;
      --surface: #1c1c1a;
      --border: #2e2e2b;
      --border-strong: #3d3d39;
      --fg: #f0efe9;
      --muted: #a1a098;
      --link: #e6e4dc;
      --badge-bg: #2b2b28;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 28px 18px 48px;
      background: var(--bg);
      color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Noto Sans CJK SC", sans-serif;
      font-size: 14px;
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }
    .wrap { max-width: 860px; margin: 0 auto; }
    .topbar {
      display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between;
      gap: 16px; margin-bottom: 22px;
    }
    h1 {
      margin: 0 0 6px; font-size: 28px; font-weight: 600; letter-spacing: -0.01em;
      font-family: Georgia, "Noto Serif SC", "Songti SC", serif;
    }
    .summary-line { color: var(--muted); font-size: 14px; }
    .summary-line strong { color: var(--fg); font-weight: 600; }
    .date-ctrl { display: flex; align-items: center; gap: 10px; font-size: 13px; color: var(--muted); }
    select, .btn {
      background: var(--surface); color: var(--fg); border: 1px solid var(--border-strong);
      border-radius: 9px; padding: 7px 12px; font-size: 13px; cursor: pointer; outline: none;
    }
    select:focus, .btn:focus { border-color: #7c7b72; }
    .btn:hover { background: var(--badge-bg); }
    .panel {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; padding: 22px;
    }
    .panel-head {
      display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
      gap: 12px; margin-bottom: 10px;
    }
    .panel-title { font-size: 16px; font-weight: 600; }
    .pill {
      font-size: 12px; color: var(--muted); background: var(--badge-bg);
      border: 1px solid var(--border); border-radius: 999px; padding: 4px 12px;
    }
    .desc { color: var(--muted); font-size: 13px; margin: 0 0 16px; }
    .tools-row {
      display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 16px;
    }
    .search-input {
      flex: 1; min-width: 180px; background: var(--bg); color: var(--fg);
      border: 1px solid var(--border); border-radius: 9px; padding: 7px 12px; font-size: 13px;
      outline: none;
    }
    .search-input:focus { border-color: var(--border-strong); }
    .list { display: flex; flex-direction: column; gap: 10px; }
    .paper-card {
      background: var(--bg); border: 1px solid var(--border); border-radius: 12px;
      overflow: hidden; transition: border-color 0.15s;
    }
    .paper-card:hover { border-color: var(--border-strong); }
    .paper-head {
      width: 100%; background: transparent; border: none; color: inherit; text-align: left;
      padding: 14px 16px; display: flex; align-items: flex-start; justify-content: space-between;
      gap: 14px; cursor: pointer;
    }
    .paper-meta { flex: 1; min-width: 0; }
    .paper-title {
      font-size: 15px; font-weight: 600; color: var(--fg); line-height: 1.4;
      word-break: break-word;
    }
    .paper-sub {
      margin-top: 5px; font-size: 12px; color: var(--muted);
      display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    }
    .chev {
      font-size: 12px; color: var(--muted); flex-shrink: 0; padding-top: 4px;
      transition: transform 0.15s;
    }
    .paper-card.open .chev { transform: rotate(180deg); }
    .paper-body {
      display: none; padding: 0 16px 16px; border-top: 1px solid var(--border);
    }
    .paper-card.open .paper-body { display: block; }
    .arxiv-bar {
      display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px;
      padding: 12px 0 10px; font-size: 12px; color: var(--muted);
    }
    .arxiv-id { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-weight: 600; color: var(--fg); }
    .arxiv-link {
      color: var(--link); text-decoration: underline; text-underline-offset: 3px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; word-break: break-all;
    }
    .arxiv-link:hover { color: #ffffff; }
    .sec-label { font-size: 12px; color: var(--muted); margin: 4px 0 6px; }
    .summary-text { margin: 0; font-size: 14px; color: var(--fg); line-height: 1.75; }
    .note-box {
      margin-top: 10px; padding: 8px 12px; border-radius: 8px;
      background: var(--surface); border: 1px solid var(--border);
      font-size: 12px; color: var(--muted);
    }
    .authors { margin-top: 10px; font-size: 12px; color: var(--muted); }
    .empty { text-align: center; padding: 36px 16px; color: var(--muted); }
    .foot {
      margin-top: 16px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px;
      font-size: 12px; color: var(--muted);
    }
    .foot a { color: var(--muted); }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <div>
        <h1 id="app-title">Teri 科研仪表板</h1>
        <div class="summary-line" id="summary-line">加载中…</div>
      </div>
      <div class="date-ctrl">
        <label for="date-select">查看日期</label>
        <select id="date-select"></select>
      </div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <div class="panel-title" id="panel-subtitle">每日论文 · arXiv</div>
        <span class="pill" id="schedule-badge">工作日 东京 12:00 更新</span>
      </div>
      <p class="desc">
        每个工作日读取 arXiv 最近一个公告批次（周一为上周五提交的一批），仅精选地面与空间引力波数据分析、AGN flare / 引力波电磁对应体及相关 ML 与贝叶斯推断高相关新稿（排除超越广义相对论与边缘低相关论文）。点开每篇查看 arXiv 编号、新标签页链接与中文要点总结。
      </p>

      <div class="tools-row">
        <input id="search-input" class="search-input" type="search" placeholder="搜索英文标题、关键词或 arXiv 编号…" />
        <button id="toggle-all-btn" class="btn" type="button">全部展开</button>
      </div>

      <div class="list" id="paper-list"></div>

      <div class="foot">
        <span id="updated-at"></span>
        <span>数据来源：<a href="https://info.arxiv.org/help/api/index.html" target="_blank" rel="noopener noreferrer">arXiv 官方公告</a></span>
      </div>
    </div>
  </div>

  <!-- DATA_START -->
  <script id="papers-data" type="application/json">__JSON_DATA__</script>
  <!-- DATA_END -->

  <script>
    (function () {
      const data = JSON.parse(document.getElementById("papers-data").textContent || "{}");
      const batches = Array.isArray(data.batches) ? data.batches : [];

      let selectedDate = batches.length ? batches[0].batch_date : "";
      let query = "";
      let initializedBatch = "";
      const openIds = new Set();

      const elTitle = document.getElementById("app-title");
      const elSubtitle = document.getElementById("panel-subtitle");
      const elBadge = document.getElementById("schedule-badge");
      const elSummary = document.getElementById("summary-line");
      const elDate = document.getElementById("date-select");
      const elSearch = document.getElementById("search-input");
      const elToggleAll = document.getElementById("toggle-all-btn");
      const elList = document.getElementById("paper-list");
      const elUpdated = document.getElementById("updated-at");

      elTitle.textContent = data.title || "Teri 科研仪表板";
      elSubtitle.textContent = data.subtitle || "每日论文 · arXiv";
      elBadge.textContent = data.schedule_badge || "工作日 东京 12:00 更新";
      if (data.updated_at_jst) {
        elUpdated.textContent = "最近同步：" + data.updated_at_jst.replace("T", " ") + " (JST)";
      }

      function fmtCnDate(iso) {
        if (!iso) return "";
        const parts = iso.split("-");
        if (parts.length !== 3) return iso;
        return parseInt(parts[1], 10) + "月" + parseInt(parts[2], 10) + "日";
      }

      function esc(str) {
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      }

      function initDates() {
        elDate.innerHTML = "";
        if (!batches.length) {
          const opt = document.createElement("option");
          opt.value = "";
          opt.textContent = "暂无记录";
          elDate.appendChild(opt);
          return;
        }
        batches.forEach((b, idx) => {
          const opt = document.createElement("option");
          opt.value = b.batch_date;
          opt.textContent = fmtCnDate(b.batch_date) + (idx === 0 ? "（最新）" : "") + " · " + b.papers.length + "篇";
          elDate.appendChild(opt);
        });
        elDate.value = selectedDate;
      }

      function getCurrentBatch() {
        return batches.find((b) => b.batch_date === selectedDate) || null;
      }

      function getFilteredPapers(batch) {
        if (!batch) return [];
        const q = query.trim().toLowerCase();
        if (!q) return batch.papers;
        return batch.papers.filter((p) => {
          const hay = (
            p.title + " " + p.arxiv_id + " " + p.summary_zh + " " +
            (p.authors || "") + " " + (p.categories || []).join(" ")
          ).toLowerCase();
          return hay.includes(q);
        });
      }

      function updateToggleAllLabel(batch, filtered) {
        if (!batch || !filtered.length) {
          elToggleAll.textContent = "全部展开";
          return;
        }
        const allOpen = filtered.every((p) => openIds.has(batch.batch_date + "::" + p.arxiv_id));
        elToggleAll.textContent = allOpen ? "全部收起" : "全部展开";
      }

      function render() {
        const batch = getCurrentBatch();
        if (!batch) {
          elSummary.innerHTML = "暂无已收录的每日论文批次。";
          elList.innerHTML = '<div class="empty">暂无数据</div>';
          return;
        }

        elSummary.innerHTML =
          fmtCnDate(batch.batch_date) + "：<strong>" + batch.papers.length + " 篇</strong>相关新论文。";

        const filtered = getFilteredPapers(batch);

        if (initializedBatch !== batch.batch_date && filtered.length > 0) {
          initializedBatch = batch.batch_date;
          openIds.add(batch.batch_date + "::" + filtered[0].arxiv_id);
        }

        updateToggleAllLabel(batch, filtered);

        if (!filtered.length) {
          elList.innerHTML = '<div class="empty">当前搜索条件下没有匹配论文。</div>';
          return;
        }

        elList.innerHTML = filtered.map((p) => {
          const uid = batch.batch_date + "::" + p.arxiv_id;
          const isOpen = openIds.has(uid);
          const url = "https://arxiv.org/abs/" + p.arxiv_id;
          const cats = (p.categories || []).join(", ");
          const noteHtml = p.relevance_note
            ? '<div class="note-box"><strong>入选理由：</strong>' + esc(p.relevance_note) + "</div>"
            : "";
          const authorsHtml = p.authors
            ? '<div class="authors">作者：' + esc(p.authors) + "</div>"
            : "";

          return (
            '<div class="paper-card' + (isOpen ? " open" : "") + '" data-uid="' + esc(uid) + '">' +
              '<button type="button" class="paper-head" aria-expanded="' + (isOpen ? "true" : "false") + '">' +
                '<div class="paper-meta">' +
                  '<div class="paper-title">' + esc(p.title) + "</div>" +
                  '<div class="paper-sub">' +
                    "<span>arXiv " + fmtCnDate(p.batch_date || batch.batch_date) + " 批次</span>" +
                    (cats ? "<span>· " + esc(cats) + "</span>" : "") +
                  "</div>" +
                "</div>" +
                '<span class="chev">▾</span>' +
              "</button>" +
              '<div class="paper-body">' +
                '<div class="arxiv-bar">' +
                  '<span class="arxiv-id">arXiv:' + esc(p.arxiv_id) + "</span>" +
                  '<a class="arxiv-link" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + esc(url) + " ↗</a>" +
                  "<span>公告批次 " + esc(p.batch_date || batch.batch_date) + "</span>" +
                "</div>" +
                '<div class="sec-label">主要内容</div>' +
                '<p class="summary-text">' + esc(p.summary_zh) + "</p>" +
                noteHtml +
                authorsHtml +
              "</div>" +
            "</div>"
          );
        }).join("");

        elList.querySelectorAll(".paper-head").forEach((btn) => {
          btn.addEventListener("click", () => {
            const card = btn.closest(".paper-card");
            const uid = card.getAttribute("data-uid");
            if (openIds.has(uid)) {
              openIds.delete(uid);
              card.classList.remove("open");
              btn.setAttribute("aria-expanded", "false");
            } else {
              openIds.add(uid);
              card.classList.add("open");
              btn.setAttribute("aria-expanded", "true");
            }
            updateToggleAllLabel(batch, filtered);
          });
        });
      }

      elDate.addEventListener("change", () => {
        selectedDate = elDate.value;
        openIds.clear();
        initializedBatch = "";
        render();
      });
      elSearch.addEventListener("input", () => {
        query = elSearch.value || "";
        render();
      });
      elToggleAll.addEventListener("click", () => {
        const batch = getCurrentBatch();
        const filtered = getFilteredPapers(batch);
        if (!batch || !filtered.length) return;
        const allOpen = filtered.every((p) => openIds.has(batch.batch_date + "::" + p.arxiv_id));
        filtered.forEach((p) => {
          const uid = batch.batch_date + "::" + p.arxiv_id;
          if (allOpen) openIds.delete(uid);
          else openIds.add(uid);
        });
        render();
      });

      initDates();
      render();
    })();
  </script>
</body>
</html>
"""


def main() -> int:
    if not DB_PATH.is_file():
        print(f"ERROR: Database file not found: {DB_PATH}", file=sys.stderr)
        return 1

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8")) if CONFIG_PATH.is_file() else {}
    db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    payload = build_payload(db, config)
    json_str = safe_json_for_script(payload)

    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    standalone_html = STANDALONE_TEMPLATE.replace("__JSON_DATA__", json_str)
    STANDALONE_HTML_PATH.write_text(standalone_html, encoding="utf-8")

    data_block = f'<!-- DATA_START -->\n  <script id="papers-data" type="application/json">{json_str}</script>\n  <!-- DATA_END -->\n'
    SNIPPET_PATH.write_text(data_block, encoding="utf-8")

    print(
        json.dumps(
            {
                "status": "rendered",
                "standalone_html": str(STANDALONE_HTML_PATH),
                "artifact_data_block": str(SNIPPET_PATH),
                "total_batches": len(payload.get("batches", [])),
                "latest_batch": payload["batches"][0]["batch_date"] if payload.get("batches") else None,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
