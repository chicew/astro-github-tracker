# 每周研究大组与作者前沿追踪（Group Tracker）

本目录保存每周定时任务（日本时间 `Asia/Tokyo` 每周六 `13:00`）自动监测与归档的引力波 × 多信使 × 时域光变 / AGN 重点大组与作者进展。

## 追踪范围

1. **地面引力波 AI**：DINGO、ML4GW（Aframe / AMPLFI / DeepClean）、GW-FALCON / AresGW、Peregrine / Swyft、nessai / BilbyFlow、GWSkyNet 等大组与作者。
2. **空间引力波 AI**：LISA-DINGO、LISA Global Fit / SBI（BBHx / FEW / Flow Matching / SlotFlow-Max）、太极 / 天琴 / SHAO 等团队。
3. **引力波电磁对应体**：NMMA / SkyPortal、欧洲千新星 SBI（redback / POSSIS）、AGN 盘内 BBH 耀发与周期性 SMBBH（USTC / Caltech / CUNY）。
4. **ZTF / LSST 光变曲线与 AGN**：ALeRCE / ASTROMER、SNAD（Astra-CLR / READit）、NAOC / 司天（FALCO）、Harvard IAIFI / UIUC / SkAI（AppleCiDEr / ORACLE-2 / StarEmbed）、Fink、LSST AGN（EzTaoX）与 Polymathic AI（AION-1）。

## 目录结构

- `gw_ai_group_tracker.md`：按日期时间戳索引的主汇总文档（含 `2026-12-31` 基础汇总及后续每周六新增归档）
- `updates/YYYY-MM-DD.md`：每周六有新增时的独立按日归档文件（仅在存在新增时生成）
- `watchlist_groups.json`：结构化追踪大组、核心作者、GitHub 组织/仓库与已收录 `known_arxiv_ids` 清单
- `scripts/check_updates.py`：GitHub 组织新仓库、Release 与活跃提交检测脚本
- `scripts/sync_github.py`：增量同步 `group_tracker/` 至 `chicew/astro-github-tracker` 的脚本
