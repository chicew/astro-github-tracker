# 引力波 × 多信使 × 时域光变 / AGN 研究大组追踪

- **追踪频率**：每周六 `13:00 JST`（东京时间 `Asia/Tokyo`）
- **GitHub 归档**：[`chicew/astro-github-tracker/group_tracker/gw_ai_group_tracker.md`](https://github.com/chicew/astro-github-tracker/blob/main/group_tracker/gw_ai_group_tracker.md)

## 时间戳索引

| 日期（JST） | 类型 | 快速跳转 |
| :--- | :--- | :--- |
<!-- INDEX_START -->
| `2027-01-02` | 每周更新（+5 项） | [查看 2027-01-02](#2027-01-02) |
| `2026-12-31` | 基础汇总 | [查看 2026-12-31](#2026-12-31) |
<!-- INDEX_END -->

---

<!-- UPDATES_START -->
<a id="2027-01-02"></a>
## 2027-01-02

| 时间 | 方向 / 组 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-28 | 方向四 / 4.7 | **MPS Born Machine** | [Quantum-inspired tensor networks for incomplete multi-band surveys (arXiv:2612.45019)](https://arxiv.org/abs/2612.45019) | — | 连续特征矩阵乘积态（MPS）+ 精确 POVM 边际化处理缺波段、异方差噪声与上限数据，在近 3 亿源（Gaia DR4 / ZTF / 2026 Rubin LSST 警报 / Euclid DR1）上高效做零样本异常与稀有瞬变（TDE、SLSN-I、千新星）发现。 |
| 2026-12-22 | 方向二 / 2.2（兼 1.4） | **LISA-Falcon** | [Distributed sequential SBI for MBHBs (arXiv:2612.37416)](https://arxiv.org/abs/2612.37416) | [lisa-falcon/falcon-mbhb-sbi](https://github.com/lisa-falcon/falcon-mbhb-sbi) / [mbhb-ns](https://github.com/lisa-falcon/mbhb-ns) | Christoph Weniger 等提出分布式截断序列 Flow Matching 推断管线，以 SVD 与特征 Token 压缩 LISA MBHB 数据，在 Radler 与 100 组注入上与嵌套采样高度一致，并扩展至 2–3 个重叠 MBHB 联合推断。 |
| 2026-12-18 | 方向二 / 2.2（兼方向三） | **HERON (6-Harmonics)** | [How LISA can guide telescopes before massive black holes merge (arXiv:2612.29942)](https://arxiv.org/abs/2612.29942) | [asasli/heron](https://github.com/asasli/heron) | Sasli / Coughlin / Katz / Ford / McKernan / Stergioulas 等将 HERON 扩展至 6 阶谐波，并合前 6 小时 90% 天区从 316 缩至 32 deg²（Rubin 指向从 29 减至 4 个），结合 10⁶ 条模拟类星体光变评估 Argus / Rubin / NewAthena 协同寻源。 |
| 2026-12-16 | 方向三 / 3.1（兼 4.4） | **Rubin S251112cm ToO** | [Vera C. Rubin Observatory follow-up of S251112cm (arXiv:2612.27087)](https://arxiv.org/abs/2612.27087) | — | Anand / Bulla / Andreoni / Coughlin / Narayan 等完成 Rubin 对 LVK 亚太阳质量候选体 S251112cm 的首次大视场深度后随（~800 deg²、~35% 天图、g~24.4 / i~23.6），从约 870 万 DiaObjects 筛出 ~70+9 候选体，未发现对应体并排除 45–75% 所考千新星模型。 |
| 2026-12-16 | 方向二 / 2.2 | **HERON** | [LISA as a continuous early-warning instrument (arXiv:2612.25668)](https://arxiv.org/abs/2612.25668) | [asasli/heron](https://github.com/asasli/heron) | 结合盲匹配滤波、规范化流与去除前景双星后的 MCMC 精修，在存在银河系前景的 Sangria 类基准上单 GPU 约 10 分钟完成 MBHB 并合前定位（并合前 24h 为 48.9 deg² → 6h 为 9.9 deg²）。 |
<!-- UPDATES_END -->

<a id="2026-12-31"></a>
## 2026-12-31

### 方向一：地面引力波 AI

#### 1.1 DINGO 联合组
- **核心作者 / 机构**：Bernhard Schölkopf, Alessandra Buonanno, Jonathan Gair, Jakob H. Macke, Stephen R. Green, Maximilian Dax, Annalena Kofler（MPI-IS Tübingen / AEI Potsdam / ETH Zurich / Nottingham）

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2021-06 | **DINGO** | [Real-time GW science with NPE (arXiv:2106.12594, PRL)](https://arxiv.org/abs/2106.12594) | [dingo-gw/dingo](https://github.com/dingo-gw/dingo) | 基于条件规范化流（NPE）与群等变设计，将 BBH 参数估计压缩至分钟/秒级。 |
| 2024-07 | **DINGO-BNS** | [Real-time inference for BNS mergers (arXiv:2407.09602, Nature 2025)](https://arxiv.org/abs/2407.09602) | [dingo-gw/binary-neutron-star-demo](https://github.com/dingo-gw/binary-neutron-star-demo) | 事件自适应压缩长时 BNS 信号，1 秒内完成参数估计与并合前预警定位。 |
| 2025-12 | **DINGO-T1** | [Flexible GW PE with Transformers (arXiv:2512.02968, PRL/PRD 2026)](https://link.aps.org/doi/10.1103/n3ld-b4wv) | [dingo-gw/dingo-T1](https://github.com/dingo-gw/dingo-T1) | 用 Transformer 编码器替代 ResNet，单模型适配不同探测器组合、频段与缺测。 |
| 2026-05 | **DINGO-Pop** | [End-to-End Population Inference (arXiv:2605.11274)](https://arxiv.org/abs/2605.11274) | [dingo-gw/dingo](https://github.com/dingo-gw/dingo) | 基于 Transformer + 神经样条流，直接从应变数据端到端推断可变规模星族参数。 |
| 2026-12 | **DINGO-Unchained** | [Robust neural inference via test-time adaptation (arXiv:2612.31042)](https://arxiv.org/abs/2612.31042) | [dingo-gw/dingo](https://github.com/dingo-gw/dingo) | 无链似然边缘化与测试时训练（TTT），重要性采样效率提升 10 倍以上，支持高 SNR/偏心率/glitch 联合推断。 |

#### 1.2 MIT / UMN / NSF A3D3 多信使 AI 组
- **核心作者 / 机构**：Erik Katsavounidis (MIT), Michael W. Coughlin (UMN), Philip Harris (MIT), Ethan Marx, William Benoit, Deep Chatterjee, Alec Gunny

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2024-03 | **Aframe** | [ML pipeline for real-time GW detection (arXiv:2403.18661, PRD 2025)](https://arxiv.org/abs/2403.18661) | [ML4GW/aframe](https://github.com/ML4GW/aframe) | 1D-ResNet 实时引力波搜寻管线，首个在 LVK O4 上线实测捕获多个 BBH 的 AI 检测器（O3 评测 [arXiv:2505.21261](https://arxiv.org/abs/2505.21261)）。 |
| 2024-07 | **AMPLFI** | [Rapid LFI for CBCs (arXiv:2407.19048, MLST 2024; PRD 2026)](https://link.aps.org/doi/10.1103/llm2-4qs4) | [ML4GW/amplfi](https://github.com/ML4GW/amplfi) | 衔接 Aframe 的无似然流模型实时参数估计与天区定位，端到端警报延迟约 6 秒。 |
| 2025-01 | **Coherence DeepClean** | [Autonomous denoising of GW data (arXiv:2501.04883)](https://arxiv.org/abs/2501.04883) | [ML4GW/DeepClean](https://github.com/ML4GW/DeepClean) | 利用辅助通道相干监测与神经网络自动扣除线谱和宽带非线性噪声，提升 BNS 探测距离。 |
| 2026-07 | **Aframe-BNS** | [AI-enabled GW searches for BNS (arXiv:2607.01372)](https://arxiv.org/abs/2607.01372) | [ML4GW/aframe](https://github.com/ML4GW/aframe) | 通过外差压缩将 Aframe 扩展至长时 BNS 信号，单 GPU 达到与匹配滤波相当灵敏度。 |

#### 1.3 塞萨洛尼基 AUTH & 约阿尼纳大学组
- **核心作者 / 机构**：Nikolaos Stergioulas, Grigorios Papigkiotis, Georgios Vardakas, Aristidis Likas, Alexandra E. Koloniari

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2024-07 | **AresGW** | [AresGW O3 Search (arXiv:2407.07820, MLST 2025; arXiv:2509.05283)](https://arxiv.org/abs/2407.07820) | [vivinousi/gw-detection-deep-learning](https://github.com/vivinousi/gw-detection-deep-learning) | 1D ResNet-54 + 自适应归一化（DAIN）用于双探测器 BBH 检测与真实 O3 灵敏度评测。 |
| 2026-02 | **GW-FALCON** | [Feature-driven DL for 3G Early Warning (arXiv:2602.15073)](https://arxiv.org/abs/2602.15073) | — | 面向 ET/CE 单探测器的特征驱动深度学习 BNS/NSBH 早期预警分类框架。 |
| 2026-11 | **SNR Emulator** | [Staged-Attention SNR Emulator (arXiv:2611.05309)](https://arxiv.org/abs/2611.05309) | — | 基于分阶段注意力机制快速仿真含进动与高阶模波形的最优 SNR，服务层级星族分析。 |
| 2026-12 | **GW-FALCON II** | [Network Early Detection & Time-to-Merger (arXiv:2612.08908)](https://arxiv.org/abs/2612.08908) | — | 扩展至 ET+CE 多探测器网络协同预警，并结合回归网络高精度估计剩余并合时间。 |

#### 1.4 荷兰 Nikhef / GRAPPA & 格拉斯哥 / 澳洲采样与 NPE 组
- **核心作者 / 机构**：Christoph Weniger, Samaya Nissanke, Chris Van Den Broeck, Uddipta Bhardwaj；Chris Messenger, Ik Siong Heng, Michael J. Williams；Liam C. Pinchbeck

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2021–2025 | **nessai / nessai-gw** | [Nested Sampling with AI & SMC validation (MNRAS 2025)](https://academic.oup.com/mnras/article/543/2/1479/8246654) | [mj-will/nessai-gw](https://github.com/mj-will/nessai-gw) | 用规范化流加速嵌套采样，已成 LVK 与 LISA 精确贝叶斯采样的常用引擎。 |
| 2023-04 | **Peregrine / Swyft** | [Sequential SBI for GW signals (arXiv:2304.02035, PRD)](https://arxiv.org/abs/2304.02035) | [PEREGRINE-GW/peregrine](https://github.com/PEREGRINE-GW/peregrine) / [undark-lab/swyft](https://github.com/undark-lab/swyft) | 基于截断边缘神经比率估计（TMNRE）的序列 SBI 框架，另含 SGWB 工具 [saqqara](https://github.com/PEREGRINE-GW/saqqara)。 |
| 2026-09 | **BilbyFlow** | [BilbyFlow: NPE in Bilby ecosystem (arXiv:2609.00766, ApJS 2026)](https://arxiv.org/abs/2609.00766) | [LiamCPinchbeck/BilbyFlow](https://github.com/LiamCPinchbeck/BilbyFlow) | 集成于 Bilby 生态的易用引力波 NPE 框架，降低流模型训练与验证门槛。 |

#### 1.5 UBC / Caltech & Argonne / 博洛尼亚组
- **核心作者 / 机构**：Jess McIver, Miriam Cabero, Ashish Mahabal；Eliu A. Huerta (Argonne/UChicago)；Elena Cuoco (Bologna/EGO/EuCAIF)；Vicky Kalogera (Northwestern SkAI)

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2020–2025 | **GWSkyNet** | [Real/Noise GW Candidate Classifier (ApJL / PRD)](https://github.com/GWML/GWSkyNet) | [GWML/GWSkyNet](https://github.com/GWML/GWSkyNet) | 基于公开 BAYESTAR 天图区分真实天体事件与仪器 glitch，辅助光学后随决策。 |
| 2025-12 | **Lightweight GW-AI** | [Practical Study of Lightweight Neural GW Detection (arXiv:2512.12513)](https://arxiv.org/abs/2512.12513) | — | Eliu Huerta 组轻量级引力波神经网络检测、高阶模时空图 AI 及多信使联邦响应（RADAR）系列工作。 |
| 持续 | **ML4GW / G2net / EuCAIF** | [Gravitational Wave Science with ML (Elena Cuoco)](https://www.elenacuoco.com/about/) | — | 围绕 Virgo 与 ET 的小波+深度学习降噪、glitch 分类与异常检测生态。 |

---

### 方向二：空间引力波 AI

#### 2.1 LISA-DINGO & 米兰比可卡 / AEI 联合组
- **核心作者 / 机构**：Davide Gerosa, Alice Spadaro, Riccardo Buscicchio (Milano-Bicocca), Jonathan Gair (AEI), Stephen R. Green (Nottingham)

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-03 | **DINGO-LISA** | [Accurate & efficient SBI for MBHBs with LISA (arXiv:2603.20431, PRD 2026)](https://arxiv.org/abs/2603.20431) | [AliSword/dingo-lisa](https://github.com/AliSword/dingo-lisa) | 将 DINGO 迁移至 LISA 大质量黑洞双星（含高阶模），1 分钟内产出 2 万后验样本并用重要性采样校准。 |

#### 2.2 欧洲 / NASA / 奥克兰 LISA Global Fit & SBI 组
- **核心作者 / 机构**：Michael L. Katz (NASA MSFC), Stanislav Babak, Sylvain Marsat, Natalia Korsakova, Enrico Barausse, Roberto Trotta, Matthew C. Edwards

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 持续 | **LISA GPU 工具链** | [BBHx / fastlisaresponse / FEW (arXiv:2204.06633 等)](https://arxiv.org/abs/2204.06633) | [mikekatz04/BBHx](https://github.com/mikekatz04/BBHx) / [lisa-on-gpu](https://github.com/mikekatz04/lisa-on-gpu) / [FastEMRIWaveforms](https://github.com/BlackHolePerturbationToolkit/FastEMRIWaveforms) | 毫秒级 GPU 波形与 LISA 响应计算基础设施，空间引力波 AI/SBI 仿真训练底层标准。 |
| 2025-03 | **LISA Blind Separation** | [Deep source separation of overlapping LISA signals (arXiv:2503.10398, PRR)](https://arxiv.org/abs/2503.10398) | — | 采用编解码深度架构对 LISA 重叠引力波信号进行盲源分离。 |
| 2025-06 | **DWD Population SBI** | [SBI population inference of LISA Galactic binaries (arXiv:2506.22543, PRD)](https://arxiv.org/abs/2506.22543) | — | 绕过传统 Global Fit，直接用规范化流从频域应变推断银河系双白矮星整体星族参数。 |
| 2025-12 | **WDM Flow-Matching** | [Wavelet-domain flow-matching for gapped LISA (arXiv:2512.18290)](https://arxiv.org/abs/2512.18290) | — | WDM 小波 + CNN-Transformer + Flow Matching 解决 LISA 数据缺口导致的频域似然失效。 |
| 2026-11 | **LISA SGWB SBI** | [Neural Separation & SBI-Guided LISA SGWB (arXiv:2611.35080)](https://arxiv.org/abs/2611.35080) | — | 神经网络分离仪器噪声与背景后用 SBI 引导精确似然采样，似然计算减少 15–60 倍。 |
| 2026-12 | **SlotFlow-Max** | [Amortizing Source Discovery in LISA Global Fit (arXiv:2612.30837)](https://arxiv.org/abs/2612.30837) | — | 在 LISA 全局拟合中实现摊销式多源自动发现与参数初始化。 |
| 2026-12 | **HERON** | [LISA as a continuous early-warning instrument (arXiv:2612.25668)](https://arxiv.org/abs/2612.25668) | [asasli/heron](https://github.com/asasli/heron) | 盲匹配滤波 + 规范化流 + MCMC 精修，在银河系前景下实现单 GPU 约 10 分钟 MBHB 并合前定位。 |
| 2026-12 | **HERON (6-Harmonics)** | [How LISA can guide telescopes before massive black holes merge (arXiv:2612.29942)](https://arxiv.org/abs/2612.29942) | [asasli/heron](https://github.com/asasli/heron) | 扩展至 6 阶谐波并将并合前 6h 90% 天区缩至 32 deg²，面向 Argus / Rubin / NewAthena 协同寻源。 |
| 2026-12 | **LISA-Falcon** | [Distributed sequential SBI for MBHBs (arXiv:2612.37416)](https://arxiv.org/abs/2612.37416) | [lisa-falcon/falcon-mbhb-sbi](https://github.com/lisa-falcon/falcon-mbhb-sbi) / [mbhb-ns](https://github.com/lisa-falcon/mbhb-ns) | 分布式截断序列 Flow Matching 推断管线（Christoph Weniger 等），支持 2–3 个重叠 MBHB 联合推断。 |

#### 2.3 中国空间引力波 AI 组
- **核心作者 / 机构**：郭宗宽, 曹周键, 王赫, 梁博, 杜明辉, 徐鹏, 胡一鸣, 韩文标（ICTP-AP / ITP-CAS / BNU / 中山大学天琴 / 上海天文台）

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2023-11 | **DL for GWDA 综述** | [Dawning of a New Era in GWDA (arXiv:2311.15585)](https://arxiv.org/abs/2311.15585) | — | 系统梳理深度学习在地面与空间引力波数据分析中的演进。 |
| 2025-05 | **Taiji TDC II** | [Towards Realistic Detection Pipelines of Taiji (arXiv:2505.16500)](https://arxiv.org/abs/2505.16500) | — | 第二轮太极数据挑战赛（TDC II）基准，引入真实轨道、非平稳噪声与复杂重叠源。 |
| 2025-07 | **AI4GW SBI 综述** | [Recent Advances in SBI for GW Data Analysis (arXiv:2507.11192)](https://arxiv.org/abs/2507.11192) | — | 综述 NPE/NRE/NLE、Flow Matching 与一致性模型在地面及空间引力波的应用与局限。 |
| 2026 | **FM-MCMC** | [Flow-Matching MCMC for Taiji EMRI](https://github.com/aspirinliang/FM-MCMC) | [aspirinliang/FM-MCMC](https://github.com/aspirinliang/FM-MCMC) | 结合连续规范化流与并行回火 MCMC，克服太极 EMRI 强多峰似然陷入局部最优问题。 |

---

### 方向三：引力波电磁对应体

#### 3.1 UMN / 波茨坦 / AEI 多信使核心组
- **核心作者 / 机构**：Michael W. Coughlin (UMN), Tim Dietrich (Potsdam / AEI), Peter Pang, Igor Andreoni (UNC)

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 持续 | **SkyPortal / Fritz** | [SkyPortal Collaborative Time-Domain Platform](https://github.com/skyportal/skyportal) | [skyportal/skyportal](https://github.com/skyportal/skyportal) | ZTF/Rubin 多信使观测协同与候选体管理核心系统，接入多种 AI 分类器与引力波天图。 |
| 2026-07 | **NMMA** | [nmma: Extended Bayesian Framework with ML (arXiv:2607.03045)](https://arxiv.org/abs/2607.03045) | [nuclear-multimessenger-astronomy/nmma](https://github.com/nuclear-multimessenger-astronomy/nmma) | 联合引力波、千新星、GRB 余辉与核物理物态方程的贝叶斯+机器学习代理推断标准库。 |
| 2026-12 | **Rubin S251112cm ToO** | [Vera C. Rubin Observatory follow-up of S251112cm (arXiv:2612.27087)](https://arxiv.org/abs/2612.27087) | — | Rubin 首次大视场深度后随 GW 候选体 S251112cm（~800 deg²、g~24.4 / i~23.6），筛查约 870 万 DiaObjects 并排除 45–75% 所考千新星模型。 |

#### 3.2 欧洲千新星 SBI 合作组
- **核心作者 / 机构**：Samaya Nissanke, Hiranya V. Peiris, Mattia Bulla, Nikhil Sarin, Stephan Rosswog, Stephanie M. Brown（UvA GRAPPA / 剑桥 / 斯德哥尔摩 / 费拉拉）

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 持续 | **redback** | [Bayesian Transient & Kilonova Inference Package](https://github.com/nikhil-sarin/redback) | [nikhil-sarin/redback](https://github.com/nikhil-sarin/redback) | 集成 ZTF/LSST/Fink 数据接口与多种千新星/TDE/GRB 物理及代理模型的推断工具。 |
| 2026-05 | **Kilonova SBI** | [Rapid & robust SBI for kilonovae (arXiv:2605.13983, ApJ 2026)](https://arxiv.org/abs/2605.13983) | — | 基于 POSSIS 模拟与 GP 代理的无似然 SBI，秒级采样并消除 MCMC 高斯似然误设偏差。 |

#### 3.3 AGN 盘内 BBH 耀发 & 周期性 SMBBH 组
- **核心作者 / 机构**：赵文, 戴子高, 何磊, 朱良贵（USTC）；Matthew J. Graham, Mansi M. Kasliwal（Caltech）；Barry McKernan, K. E. Saavik Ford（CUNY）；Zoltán Haiman（Columbia）

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2025-07 | **AGNFCC / AGNFRC** | [Systematic Search for AGN Flares in ZTF DR23 (arXiv:2507.20232, ApJS 2026)](https://arxiv.org/abs/2507.20232) | [Lyle0831/AGN-Flares](https://github.com/Lyle0831/AGN-Flares) | 基于 6 年 ZTF DR23 与贝叶斯块+高斯过程，构建 28,504 例粗目录与 1,984 例高置信 AGN 耀发目录。 |
| 2025-11 | **GW231123 AGN 搜寻** | [Searching for EM Counterparts to GW231123 (arXiv:2511.05144)](https://arxiv.org/abs/2511.05144) | [Lyle0831/AGN-Flares](https://github.com/Lyle0831/AGN-Flares) | 将大质量高自旋双黑洞并合 GW231123 天区与 ZTF AGN 耀发目录交叉证认，筛出 6 个候选对应体。 |

---

### 方向四：ZTF / LSST 光变曲线与 AGN

#### 4.1 ALeRCE & 智利-哈佛 ASTROMER 组
- **核心作者 / 机构**：Francisco Förster, Guillermo Cabrera-Vives, Pavlos Protopapas (Harvard), Franz E. Bauer, Paula Sánchez-Sáez (ESO), Cristóbal Donoso-Oliva, Ignacio Becker

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2021 | **ALeRCE LCC** | [ALeRCE Broker Light Curve Classifier (AJ 2021)](https://github.com/alercebroker/lc_classifier) | [alercebroker/lc_classifier](https://github.com/alercebroker/lc_classifier) | ZTF/LSST 官方警报代理核心分类器，覆盖 AGN、超新星、变星等（另含 [AnomalyALeRCE](https://github.com/mperezcarrasco/AnomalyALeRCE)）。 |
| 2022-05 | **ASTROMER 1** | [Transformer Embedding for Light Curves (arXiv:2205.01677, A&A 2023)](https://arxiv.org/abs/2205.01677) | [astromer-science/python-library](https://github.com/astromer-science/python-library) | 经典自监督不规则单波段光变曲线 Transformer 编码器，适合迁移微调。 |
| 2024-05 | **ATAT** | [Astronomical Transformer for Time Series & Tabular (arXiv:2405.03078, A&A)](https://arxiv.org/abs/2405.03078) | [alercebroker/ATAT](https://github.com/alercebroker/ATAT) | 双 Transformer 分别编码光变时序（时间调制）与表格元数据，面向 LSST ELAsTiCC 实时分类。 |
| 2025-02 | **ASTROMER 2** | [Few-Shot Light Curve Classification with Astromer 2 (arXiv:2502.02717, A&A 2026)](https://arxiv.org/abs/2502.02717) | [astromer-science/main-code](https://github.com/astromer-science/main-code) / [multiband-astromer](https://github.com/astromer-science/multiband-astromer) | 扩展至 5.4M 参数、可训练 Mask Token 与不确定度加权损失，跨巡天少样本分类大幅提升。 |
| 2026-10 | **Contrastive Astromer** | [Two-Stage Contrastive Representation Learning (arXiv:2611.00150)](https://arxiv.org/abs/2611.00150) | — | 基于 ASTROMER 2 编码器的两阶段对比表征学习，强化无标注嵌入的类别可分性。 |

#### 4.2 SNAD 合作组 & 高效多波段光变基础模型
- **核心作者 / 机构**：Konstantin Malanchev (CMU), Matwey Kornilov, Emille E. O. Ishida, Torsha Majumder

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-06 | **Astra-CLR** | [Multi-Scale Contrastive Attention for Light Curves (arXiv:2606.31627)](https://arxiv.org/abs/2606.31627) | [TorshaMajumder/astra](https://github.com/TorshaMajumder/astra) / [snad-space/astra-infer](https://github.com/snad-space/astra-infer) | 纯真实异步多波段 ZTF 光变曲线自监督对比学习 Transformer。 |
| 2026-12 | **READit** | [Attention-based Distillation for Irregular Light Curves (arXiv:2612.26645)](https://arxiv.org/abs/2612.26645) | — | DINO 风格学生-教师自蒸馏 + 时间锚定，210 万 ZTF 光变约 15 GPU 小时收敛，含 AGN/瞬变分类与 LSST 零样本迁移。 |

#### 4.3 中科院国家天文台 NAOC / 司天工程团队
- **核心作者 / 机构**：刘继峰, 罗阿理, 崔辰州, 黄样, 左晓雄（NAOC）

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2025-04 | **FALCO** | [Foundation Model of Astronomical Light Curves (arXiv:2504.20290, AJ 2026)](https://arxiv.org/abs/2504.20290) | — | 基于 Kepler 自监督 Transformer 的光变基础模型，覆盖变星分类、表面重力与耀发识别，面向 ZTF/LSST/司天。 |

#### 4.4 哈佛 CfA / IAIFI + UIUC / 西北 SkAI 多模态瞬变与基准组
- **核心作者 / 机构**：V. Ashley Villar (Harvard/IAIFI), Gautham Narayan (UIUC/SkAI), Adam A. Miller (Northwestern/SkAI), Michael W. Coughlin (UMN), Nabeel Rehemtulla, Ved G. Shah, Weijian Li

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2021 | **ParSNIP** | [Deep Generative Modeling of Transient Light Curves (AJ 2021, Boone)](https://github.com/LSSTDESC/parsnip) | [LSSTDESC/parsnip](https://github.com/LSSTDESC/parsnip) | 红移无关的瞬变光变深度生成表征模型，兼顾分类与新奇瞬变发现。 |
| 2024-08 | **Maven** | [Multimodal Foundation Model for Supernova Science (arXiv:2408.16829, MLST)](https://arxiv.org/abs/2408.16829) | — | 对比学习对齐模拟/真实 ZTF 光变曲线与光谱，提升分类与红移估计。 |
| 2025-10 | **StarEmbed** | [Benchmarking TSFMs on Variable Stars (arXiv:2510.06200, ICML 2026)](https://arxiv.org/abs/2510.06200) | [skai-institute/StarEmbed](https://github.com/skai-institute/StarEmbed) | ZTF 4 万条专家标注多波段光变标准评测基准，对比通用 TSFM、ASTROMER 与 OOD 检测。 |
| 2026-06 | **Light-Curve JEPA** | [Domain-Informed Multi-View JEPA (arXiv:2606.28446)](https://arxiv.org/abs/2606.28446) | [ruiyicheng/domain-informed-lightcurve-jepa](https://github.com/ruiyicheng/domain-informed-lightcurve-jepa) | 将 JEPA 多视图自蒸馏引入天文光变表征学习，并在 StarEmbed 基准上评测。 |
| 2026-06 | **ORACLE-2 Omni** | [Multimodal Real-Time ZTF/LSST Classification (arXiv:2607.00228)](https://arxiv.org/abs/2607.00228) | [uiucsn/ORACLE](https://github.com/uiucsn/ORACLE) | 融合光变曲线、图像切片与元数据实时分层分类，提升早期观测与 ELAsTiCC 精度。 |
| 2026-10 | **AppleCiDEr / flare** | [Photometric Classification & OOD Detection on ZTF (arXiv:2610.30656)](https://arxiv.org/abs/2610.30656) | [skyportal/applecider](https://github.com/skyportal/applecider) / [applecider-ml/flare](https://github.com/applecider-ml/flare) | 多模态早期瞬变分类与域外（out-of-taxonomy）异常检测，已部署于 Fritz 实时评估。 |

#### 4.5 Fink Broker 团队
- **核心作者 / 机构**：Anaïs Möller (Swinburne), Julien Peloton (IJCLab), Emille E. O. Ishida (LPC Clermont-Ferrand)

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2020-09 | **Fink & SuperNNova** | [Fink Broker for LSST (arXiv:2009.10185, MNRAS 2021)](https://arxiv.org/abs/2009.10185) | [astrolabsoftware/fink-science](https://github.com/astrolabsoftware/fink-science) / [supernnova/SuperNNova](https://github.com/supernnova/SuperNNova) | LSST 官方警报代理，内置 RNN 分类器 SuperNNova、主动学习与多信使交叉模块。 |
| 2025-10 | **Rubin KNe + Fink** | [Identifying Rubin Kilonova Candidates with Fink (arXiv:2510.12932)](https://arxiv.org/abs/2510.12932) | [anaismoller/Rubin_KNe_with_Fink_LVK](https://github.com/anaismoller/Rubin_KNe_with_Fink_LVK) | 面向 LSST 警报流的千新星候选体筛选策略，探索亚阈值引力波联合搜寻。 |

#### 4.6 LSST AGN 光变建模核心组 & Polymathic AI
- **核心作者 / 机构**：Weixiang Yu, Gordon T. Richards, John J. Ruan, Colin J. Burke, Paula Sánchez-Sáez, Dragana Ilić, Andjelka B. Kovačević；Shirley Ho, François Lanusse, Liam Parker (Polymathic AI / Flatiron CCA)

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2024 | **AstroCLIP** | [Cross-Modal Foundation Model for Galaxies (MNRAS 2024)](https://github.com/PolymathicAI/AstroCLIP) | [PolymathicAI/AstroCLIP](https://github.com/PolymathicAI/AstroCLIP) | 自监督跨模态对比预训练对齐星系图像与光谱，支持少样本物理参数推断与检索。 |
| 2025-10 | **AION-1** | [Omnimodal Foundation Model for Astronomy (arXiv:2510.17960)](https://arxiv.org/abs/2510.17960) | [PolymathicAI/AION](https://github.com/PolymathicAI/AION) | 300M–3.1B 参数全模态天文基础模型，在 2 亿恒星/星系/类星体多巡天数据上预训练。 |
| 2025-11 | **EzTaoX** | [Multiband Modeling of AGN Light Curves in LSST (arXiv:2511.21479, ApJ 2026)](https://arxiv.org/abs/2511.21479) | [LSST-AGN-Variability/EzTaoX](https://github.com/LSST-AGN-Variability/EzTaoX) | 基于 JAX/tinygp 的高速多波段 AGN 随机光变与延迟建模工具，比传统工具快 10²–10⁴ 倍。 |

#### 4.7 新兴时域异常检测与多波段方法
- **核心作者 / 机构**：Bin Yang, Ce Yu

| 时间 | 名称 | 论文与链接 | GitHub | 简要介绍 |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12 | **MPS Born Machine** | [Quantum-inspired tensor networks for incomplete multi-band surveys (arXiv:2612.45019)](https://arxiv.org/abs/2612.45019) | — | 连续特征矩阵乘积态（MPS）+ 精确 POVM 边际化处理缺波段与上限，覆盖 Gaia DR4 / ZTF / 2026 Rubin LSST / Euclid DR1 零样本异常与稀有瞬变发现。 |
