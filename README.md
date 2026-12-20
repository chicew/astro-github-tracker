# 每日 GitHub & 天文科研前沿追踪（Astro & Rust/Systems Tracker）

面向天文系研一 Python 开发者的每日追踪归档库，聚焦**时域天文 / ZTF 光变曲线 Transformer / AGN 耀发检测 / Sim-to-Real 验证 / 引力波 SBI 贝叶斯深度学习**，以及**全站 GitHub 热点与 Rust/底层系统重构风向**。

## 目录结构

| 路径 | 说明 |
| :--- | :--- |
| `profile.md` | 个人背景、当前三大痛点、筛选规则与研报规范 |
| `watchlist.json` | 重点追踪的 GitHub 仓库与 arXiv 待开源论文清单 |
| `scripts/fetch_snapshot.py` | 每日数据采集与增量 Diff 计算脚本（纯 Python 标准库） |
| `scripts/sync_github.py` | 通过 GitHub Git Data REST API 将快照与研报原子同步至本仓库 |
| `snapshots/YYYY-MM-DD.json` | 每日结构化快照（Star/Fork、最新 Release、Commit、论文状态与 Trending） |
| `reports/YYYY-MM-DD.md` | 每日生成的中文深度研报归档 |

## 自动运行计划

- **运行时间**：日本时间（`Asia/Tokyo`, JST）每天 **12:00**
- **首次正式推送**：`2026-12-21`
- **基线快照**：`snapshots/2026-12-20.json`
- **同步机制**：每次任务生成当日快照与中文深度研报后，通过 `scripts/sync_github.py` 自动提交并推送到本仓库 `main` 分支。
