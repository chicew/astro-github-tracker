#!/usr/bin/env python3
"""Render the unified Astro & GitHub Daily Tracker interactive HTML dashboard.

Reads reports/YYYY-MM-DD.md and snapshots/YYYY-MM-DD.json under github_tracker/
and builds:
  1. github_tracker/dashboard/index.html (full offline backup with all days)
  2. github_tracker/dashboard/today_entry.tmp (single <script class="day-data"> line
     for the latest or specified --date, for O(1) incremental artifact updates).
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

TRACKER_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = TRACKER_DIR / "reports"
SNAPSHOTS_DIR = TRACKER_DIR / "snapshots"
DASHBOARD_DIR = TRACKER_DIR / "dashboard"
GITHUB_BLOB_BASE = "https://github.com/chicew/astro-github-tracker/blob/main/reports"
JST = ZoneInfo("Asia/Tokyo")
WEEKDAYS_ZH = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def parse_report_entry(rpath: Path) -> dict:
    date_str = rpath.stem
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        weekday = WEEKDAYS_ZH[dt.weekday()]
    except ValueError:
        weekday = ""

    md_text = rpath.read_text(encoding="utf-8")
    lines = md_text.splitlines()
    title = ""
    meta_lines: list[str] = []
    sections_raw: list[tuple[str, list[str]]] = []
    cur_heading: str | None = None
    cur_lines: list[str] = []

    for line in lines:
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            if cur_heading is not None:
                sections_raw.append((cur_heading, cur_lines))
            cur_heading = line[3:].strip()
            cur_lines = []
            continue
        if cur_heading is None:
            meta_lines.append(line)
        else:
            cur_lines.append(line)

    if cur_heading is not None:
        sections_raw.append((cur_heading, cur_lines))

    sections = []
    for idx, (heading, s_lines) in enumerate(sections_raw):
        cleaned = [ln for ln in s_lines if not ln.strip().startswith("*归档位置：")]
        if heading.startswith("一、"):
            key, short = "overview", "一、变化总览"
        elif heading.startswith("二、"):
            key, short = "astro", "二、天文科研 (A)"
        elif heading.startswith("三、"):
            key, short = "systems", "三、GitHub & Rust (B)"
        elif heading.startswith("四、"):
            key, short = "deep_dive", "四、源码导读"
        else:
            key, short = f"sec_{idx}", heading[:16]
        sections.append(
            {
                "key": key,
                "short": short,
                "heading": heading,
                "md": "\n".join(cleaned).strip(),
            }
        )

    meta_md = "\n".join(
        ln for ln in meta_lines if ln.strip() and not re.match(r"^-{3,}$", ln.strip())
    )

    snap_path = SNAPSHOTS_DIR / f"{date_str}.json"
    snap: dict = {}
    if snap_path.exists():
        try:
            snap = json.loads(snap_path.read_text(encoding="utf-8"))
        except Exception:
            snap = {}

    dd = snap.get("deep_dive") or {}
    dd_domain = dd.get("domain") or ""
    dd_repo = dd.get("repo") or ""
    dd_files = dd.get("files") or []
    dd_short = dd_repo.split("/")[-1] if dd_repo else ""

    repos = snap.get("repos") or []
    top_gainer = None
    new_releases = []
    for r in repos:
        d = r.get("diff") or {}
        sd = d.get("stars_delta") or 0
        if sd > 0 and (top_gainer is None or sd > top_gainer["delta"]):
            top_gainer = {"slug": r.get("slug", ""), "delta": sd}
        if d.get("release_changed"):
            rel = r.get("latest_release")
            tag = rel.get("tag") if isinstance(rel, dict) else str(rel or "")
            new_releases.append({"slug": r.get("slug", ""), "tag": tag})

    return {
        "date": date_str,
        "weekday": weekday,
        "title": title or f"每日研报｜{date_str}",
        "meta_md": meta_md,
        "github_url": f"{GITHUB_BLOB_BASE}/{date_str}.md",
        "deep_dive": {
            "domain": dd_domain,
            "repo": dd_repo,
            "short": dd_short,
            "files": dd_files,
        },
        "stats": {
            "top_gainer": top_gainer,
            "new_releases": new_releases,
        },
        "sections": sections,
    }


def entry_to_script_tag(entry: dict) -> str:
    raw = json.dumps(entry, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/json" class="day-data" data-date="{entry["date"]}">{raw}</script>'


HTML_SHELL = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>每日 GitHub &amp; 天文科研前沿追踪</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    body {
      background: var(--background);
      color: var(--foreground);
      font-size: 14px;
      line-height: 1.65;
    }
    .md-h3 {
      font-size: 15px;
      font-weight: 600;
      color: var(--foreground);
      margin-top: 1.2rem;
      margin-bottom: 0.45rem;
      line-height: 1.45;
    }
    .md-h3:first-child { margin-top: 0.15rem; }
    .md-h4 {
      font-size: 14px;
      font-weight: 600;
      color: var(--foreground);
      margin-top: 0.85rem;
      margin-bottom: 0.3rem;
    }
    .md-p { margin: 0.45rem 0; }
    .md-ul { list-style: disc; padding-left: 1.35rem; margin: 0.35rem 0 0.65rem; }
    .md-ol { list-style: decimal; padding-left: 1.45rem; margin: 0.35rem 0 0.65rem; }
    .md-sub-ul { list-style: circle; padding-left: 1.2rem; margin: 0.25rem 0 0.35rem; }
    .md-ul li, .md-ol li { margin: 0.28rem 0; }
    .md-quote {
      border-left: 3px solid var(--primary);
      background: var(--sidebar);
      color: var(--muted-foreground);
      padding: 0.5rem 0.8rem;
      border-radius: 0 0.5rem 0.5rem 0;
      margin: 0.55rem 0;
      font-size: 13px;
    }
    .md-link {
      color: var(--link);
      text-decoration: underline;
      text-underline-offset: 2px;
      word-break: break-word;
    }
    .md-link:hover { opacity: 0.82; }
    .inline-code {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 12.5px;
      background: var(--sidebar);
      border: 1px solid var(--border);
      color: var(--code-foreground);
      padding: 0.06rem 0.32rem;
      border-radius: 0.28rem;
      word-break: break-word;
    }
    .code-block {
      background: var(--sidebar);
      border: 1px solid var(--border);
      border-radius: 0.5rem;
      margin: 0.6rem 0;
      overflow: hidden;
    }
    .code-lang {
      font-size: 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      color: var(--muted-foreground);
      padding: 0.22rem 0.7rem;
      border-bottom: 1px solid var(--border);
    }
    .code-block pre {
      margin: 0;
      padding: 0.7rem;
      overflow-x: auto;
      font-size: 12.5px;
      line-height: 1.5;
      color: var(--code-foreground);
    }
    .table-wrap {
      width: 100%;
      overflow-x: auto;
      margin: 0.65rem 0;
      border: 1px solid var(--border);
      border-radius: 0.5rem;
    }
    .md-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      min-width: 500px;
    }
    .md-table th {
      background: var(--sidebar);
      color: var(--muted-foreground);
      font-weight: 600;
      padding: 0.48rem 0.62rem;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    .md-table td {
      padding: 0.48rem 0.62rem;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
      font-variant-numeric: tabular-nums;
    }
    .md-table tbody tr:last-child td { border-bottom: none; }
    .math-expr {
      font-family: ui-serif, Georgia, Cambria, "Times New Roman", serif;
      font-style: italic;
      padding: 0 0.08rem;
    }
    .math-expr sup, .math-expr sub { font-size: 0.78em; font-style: normal; }
    .delta-pos { color: var(--success); font-weight: 600; font-variant-numeric: tabular-nums; }
    .tag-pill {
      display: inline-flex;
      align-items: center;
      font-size: 12px;
      font-weight: 500;
      padding: 0.08rem 0.42rem;
      border-radius: 9999px;
      border: 1px solid var(--border);
      background: var(--sidebar);
      white-space: nowrap;
    }
    .badge-green { border-color: var(--success); color: var(--success); }
    .badge-blue  { border-color: var(--link); color: var(--link); }
    .badge-amber { border-color: var(--warning); color: var(--warning); }
    .badge-red   { border-color: var(--error); color: var(--error); }
    .nav-btn-active, .tab-active {
      background: var(--primary);
      color: var(--primary-foreground);
      border-color: var(--primary);
    }
    mark.hl {
      background: var(--warning);
      color: var(--background);
      border-radius: 0.2rem;
      padding: 0 0.12rem;
    }
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased m-0 p-0">
  <div class="min-h-screen flex flex-col">
    <header class="sticky top-0 z-20 bg-[var(--card)] border-b border-[var(--border)] px-4 py-2.5">
      <div class="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-2 min-w-0">
          <span class="text-base font-semibold truncate">每日 GitHub &amp; 天文科研追踪</span>
          <span id="total-badge" class="text-xs px-2 py-0.5 rounded-full bg-[var(--sidebar)] border border-[var(--border)] text-[var(--muted-foreground)] whitespace-nowrap"></span>
        </div>
        <div class="flex items-center gap-2">
          <button id="mobile-search-toggle" type="button" class="md:hidden text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] text-[var(--foreground)]">搜索</button>
          <a href="https://github.com/chicew/astro-github-tracker" target="_blank" rel="noopener noreferrer" class="text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] text-[var(--link)] hover:opacity-80 whitespace-nowrap">GitHub 仓库 ↗</a>
        </div>
      </div>
      <div class="md:hidden mt-2.5 space-y-2">
        <div class="flex items-center gap-1.5">
          <button id="m-prev" type="button" class="text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] disabled:opacity-40">← 前一天</button>
          <select id="m-date-select" class="flex-1 min-w-0 text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background)] text-[var(--foreground)]"></select>
          <button id="m-next" type="button" class="text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] disabled:opacity-40">后一天 →</button>
        </div>
        <div id="m-search-box" class="hidden">
          <input id="m-search-input" type="search" placeholder="跨天搜索论文、仓库或关键词…" class="w-full text-xs px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background)] text-[var(--foreground)] placeholder:text-[var(--placeholder)] focus:outline-none focus:border-[var(--primary)]" />
        </div>
      </div>
    </header>

    <div class="flex-1 max-w-7xl w-full mx-auto flex flex-col md:flex-row gap-4 p-3 sm:p-4 min-w-0">
      <aside class="hidden md:flex md:flex-col w-60 shrink-0 gap-3">
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3 space-y-2.5 sticky top-16">
          <input id="d-search-input" type="search" placeholder="跨天搜索（READit、DINGO…）" class="w-full text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background)] text-[var(--foreground)] placeholder:text-[var(--placeholder)] focus:outline-none focus:border-[var(--primary)]" />
          <div class="flex items-center gap-1 text-xs">
            <button data-domain="all" class="domain-btn flex-1 py-1 px-1.5 rounded-md border border-[var(--border)] nav-btn-active">全部</button>
            <button data-domain="research_model" class="domain-btn flex-1 py-1 px-1.5 rounded-md border border-[var(--border)] bg-[var(--sidebar)] text-[var(--muted-foreground)]">🔬 科研</button>
            <button data-domain="systems_framework" class="domain-btn flex-1 py-1 px-1.5 rounded-md border border-[var(--border)] bg-[var(--sidebar)] text-[var(--muted-foreground)]">⚙️ 底层</button>
          </div>
          <div id="date-list" class="space-y-1.5 max-h-[70vh] overflow-y-auto pr-0.5"></div>
          <div id="date-range-footer" class="text-xs text-[var(--muted-foreground)] pt-2 border-t border-[var(--border)]"></div>
        </div>
      </aside>

      <main class="flex-1 min-w-0 space-y-3">
        <section class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 space-y-3">
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div class="min-w-0">
              <h1 id="day-title" class="text-base sm:text-lg font-bold leading-snug"></h1>
              <div id="day-pills" class="mt-2 flex flex-wrap items-center gap-1.5 text-xs"></div>
            </div>
            <div class="flex items-center gap-1.5 shrink-0">
              <button id="d-prev" type="button" class="hidden md:inline-flex text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] hover:opacity-80 disabled:opacity-40">← 前一天</button>
              <button id="d-next" type="button" class="hidden md:inline-flex text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] hover:opacity-80 disabled:opacity-40">后一天 →</button>
              <a id="day-gh-link" href="#" target="_blank" rel="noopener noreferrer" class="text-xs px-2.5 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--sidebar)] text-[var(--link)] hover:opacity-80 whitespace-nowrap">当日原文 ↗</a>
            </div>
          </div>
          <div id="day-meta" class="text-xs"></div>
          <div id="section-tabs" class="flex items-center gap-1.5 overflow-x-auto whitespace-nowrap pt-2 border-t border-[var(--border)] text-xs"></div>
        </section>

        <div id="sections-container" class="space-y-3"></div>
      </main>
    </div>
  </div>

<!-- DAYS_DATA_START -->
__DAYS_SCRIPTS__
<!-- DAYS_DATA_END -->

  <script>
    (function () {
      function escHtml(s) {
        return String(s)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      }

      const LATEX_MAP = [
        [/\\mathrm\{([^}]+)\}/g, "$1"],
        [/\\text\{([^}]+)\}/g, "$1"],
        [/\\mathcal\{([^}]+)\}/g, "$1"],
        [/\\bar\{([^}]+)\}/g, "$1\u0304"],
        [/\\hat\{([^}]+)\}/g, "$1\u0302"],
        [/\\tilde\{([^}]+)\}/g, "$1\u0303"],
        [/\\times/g, "×"], [/\\cdot/g, "·"], [/\\approx/g, "≈"], [/\\simeq/g, "≃"],
        [/\\sim/g, "~"], [/\\gtrsim/g, "≳"], [/\\lesssim/g, "≲"],
        [/\\geq|\\ge/g, "≥"], [/\\leq|\\le/g, "≤"], [/\\neq|\\ne/g, "≠"],
        [/\\pm/g, "±"], [/\\in\b/g, "∈"], [/\\to\b|\\rightarrow/g, "→"], [/\\infty/g, "∞"],
        [/\\sigma/g, "σ"], [/\\Sigma/g, "Σ"], [/\\Delta/g, "Δ"], [/\\delta/g, "δ"],
        [/\\theta/g, "θ"], [/\\alpha/g, "α"], [/\\beta/g, "β"], [/\\gamma/g, "γ"],
        [/\\lambda/g, "λ"], [/\\mu/g, "μ"], [/\\tau/g, "τ"], [/\\pi/g, "π"],
        [/\\omega/g, "ω"], [/\\Omega/g, "Ω"], [/\\odot/g, "☉"], [/\\,|\\ /g, " "]
      ];

      function renderMath(expr) {
        let s = escHtml(expr.trim());
        for (const [re, rep] of LATEX_MAP) s = s.replace(re, rep);
        s = s.replace(/\^\{([^}]+)\}/g, "<sup>$1</sup>");
        s = s.replace(/_\{([^}]+)\}/g, "<sub>$1</sub>");
        s = s.replace(/\^([A-Za-z0-9\-+]+)/g, "<sup>$1</sup>");
        s = s.replace(/_([A-Za-z0-9]+)/g, "<sub>$1</sub>");
        s = s.replace(/\\/g, "");
        return `<span class="math-expr">${s}</span>`;
      }

      const BADGES = {
        "🟢 Python 直接可用": "badge-green",
        "🔵 绿色工具可尝鲜": "badge-blue",
        "🟡 仅看架构思路": "badge-amber",
        "🔴 早期实验暂观望": "badge-red"
      };

      function formatPlain(text) {
        let s = escHtml(text).replace(/\\\$/g, "$");
        s = s.replace(/\*\*(.+?)\*\*/g, '<strong class="font-semibold text-[var(--foreground)]">$1</strong>');
        s = s.replace(/(^|[^*])\*([^*\n]+?)\*(?!\*)/g, "$1<em>$2</em>");
        for (const [label, cls] of Object.entries(BADGES)) {
          s = s.split(label).join(`<span class="tag-pill ${cls}">${label}</span>`);
        }
        s = s.replace(/(\(\+[0-9,]+\))/g, '<span class="delta-pos">$1</span>');
        return s;
      }

      function renderInline(text) {
        const tokens = [];
        const stash = (frag) => {
          const i = tokens.length;
          tokens.push(frag);
          return `\x00T${i}\x00`;
        };
        let s = String(text || "");
        s = s.replace(/`([^`\n]+)`/g, (_, code) => {
          if (BADGES[code]) return stash(`<span class="tag-pill ${BADGES[code]}">${escHtml(code)}</span>`);
          return stash(`<code class="inline-code">${escHtml(code)}</code>`);
        });
        s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, (_, label, url) => {
          return stash(`<a href="${escHtml(url)}" target="_blank" rel="noopener noreferrer" class="md-link">${formatPlain(label)}</a>`);
        });
        s = s.replace(/(^|[^\\])\$([^$\n]+?)(?<!\\)\$/g, (_, pre, expr) => pre + stash(renderMath(expr)));
        s = s.replace(/https?:\/\/[^\s<>)\]]+/g, (url) => {
          return stash(`<a href="${escHtml(url)}" target="_blank" rel="noopener noreferrer" class="md-link">${escHtml(url)}</a>`);
        });
        s = formatPlain(s);
        for (let pass = 0; pass < 3 && s.includes("\x00T"); pass++) {
          s = s.replace(/\x00T(\d+)\x00/g, (_, i) => tokens[Number(i)]);
        }
        return s;
      }

      function splitRow(line) {
        let t = line.trim();
        if (t.startsWith("|")) t = t.slice(1);
        if (t.endsWith("|")) t = t.slice(0, -1);
        return t.split("|").map((c) => c.trim());
      }

      function mdToHtml(md) {
        const lines = String(md || "").split(/\r?\n/);
        const out = [];
        let i = 0;
        const n = lines.length;
        while (i < n) {
          const line = lines[i];
          const trimmed = line.trim();
          if (!trimmed) { i++; continue; }
          if (/^-{3,}$/.test(trimmed)) {
            out.push('<hr class="my-4 border-[var(--border)]" />');
            i++; continue;
          }
          if (trimmed.startsWith("```")) {
            const lang = trimmed.slice(3).trim();
            const buf = [];
            i++;
            while (i < n && !lines[i].trim().startsWith("```")) { buf.push(lines[i]); i++; }
            if (i < n) i++;
            const hdr = lang ? `<div class="code-lang">${escHtml(lang)}</div>` : "";
            out.push(`<div class="code-block">${hdr}<pre><code>${escHtml(buf.join("\n"))}</code></pre></div>`);
            continue;
          }
          const mh = trimmed.match(/^(#{3,4})\s+(.+)$/);
          if (mh) {
            const lvl = mh[1].length;
            out.push(`<h${lvl} class="${lvl === 3 ? "md-h3" : "md-h4"}">${renderInline(mh[2])}</h${lvl}>`);
            i++; continue;
          }
          if (trimmed.startsWith(">")) {
            const qs = [];
            while (i < n && lines[i].trim().startsWith(">")) {
              qs.push(lines[i].trim().replace(/^>\s?/, ""));
              i++;
            }
            out.push(`<blockquote class="md-quote">${qs.filter(Boolean).map(renderInline).join("<br />")}</blockquote>`);
            continue;
          }
          if (trimmed.includes("|") && i + 1 < n && /^\|?[\s:\-|]+\|?$/.test(lines[i + 1].trim()) && lines[i + 1].includes("---")) {
            const headers = splitRow(lines[i]);
            const aligns = splitRow(lines[i + 1]).map((a) =>
              a.endsWith(":") && !a.startsWith(":") ? "text-right" : a.startsWith(":") && a.endsWith(":") ? "text-center" : "text-left"
            );
            i += 2;
            const rows = [];
            while (i < n && lines[i].trim() && lines[i].includes("|")) { rows.push(splitRow(lines[i])); i++; }
            const th = headers.map((h, idx) => `<th class="${aligns[idx] || "text-left"}">${renderInline(h)}</th>`).join("");
            const tb = rows.map((r) => `<tr>${r.map((c, idx) => `<td class="${aligns[idx] || "text-left"}">${renderInline(c)}</td>`).join("")}</tr>`).join("");
            out.push(`<div class="table-wrap"><table class="md-table"><thead><tr>${th}</tr></thead><tbody>${tb}</tbody></table></div>`);
            continue;
          }
          if (/^(\s*)([-*]|\d+\.)\s+/.test(line)) {
            const ordered = /^\s*\d+\.\s+/.test(line);
            const tag = ordered ? "ol" : "ul";
            const items = [];
            while (i < n && /^(\s*)([-*]|\d+\.)\s+/.test(lines[i])) {
              const m = lines[i].match(/^(\s*)([-*]|\d+\.)\s+(.*)$/);
              const indent = m[1].length;
              let content = m[3];
              i++;
              const subs = [];
              while (i < n) {
                const nxt = lines[i];
                if (!nxt.trim()) break;
                const ms = nxt.match(/^(\s+)([-*]|\d+\.)\s+(.*)$/);
                if (ms && ms[1].length > indent) {
                  subs.push(`<li>${renderInline(ms[3])}</li>`);
                  i++; continue;
                }
                if (nxt.startsWith("  ") && !/^\s*([-*]|\d+\.|#|```|>)/.test(nxt)) {
                  content += " " + nxt.trim();
                  i++; continue;
                }
                break;
              }
              items.push(`<li>${renderInline(content)}${subs.length ? `<ul class="md-sub-ul">${subs.join("")}</ul>` : ""}</li>`);
            }
            out.push(`<${tag} class="${ordered ? "md-ol" : "md-ul"}">${items.join("")}</${tag}>`);
            continue;
          }
          const ps = [];
          while (i < n) {
            const cur = lines[i].trim();
            if (!cur || cur.startsWith("#") || cur.startsWith(">") || cur.startsWith("```") || /^-{3,}$/.test(cur) || /^([-*]|\d+\.)\s+/.test(cur)) break;
            ps.push(cur);
            i++;
          }
          out.push(`<p class="md-p">${renderInline(ps.join(" "))}</p>`);
        }
        return out.join("\n");
      }

      // Collect all per-day <script class="day-data"> entries and sort newest-first (dedupe by date)
      const byDate = new Map();
      document.querySelectorAll("script.day-data").forEach((el) => {
        try {
          const obj = JSON.parse(el.textContent);
          if (obj && obj.date && !byDate.has(obj.date)) {
            obj._search = (
              obj.date + " " + obj.title + " " + (obj.deep_dive?.repo || "") + " " +
              (obj.sections || []).map((s) => s.heading + " " + s.md).join(" ")
            ).toLowerCase();
            byDate.set(obj.date, obj);
          }
        } catch (err) {
          console.error("Failed to parse day-data:", err);
        }
      });
      const allDays = Array.from(byDate.values()).sort((a, b) => b.date.localeCompare(a.date));

      const state = {
        selectedDate: allDays.length ? allDays[0].date : null,
        activeTab: "all",
        domainFilter: "all",
        query: ""
      };

      const elTotalBadge = document.getElementById("total-badge");
      const elRangeFooter = document.getElementById("date-range-footer");
      const elDateList = document.getElementById("date-list");
      const elMobileSelect = document.getElementById("m-date-select");
      const elDayTitle = document.getElementById("day-title");
      const elDayPills = document.getElementById("day-pills");
      const elDayMeta = document.getElementById("day-meta");
      const elDayGhLink = document.getElementById("day-gh-link");
      const elTabs = document.getElementById("section-tabs");
      const elContainer = document.getElementById("sections-container");
      const elDSearch = document.getElementById("d-search-input");
      const elMSearch = document.getElementById("m-search-input");

      elTotalBadge.textContent = `共 ${allDays.length} 期研报`;
      if (elRangeFooter && allDays.length) {
        elRangeFooter.textContent = `范围：${allDays[allDays.length - 1].date} 至 ${allDays[0].date}`;
      }

      function domainBadgeInfo(domain) {
        if (domain === "research_model") return { icon: "🔬", label: "科研模型" };
        if (domain === "systems_framework") return { icon: "⚙️", label: "底层框架" };
        return { icon: "📄", label: "源码导读" };
      }

      function getFilteredDays() {
        const q = state.query.trim().toLowerCase();
        return allDays.filter((d) => {
          if (state.domainFilter !== "all" && d.deep_dive?.domain !== state.domainFilter) return false;
          if (q && !d._search.includes(q)) return false;
          return true;
        });
      }

      function renderSidebar() {
        const filtered = getFilteredDays();
        if (filtered.length && !filtered.some((d) => d.date === state.selectedDate)) {
          state.selectedDate = filtered[0].date;
        }
        elDateList.innerHTML = "";
        if (!filtered.length) {
          elDateList.innerHTML = '<div class="text-xs text-[var(--muted-foreground)] py-4 text-center">没有匹配的日期记录</div>';
        } else {
          filtered.forEach((d) => {
            const active = d.date === state.selectedDate;
            const info = domainBadgeInfo(d.deep_dive?.domain);
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = `w-full text-left px-2.5 py-2 rounded-lg border transition ${
              active ? "nav-btn-active" : "bg-[var(--sidebar)] border-[var(--border)] text-[var(--foreground)] hover:opacity-85"
            }`;
            btn.innerHTML = `
              <div class="flex items-center justify-between gap-1">
                <span class="font-mono text-xs font-semibold tabular-nums">${d.date}</span>
                <span class="text-xs ${active ? "opacity-90" : "text-[var(--muted-foreground)]"}">${d.weekday}</span>
              </div>
              <div class="mt-1 flex items-center gap-1 text-xs truncate ${active ? "opacity-95" : "text-[var(--muted-foreground)]"}">
                <span>${info.icon}</span>
                <span class="truncate">${escHtml(d.deep_dive?.short || info.label)}</span>
              </div>
            `;
            btn.addEventListener("click", () => {
              state.selectedDate = d.date;
              renderAll();
              window.scrollTo({ top: 0, behavior: "smooth" });
            });
            elDateList.appendChild(btn);
          });
        }

        elMobileSelect.innerHTML = "";
        filtered.forEach((d) => {
          const info = domainBadgeInfo(d.deep_dive?.domain);
          const opt = document.createElement("option");
          opt.value = d.date;
          opt.textContent = `${d.date} (${d.weekday}) · ${info.icon} ${d.deep_dive?.short || info.label}`;
          if (d.date === state.selectedDate) opt.selected = true;
          elMobileSelect.appendChild(opt);
        });

        const idx = filtered.findIndex((d) => d.date === state.selectedDate);
        const hasOlder = idx >= 0 && idx < filtered.length - 1;
        const hasNewer = idx > 0;
        ["d-prev", "m-prev"].forEach((id) => { const b = document.getElementById(id); if (b) b.disabled = !hasOlder; });
        ["d-next", "m-next"].forEach((id) => { const b = document.getElementById(id); if (b) b.disabled = !hasNewer; });
      }

      function highlightNode(root, query) {
        const q = query.trim();
        if (!q || q.length < 2) return;
        const re = new RegExp(`(${q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "gi");
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
        const nodes = [];
        let node;
        while ((node = walker.nextNode())) {
          if (node.parentElement && !["SCRIPT", "STYLE", "MARK"].includes(node.parentElement.tagName) && re.test(node.nodeValue)) {
            nodes.push(node);
          }
        }
        nodes.forEach((tn) => {
          const span = document.createElement("span");
          span.innerHTML = escHtml(tn.nodeValue).replace(re, '<mark class="hl">$1</mark>');
          tn.parentNode.replaceChild(span, tn);
        });
      }

      function renderReport() {
        const day = allDays.find((d) => d.date === state.selectedDate);
        if (!day) {
          elDayTitle.textContent = "暂无匹配的研报";
          elDayPills.innerHTML = "";
          elDayMeta.innerHTML = "";
          elTabs.innerHTML = "";
          elContainer.innerHTML = '<div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-6 text-center text-xs text-[var(--muted-foreground)]">请调整筛选条件或搜索词</div>';
          return;
        }

        elDayTitle.textContent = day.title;
        elDayGhLink.href = day.github_url;
        elDayMeta.innerHTML = day.meta_md ? mdToHtml(day.meta_md) : "";

        const pills = [];
        const info = domainBadgeInfo(day.deep_dive?.domain);
        if (day.deep_dive?.repo) {
          pills.push(`<span class="px-2 py-0.5 rounded-full bg-[var(--sidebar)] border border-[var(--border)]">${info.icon} 源码导读：<strong>${escHtml(day.deep_dive.repo)}</strong></span>`);
        }
        if (day.stats?.top_gainer) {
          const g = day.stats.top_gainer;
          pills.push(`<span class="px-2 py-0.5 rounded-full bg-[var(--sidebar)] border border-[var(--border)]">🔥 涨幅第一：${escHtml(g.slug.split("/").pop())} <span class="delta-pos">(+${g.delta.toLocaleString()})</span></span>`);
        }
        if (day.stats?.new_releases?.length) {
          const rels = day.stats.new_releases.map((r) => `${r.slug.split("/").pop()} ${r.tag}`).join(" · ");
          pills.push(`<span class="px-2 py-0.5 rounded-full bg-[var(--sidebar)] border border-[var(--border)]">🏷️ 新发布：${escHtml(rels)}</span>`);
        }
        elDayPills.innerHTML = pills.join("");

        const tabs = [{ key: "all", label: "全部模块" }].concat(
          (day.sections || []).map((s) => ({ key: s.key, label: s.short }))
        );
        if (!tabs.some((t) => t.key === state.activeTab)) state.activeTab = "all";
        elTabs.innerHTML = "";
        tabs.forEach((t) => {
          const active = t.key === state.activeTab;
          const b = document.createElement("button");
          b.type = "button";
          b.className = `px-2.5 py-1 rounded-lg border transition shrink-0 ${
            active ? "tab-active font-medium" : "bg-[var(--sidebar)] border-[var(--border)] text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
          }`;
          b.textContent = t.label;
          b.addEventListener("click", () => { state.activeTab = t.key; renderReport(); });
          elTabs.appendChild(b);
        });

        const visible = state.activeTab === "all" ? day.sections : day.sections.filter((s) => s.key === state.activeTab);
        elContainer.innerHTML = visible.map((s) => `
          <article class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-5 min-w-0">
            <h2 class="text-base font-bold pb-2.5 mb-3 border-b border-[var(--border)]">${renderInline(s.heading)}</h2>
            <div class="section-body min-w-0">${mdToHtml(s.md)}</div>
          </article>
        `).join("");

        if (state.query.trim()) highlightNode(elContainer, state.query);
      }

      function renderAll() { renderSidebar(); renderReport(); }

      function stepDay(delta) {
        const filtered = getFilteredDays();
        const idx = filtered.findIndex((d) => d.date === state.selectedDate);
        const nxt = idx + delta;
        if (nxt >= 0 && nxt < filtered.length) {
          state.selectedDate = filtered[nxt].date;
          renderAll();
          window.scrollTo({ top: 0, behavior: "smooth" });
        }
      }

      ["d-prev", "m-prev"].forEach((id) => document.getElementById(id)?.addEventListener("click", () => stepDay(1)));
      ["d-next", "m-next"].forEach((id) => document.getElementById(id)?.addEventListener("click", () => stepDay(-1)));
      elMobileSelect.addEventListener("change", (e) => { state.selectedDate = e.target.value; renderAll(); });
      document.getElementById("mobile-search-toggle")?.addEventListener("click", () => {
        document.getElementById("m-search-box")?.classList.toggle("hidden");
      });

      function onSearch(val) {
        state.query = val;
        if (elDSearch && elDSearch.value !== val) elDSearch.value = val;
        if (elMSearch && elMSearch.value !== val) elMSearch.value = val;
        renderAll();
      }
      elDSearch?.addEventListener("input", (e) => onSearch(e.target.value));
      elMSearch?.addEventListener("input", (e) => onSearch(e.target.value));

      document.querySelectorAll(".domain-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.domainFilter = btn.dataset.domain;
          document.querySelectorAll(".domain-btn").forEach((b) => {
            const isAct = b.dataset.domain === state.domainFilter;
            b.className = `domain-btn flex-1 py-1 px-1.5 rounded-md border ${
              isAct ? "nav-btn-active" : "border-[var(--border)] bg-[var(--sidebar)] text-[var(--muted-foreground)]"
            }`;
          });
          renderAll();
        });
      });

      renderAll();
    })();
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Astro & GitHub Tracker dashboard")
    parser.add_argument("--date", help="Specific YYYY-MM-DD to emit into today_entry.tmp (default: latest)")
    args = parser.parse_args()

    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    report_files = sorted(REPORTS_DIR.glob("20*.md"), reverse=True)
    entries = [parse_report_entry(p) for p in report_files]
    script_tags = [entry_to_script_tag(e) for e in entries]

    full_html = HTML_SHELL.replace("__DAYS_SCRIPTS__", "\n".join(script_tags))
    out_html = DASHBOARD_DIR / "index.html"
    out_html.write_text(full_html, encoding="utf-8")

    # Emit single-day entry for fast O(1) incremental artifact updates
    target_entry = None
    if args.date:
        target_entry = next((e for e in entries if e["date"] == args.date), None)
    elif entries:
        target_entry = entries[0]

    if target_entry:
        (DASHBOARD_DIR / "today_entry.tmp").write_text(
            entry_to_script_tag(target_entry) + "\n", encoding="utf-8"
        )

    print(
        f"Rendered {len(entries)} days ({entries[-1]['date']} .. {entries[0]['date']}) | "
        f"index.html={out_html.stat().st_size:,} bytes | "
        f"today_entry={target_entry['date'] if target_entry else 'none'}"
    )


if __name__ == "__main__":
    main()
