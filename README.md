# Astro Tracker · 天文科研与开源前沿自动追踪

> 面向 **引力波数据分析（地面 / 空间）**、**活动星系核（AGN）耀发与多信使电磁对应体**、**时域天文（ZTF / LSST）机器学习** 与 **前沿开源工程** 的自动化追踪归档库。

本仓库由 **3 条独立定时追踪管线** 持续维护（所有时间戳均采用东京时间 `Asia/Tokyo`, JST）。打开首页即可直接按日期跳转至任意方向的更新报告，无需逐层翻找文件夹。

**快速导航**：[最新一期直达](#latest) ｜ [① 每日 GitHub 与源码导读](#github-tracker) ｜ [② 每日 arXiv 论文精选](#daily-arxiv) ｜ [③ 每周研究大组动态](#group-tracker) ｜ [仓库目录结构](#structure)

---

<a id="latest"></a>
## ⚡ 最新一期直达

<!-- LATEST_SUMMARY_START -->
| 追踪方向 | 更新频率（JST） | 最新时间戳 | 直达最新内容 | 模块入口 |
| :--- | :--- | :--- | :--- | :--- |
| **① 每日 GitHub & 天文科研前沿** | 每天 `12:00` | [`2027-01-02`](github_tracker/reports/2027-01-02.md) | [阅读 2027-01-02 研报](github_tracker/reports/2027-01-02.md)（导读：科研模型 · `snad-space/astra-infer`） | [说明](github_tracker/README.md) · [看板](github_tracker/dashboard/index.html) |
| **② 工作日每日 arXiv 精选** | 工作日 `12:00` | [`2026-12-31`](daily_arxiv/reports/2026-12-31.md) | [阅读 2026-12-31 精选（3 篇）](daily_arxiv/reports/2026-12-31.md) | [说明](daily_arxiv/README.md) · [看板](daily_arxiv/dashboard/index.html) |
| **③ 每周研究大组与作者追踪** | 每周六 `13:00` | [`2027-01-02`](group_tracker/updates/2027-01-02.md) | [查看 2027-01-02 周报](group_tracker/updates/2027-01-02.md) | [说明](group_tracker/README.md) · [主文档](group_tracker/gw_ai_group_tracker.md) |
<!-- LATEST_SUMMARY_END -->

---

<a id="github-tracker"></a>
## 🛰️ 方向一：每日 GitHub & 天文科研前沿追踪

聚焦重点天文 ML 仓库（`ASTROMER`、`Astra-CLR`、`StarEmbed`、`DINGO`、`BilbyFlow` 等）24h 变化、待开源论文进展、全站高含金量开源/Rust 底层重构热点，以及每日 1 篇真实源码深度导读。

- 目录：[github_tracker/](github_tracker/) ｜ 模块说明：[github_tracker/README.md](github_tracker/README.md) ｜ 监控清单：[watchlist.json](github_tracker/watchlist.json) ｜ 离线交互看板：[dashboard/index.html](github_tracker/dashboard/index.html)

<!-- INDEX_GITHUB_TRACKER_START -->
| 时间戳（点击直达） | 当日深度源码导读 | 对应文件 |
| :--- | :--- | :--- |
| [**`2027-01-02`**](github_tracker/reports/2027-01-02.md) (周六) | 科研模型 · `snad-space/astra-infer` | [研报](github_tracker/reports/2027-01-02.md) · [JSON 快照](github_tracker/snapshots/2027-01-02.json) |
| [**`2027-01-01`**](github_tracker/reports/2027-01-01.md) (周五) | 底层框架 · `storytold/gridcraft` | [研报](github_tracker/reports/2027-01-01.md) · [JSON 快照](github_tracker/snapshots/2027-01-01.json) |
| [**`2026-12-31`**](github_tracker/reports/2026-12-31.md) (周四) | 科研模型 · `LiamCPinchbeck/BilbyFlow` | [研报](github_tracker/reports/2026-12-31.md) · [JSON 快照](github_tracker/snapshots/2026-12-31.json) |
| [**`2026-12-30`**](github_tracker/reports/2026-12-30.md) (周三) | 底层框架 · `google/langextract` | [研报](github_tracker/reports/2026-12-30.md) · [JSON 快照](github_tracker/snapshots/2026-12-30.json) |
| [**`2026-12-29`**](github_tracker/reports/2026-12-29.md) (周二) | 科研模型 · `dingo-gw/dingo` | [研报](github_tracker/reports/2026-12-29.md) · [JSON 快照](github_tracker/snapshots/2026-12-29.json) |
| [**`2026-12-28`**](github_tracker/reports/2026-12-28.md) (周一) | 底层框架 · `asterinas/asterinas` | [研报](github_tracker/reports/2026-12-28.md) · [JSON 快照](github_tracker/snapshots/2026-12-28.json) |
| [**`2026-12-27`**](github_tracker/reports/2026-12-27.md) (周日) | 科研模型 · `skai-institute/StarEmbed` | [研报](github_tracker/reports/2026-12-27.md) · [JSON 快照](github_tracker/snapshots/2026-12-27.json) |
| [**`2026-12-26`**](github_tracker/reports/2026-12-26.md) (周六) | 底层框架 · `Koimsurai/Arke` | [研报](github_tracker/reports/2026-12-26.md) · [JSON 快照](github_tracker/snapshots/2026-12-26.json) |
| [**`2026-12-25`**](github_tracker/reports/2026-12-25.md) (周五) | 科研模型 · `astromer-science/multiband-astromer` | [研报](github_tracker/reports/2026-12-25.md) · [JSON 快照](github_tracker/snapshots/2026-12-25.json) |
| [**`2026-12-24`**](github_tracker/reports/2026-12-24.md) (周四) | 底层框架 · `Ray-lea/Argus` | [研报](github_tracker/reports/2026-12-24.md) · [JSON 快照](github_tracker/snapshots/2026-12-24.json) |
| [**`2026-12-23`**](github_tracker/reports/2026-12-23.md) (周三) | 科研模型 · `TorshaMajumder/astra` | [研报](github_tracker/reports/2026-12-23.md) · [JSON 快照](github_tracker/snapshots/2026-12-23.json) |
| [**`2026-12-22`**](github_tracker/reports/2026-12-22.md) (周二) | 底层框架 · `zed-industries/gpui` | [研报](github_tracker/reports/2026-12-22.md) · [JSON 快照](github_tracker/snapshots/2026-12-22.json) |

<details>
<summary>展开查看更早归档（共 1 期）</summary>

| 时间戳（点击直达） | 当日深度源码导读 | 对应文件 |
| :--- | :--- | :--- |
| [**`2026-12-21`**](github_tracker/reports/2026-12-21.md) (周一) | 科研模型 · `astromer-science/main-code` | [研报](github_tracker/reports/2026-12-21.md) · [JSON 快照](github_tracker/snapshots/2026-12-21.json) |

</details>
<!-- INDEX_GITHUB_TRACKER_END -->

---

<a id="daily-arxiv"></a>
## 📄 方向二：工作日每日 arXiv 论文精选

抓取 arXiv 官方每日公告（`gr-qc`、`astro-ph.HE/GA/IM/CO`），高信噪比筛选引力波数据分析、AGN 耀发与电磁对应体以及直接服务上述方向的 ML / 贝叶斯推断核心论文；无相关新论文的日期不生成空白报告。

- 目录：[daily_arxiv/](daily_arxiv/) ｜ 筛选规则与说明：[daily_arxiv/README.md](daily_arxiv/README.md) ｜ 论文数据库：[papers_db.json](daily_arxiv/data/papers_db.json) ｜ 离线交互看板：[dashboard/index.html](daily_arxiv/dashboard/index.html)

<!-- INDEX_DAILY_ARXIV_START -->
| 时间戳（点击直达） | 精选篇数 | 当期焦点 |
| :--- | :--- | :--- |
| [**`2026-12-31`**](daily_arxiv/reports/2026-12-31.md) (周四) | 3 篇 | Rapid Gravitational-Wave Inference with Batched Parallel Tempering 等 3 篇 |
| [**`2026-12-30`**](daily_arxiv/reports/2026-12-30.md) (周三) | 4 篇 | Differentiable, GPU-accelerated surrogates of time-domain gravitation... 等 4 篇 |
| [**`2026-12-29`**](daily_arxiv/reports/2026-12-29.md) (周二) | 4 篇 | Search for a Gravitational-Wave Background with Gaia DR4 Quasar Epoch... 等 4 篇 |
| [**`2026-12-25`**](daily_arxiv/reports/2026-12-25.md) (周五) | 6 篇 | Fractional Bayes Factor in Gravitational-Wave Model Comparisons 等 6 篇 |
<!-- INDEX_DAILY_ARXIV_END -->

---

<a id="group-tracker"></a>
## 🧭 方向三：每周研究大组与作者前沿追踪

按 **地面引力波 AI / 空间引力波 AI / 引力波电磁对应体 / ZTF & LSST 光变曲线与 AGN** 四大方向维护核心大组、作者与开源生态基线，每周六检测新增论文、新开源仓库与重要 Release（无新增不写空白记录）。

- 目录：[group_tracker/](group_tracker/) ｜ 追踪范围说明：[group_tracker/README.md](group_tracker/README.md) ｜ 完整汇总主文档：[gw_ai_group_tracker.md](group_tracker/gw_ai_group_tracker.md) ｜ 大组清单：[watchlist_groups.json](group_tracker/watchlist_groups.json)

<!-- INDEX_GROUP_TRACKER_START -->
| 时间戳（点击直达） | 类型 | 覆盖内容 | 对应文件 |
| :--- | :--- | :--- | :--- |
| [**`2027-01-02`**](group_tracker/updates/2027-01-02.md) (周六) | 每周增量更新 | 四大研究方向大组与作者本周新增论文 / 新开源仓库 | [独立周报](group_tracker/updates/2027-01-02.md) · [主汇总锚点](group_tracker/gw_ai_group_tracker.md#2027-01-02) |
| [**`2026-12-31`**](group_tracker/gw_ai_group_tracker.md#2026-12-31) (周四) | 基础汇总 | 地面引力波 AI / 空间引力波 AI / 电磁对应体 / ZTF-LSST 光变与 AGN 四大方向核心大组基线 | [主汇总 #2026-12-31](group_tracker/gw_ai_group_tracker.md#2026-12-31) |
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
