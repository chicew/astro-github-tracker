# 天文科研与 GitHub 前沿自动追踪库（Astro Tracker）

面向引力波、活动星系核（AGN）、多信使电磁对应体与时域天文（ZTF / LSST）研究方向的自动化追踪归档库，统一管理 **3 类定时追踪任务**（均以东京时间 `Asia/Tokyo`, JST 为准）：

## 追踪内容总览（3 大类型）

| 序号 | 追踪类型 | 运行频率（JST） | 归档位置 | 核心覆盖范围 |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **每日 GitHub & 天文科研前沿追踪** | 每天 `12:00` | `reports/`、`snapshots/`、`dashboard/`、`watchlist.json` | 追踪重点天文 ML 仓库（ASTROMER、Astra-CLR、StarEmbed、DINGO、BilbyFlow 等）Star/Release/Commit 变化、待开源论文动态、全站 GitHub / Rust 底层重构热点及每日 1 篇深度源码导读。 |
| **2** | **工作日每日 arXiv 精选论文追踪** | 周一至周五 `12:00` | `daily_arxiv/` | 抓取 arXiv 官方最新公告（`gr-qc`、`astro-ph.HE/GA/IM/CO`），高信噪比筛选地面/空间引力波数据分析、AGN 耀发与电磁对应体、以及直接服务上述方向的 ML / 贝叶斯推断核心论文，按日期归档并生成离线交互式仪表板。 |
| **3** | **每周研究大组与作者前沿追踪** | 每周六 `13:00` | `group_tracker/` | 按「方向 × 研究大组 × 时间线」维护地面引力波 AI、空间引力波 AI、引力波电磁对应体、ZTF/LSST 光变曲线与 AGN 四大方向核心大组基线（`2026-12-31`），每周六按日期时间戳增量更新新增论文、代码仓库与方向动态。 |

---

## 目录结构

| 路径 | 所属模块 | 说明 |
| :--- | :--- | :--- |
| `profile.md` | 1. 每日 GitHub 追踪 | 个人研究定位、追踪偏好与研报规范 |
| `watchlist.json` | 1. 每日 GitHub 追踪 | 重点监控的 GitHub 仓库与待开源论文清单 |
| `snapshots/YYYY-MM-DD.json` | 1. 每日 GitHub 追踪 | 每日结构化快照与 24h 增量 Diff |
| `reports/YYYY-MM-DD.md` | 1. 每日 GitHub 追踪 | 每日中文深度研报归档（含源码导读） |
| `dashboard/index.html` | 1. 每日 GitHub 追踪 | 独立离线交互式研报看板 |
| `daily_arxiv/README.md` | 2. 每日 arXiv 追踪 | arXiv 精选范围、排除规则与目录说明 |
| `daily_arxiv/reports/YYYY-MM-DD.md` | 2. 每日 arXiv 追踪 | 工作日精选 arXiv 论文按日归档（仅记录有新增日期） |
| `daily_arxiv/dashboard/index.html` | 2. 每日 arXiv 追踪 | 独立离线 arXiv 科研仪表板 |
| `group_tracker/README.md` | 3. 每周大组追踪 | 四大方向大组追踪范围与目录说明 |
| `group_tracker/gw_ai_group_tracker.md` | 3. 每周大组追踪 | 按日期时间戳索引的大组基线汇总与每周增量主文档 |
| `group_tracker/updates/YYYY-MM-DD.md` | 3. 每周大组追踪 | 每周六有新增时的按日独立归档 |
| `group_tracker/watchlist_groups.json` | 3. 每周大组追踪 | 四大方向大组、核心作者、GitHub 组织/仓库与去重状态 |

---

## 同步与隔离说明

三类任务均通过 GitHub Git Data REST API（`base_tree` 增量模式）自动提交至 `main` 分支，各自独立维护对应目录前缀（根目录、`daily_arxiv/`、`group_tracker/`），互不覆盖。
