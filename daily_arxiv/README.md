# Daily arXiv 科研论文追踪（Teri 科研仪表板）

本目录保存每日定时任务（日本时间 `Asia/Tokyo` 工作日 12:00）自动抓取、筛选与归档的 arXiv 最新公告论文数据。

## 追踪方向

- **方向 A：引力波数据分析与参数估计**
  - LIGO / Virgo / KAGRA 地面引力波探测器数据、双黑洞并合信号（BBH）
  - GWOSC 公开数据、噪声建模、PSD、白化、似然函数和后验分布
  - 单事件与多事件联合分析、理论模型检验及引力理论约束
- **方向 B：AGN 与电磁对应体**
  - 活动星系核（AGN）及多波段天文观测
  - 引力波事件的电磁对应体、宿主星系与多信使研究
  - 公开巡天数据（ZTF / Rubin LSST / Gaia / DESI 等）
  - 层级贝叶斯、引力波数据族群分析与双黑洞合并起源 AGN 通道
- **方向 C：机器学习、深度学习与贝叶斯推断**
  - Neural Posterior Estimation (NPE) / Simulation-Based Inference (SBI)
  - MCMC、Nested Sampling、后验校准与 Coverage 测试
  - 将机器学习/深度学习应用于引力波、AGN 时序天文学等（过滤纯通用 AI）

## 目录结构

- `config.json`：抓取频道、三大方向定义与 1–5★ 评分标准
- `data/papers_db.json`：历史精选论文主数据库（仅记录有相关新论文的日期）
- `data/state.json`：已处理公告批次与去重状态（含无相关论文的跳过记录）
- `reports/YYYY-MM-DD.md`：每日 Markdown 归档报告
- `dashboard/index.html`：独立离线可打开的暗色交互式仪表板（支持日期切换、方向/星级筛选、折叠卡片、新标签页打开 arXiv 链接）
- `scripts/`：抓取、入库、渲染与 GitHub 增量同步脚本

## 数据来源与许可说明

论文元数据与摘要均来自 arXiv 官方每日公告 RSS（遵循 [arXiv API Terms of Use](https://info.arxiv.org/help/api/index.html)），单篇论文的具体使用许可请以对应 arXiv 页面的版权声明为准。
