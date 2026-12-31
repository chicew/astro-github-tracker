# 每日 GitHub & 天文科研前沿追踪（GitHub Tracker）

本目录按日本时间（`Asia/Tokyo`, JST）每日 `12:00` 自动采集并归档天文科研重点 GitHub 仓库动态、全站高含金量开源/底层重构项目与每日深度源码导读。

## 追踪内容

1. **今日变化总览**：Watchlist 仓库 24h Star / Fork / Release / Commit 精确增量与新发现重点论文/仓库。
2. **板块 A｜天文科研 & 时域 / 引力波 ML**：聚焦 ZTF / LSST 光变曲线 Transformer（ASTROMER、Astra-CLR、StarEmbed 等）、AGN 耀发检测、Sim-to-Real 验证、以及引力波 SBI / 贝叶斯深度学习（DINGO、BilbyFlow 等）。
3. **板块 B｜全站 GitHub 热点 & Rust / 底层重构风向**：筛选具备工程含金量的前沿开源与底层基础设施项目，并标注上手标签（`🟢` / `🔵` / `🟡` / `🔴`）。
4. **每日 1 篇深度源码导读**：在「科研模型」与「Rust / Python 底层框架」之间每日交替轮换，拆解真实核心源码文件。

## 目录结构

- `reports/YYYY-MM-DD.md`：每日中文深度研报归档（2026-12-21 起）
- `snapshots/YYYY-MM-DD.json`：每日结构化采集快照与 24h 增量 Diff（2026-12-20 起）
- `dashboard/index.html`：独立离线交互式研报看板
- `watchlist.json`：重点监控的 GitHub 仓库与待开源论文清单
- `scripts/`：快照抓取、看板渲染与 GitHub 增量同步脚本
