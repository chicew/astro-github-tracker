# Daily arXiv 科研论文追踪（Teri 科研仪表板）

本目录保存每日定时任务（日本时间 `Asia/Tokyo` 工作日 12:00）自动抓取、精选与归档的 arXiv 最新公告论文数据。不再区分星等与分类，只保留高相关核心论文。

## 精选范围

- **引力波数据分析（地面与空间）**：LIGO/Virgo/KAGRA/ET/CE、LISA/太极/天琴及 PTA 引力波背景数据分析方法（噪声建模、PSD、白化、似然与后验、波形代理、参数估计、搜寻统计量、GWTC 族群层级贝叶斯推断与 AGN 起源通道）。
- **AGN flare 与引力波电磁对应体**：重复核区耀发 / AGN flare / 核区瞬变源（TDE 等）、去宿主光变曲线与多信使快速后随（ZTF / Rubin LSST / Gaia DR4 / WFST 等公开巡天）。
- **直接服务于上述方向的 ML / 贝叶斯推断方法**：NPE / SBI、MCMC、Nested Sampling、后验校准、缺测巡天概率异常检测等。

## 明确排除

- 超越广义相对论 / 修正引力 / 额外偏振 / 毛发黑洞 / 参数化非广相偏离检验。
- 非耀发、非电磁对应体的常规 AGN / 类星体观测（如高红移宿主星系 IFU、静态光谱/SED、EBL 吸收、GRMHD 模拟等）。
- 与引力波数据分析或 AGN flare 时域无关的通用 AI / 天文 ML（如黑洞吸积临界点求解、常规 photo-z 集成等）。
- 边缘相关、纯理论推导或低优先级论文（原 3★ 及以下直接过滤）。

## 目录结构

- `config.json`：抓取频道与精简筛选规则
- `data/papers_db.json`：历史精选论文主数据库（仅记录有相关新论文的日期）
- `data/state.json`：已处理公告批次与去重状态
- `reports/YYYY-MM-DD.md`：每日 Markdown 归档报告
- `dashboard/index.html`：独立离线可打开的暗色交互式仪表板（支持日期切换、搜索、折叠卡片、新标签页打开 arXiv 链接）
- `scripts/`：抓取、入库、渲染与 GitHub 增量同步脚本

## 数据来源与许可说明

论文元数据与摘要均来自 arXiv 官方每日公告 RSS（遵循 [arXiv API Terms of Use](https://info.arxiv.org/help/api/index.html)），单篇论文的具体使用许可请以对应 arXiv 页面的版权声明为准。
