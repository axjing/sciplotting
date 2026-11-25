---
name: sciplotting
version: "3.1.0"
title: 顶刊科研配图与系统研发架构图双轨助手
description: Use this skill when you need to create publication-ready scientific figures (Nature, Science, Cell, NeurIPS, ICML, ICLR, CVPR) OR DeepMind-clean self-contained HTML+SVG system/AI architecture diagrams (model tensor flows, 3D parallel clusters, inference pipelines, agent loops, RFC deltas).
author: "axjing <axjing@users.noreply.github.com>"
metadata:
  author: "axjing <axjing@users.noreply.github.com>"
  version: "3.0.0"
  tags: ["scientific-plotting", "nature", "science", "cell", "neurips", "icml", "data-visualization"]
tags: ["科研绘图", "顶刊配色", "学术可视化", "Nature规范", "NeurIPS配图", "ICML排版", "多子图拼版", "自包含图注", "配对连线图", "Tufte直接标注"]
triggers:
  - "科研绘图配色"
  - "顶刊配图规范"
  - "顶会论文配图"
  - "NeurIPS 绘图"
  - "ICML 绘图"
  - "柱状图/箱线图配色"
  - "配对实验连线图"
  - "热图/火山图配色"
  - "免疫荧光配色"
  - "机制图/通路图设计"
  - "技术路线图/流程图"
  - "Graphical Abstract"
  - "投稿图片格式要求"
  - "科研图合规检查"
  - "TikZ 科研图"
  - "Python 科研绘图"
  - "多子图拼版"
  - "生存分析曲线"
  - "Kaplan-Meier"
  - "森林图"
  - "Forest Plot"
  - "Scaling Law 绘图"
  - "R 语言科研绘图"
  - "ggplot2 顶刊主题"
  - "系统架构图"
  - "技术设计文档配图"
  - "RFC 架构演进图"
  - "模型架构图"
  - "分布式集群拓扑"
  - "Agent 编排流程图"
  - "HTML SVG 架构图"
---

# sciplotting: 顶刊与顶会科研配图全场景助手

## Purpose
作为世界顶级研究机构（DeepMind, OpenAI, Anthropic, DeepSeek, Nature Portfolio）出版标准的论文配图副驾，本 Skill 指引 Coding Agent 与科研人员高效协作，打造具备**极高数据-油墨比（Data-Ink Ratio）、绝对自包含性（Self-Containment）、无可挑剔的统计真实性、与 LaTeX 正文 1:1 契合的排版物理学**的顶级出版物插图。

---

## 核心设计哲学 (Core Publication Philosophy)
1. **1:1 无缩放物理排版铁律 (The 1:1 No-Scaling Principle)**：
   画布物理尺寸（`figsize`）必须 100% 精确匹配目标期刊/会议单栏或双栏宽度（如 Nature 单栏 89 mm / 3.5 in；NeurIPS 5.5 in；ICML 单栏 3.25 in）。在此尺寸下设置的 7pt 文字和 0.8pt 线条，在 LaTeX 中直接使用 `\includegraphics[width=\linewidth]{fig.pdf}` 时恰好为 1:1 黄金比例，杜绝任何二次缩放导致的字体畸变。
2. **图表自包含性 (Self-Containment)**：
   图表必须能够脱离正文独立阅读。每次生成或修改图表代码时，**必须同时输出符合顶刊标准的四段式图注草稿 (Figure Caption)**。
3. **Tufte 直接标注准则 (Direct Line Labeling)**：
   优先在折线末端直接标注组别名或模型名，彻底替代右上角孤立图例框（Legend Box），降低审稿人视线来回跳跃的认知负荷。
4. **统计真实性红线 (Statistical Honesty)**：
   - 严禁光秃柱状图（$n \le 20$ 必须叠加密度散点）；
   - 极小样本（$n < 5$）严禁绘制箱线图或小提琴图，强制使用带均值线的蜂群散点图；
   - 前后对照或配对实验强制使用**配对连线图 (Paired Slopegraph)**，严禁拆为独立柱子。
5. **排版双轨字族 (Dual-Track Typography)**：
   - 自然科学/医学顶刊（Nature/Science/Cell）：无衬线 Arial / Helvetica，现代清爽；
   - AI/计算顶会（NeurIPS/ICML/ICLR）：衬线 Times New Roman / STIX 数学公式，与 LaTeX 论文正文 100% 融合。

---

## Agent 四阶段协作工作流 (4-Phase Agentic Workflow)

### Phase 1: 需求澄清、防呆与数据极速解析协议 (Intake & Data Ingestion)
1. **防呆澄清决策树**：当科研人员提出的需求不够明确时，Agent 应在内心或主动快速澄清：
   - **目标出版物**：自然科学（Nature/Cell $\to$ 单栏 89mm, 无衬线 Arial）还是 AI/计算顶会（NeurIPS/ICML $\to$ 单栏 5.5in / 3.25in, 衬线 Times+STIX）？
   - **实验设计属性**：数据是独立样本还是前后配对（Paired）？样本量 $n$（$n < 5$, $5 \le n \le 20$, 还是 $n > 30$）？
   - **不确定性度量**：误差棒代表离散度（SD）、估计精度（SEM）还是置信区间（95% CI / Bootstrap）？
   - **核心论点 (Takeaway Message)**：本图最希望审稿人一眼看出的科学结论是什么？

2. **零摩擦数据接入协议 (Zero-Friction In-Chat Data Ingestion)**：
   - 科研人员直接在对话框粘贴 Python 字典、嵌套列表或宽表文本时，**严禁要求用户先创建 CSV 文件**；
   - Agent 应直接在内存中执行快速解析重构：
     ```python
     # 宽表自动转长表 (Wide to Long)
     raw_dict = {"Baseline": [72.3, 74.1, 71.8], "Ours": [81.5, 82.3, 80.9]}
     df = pd.DataFrame(raw_dict).melt(var_name="Group", value_name="Score")
     ```

### Phase 2: 规范绘图与代码生成 (Scientific Plotting)
1. **调用全局样式引擎与语义色彩映射**：
   ```python
   from global_style import (
       apply_journal_style, get_figsize, save_figure,
       get_semantic_palette, auto_repel_labels, direct_label_lines
   )
   # 1. 适配排版字族
   apply_journal_style(journal="neurips-single", style_family="serif")
   
   # 2. 强绑定色彩语义 (SOTA 永远高亮红, Baseline 永远中性灰)
   color_map = get_semantic_palette(groups, proposed_names=["Ours"], baseline_names=["Baseline"])
   ```
2. **选择适合的专用模块与高密度避让**：
   - 统计对比（含配对连线、小样本散点）：`scripts/python/plot_stats.py`
   - AI 标杆与计算标度律（密集标签防遮挡）：调用 `auto_repel_labels()` 自动弹开重叠文字
   - 临床生存分析（KM阶梯+风险表）：`scripts/python/plot_survival.py`
   - 随机对照试验与 Meta 森林图：`scripts/python/plot_forest.py`
   - 高通量组学（热图、火山图、PCA）：`scripts/python/plot_omics.py`
   - 顶刊 Figure 1 门面复合大图 (Hero Teaser)：`python scripts/python/compose_figure.py --hero`
3. **坐标轴与度量衡规范**：
   - 物理量使用数学斜体，单位使用正体置于括号内，如 $t\ (\text{s})$, $\text{Accuracy}\ (\%)$；
   - 对数坐标轴必须开启次级刻度（Minor Ticks），指数格式化为 $10^k$（调用 `format_scientific_log_axis`）。

### Phase 3: 伴生输出四段式图注与 Overleaf 代码 (Caption & LaTeX Handoff)
伴随图片代码，Agent 必须同时输出**自包含四段式图注**与**开箱即贴的 LaTeX 代码环境**：

```markdown
**Fig. X | [核心结论加粗标题 (Takeaway Title)]**
**a-d**, [实验背景与测试集说明]. [严密定义误差棒与统计检验，如：Data represent mean ± s.d. from n=6 independent runs; ***P < 0.001 by two-tailed paired t-test]. [图元与缩写释义，如：Solid lines represent lead model; dashed lines represent baseline].
```

```latex
% 直接复制到 Overleaf / LaTeX
\begin{figure}[t]
  \centering
  \includegraphics[width=\linewidth]{figures/Fig_name.pdf}
  \caption{\textbf{Takeaway title.} \textbf{a}, Context... Data represent mean $\pm$ s.d.}
  \label{fig:main_result}
\end{figure}
```

### Phase 4: 自主视觉质检与自愈闭环 (Visual QC & Self-Healing Loop)
在导出图片后，Agent 必须自主运行质检并执行自愈：
```bash
python scripts/python/verify_render.py <output_image_path> --journal <journal_preset>
```
- **自愈机制**：若报告包含 `self_healing_code`（如 X 轴标签截断、Y 轴错位、对比度偏低），Agent 应直接读取返回的可执行代码补丁（如 `fig.subplots_adjust(bottom=0.22)` 或 `fig.align_ylabels()`），自动回填修改 Python 脚本并重新导出，直到质检显示 `✅ PASS`。

---

## 常用 CLI 速查 (CLI Cheatsheet)

```bash
# 1. 生成 NeurIPS 单栏配对对比图
python scripts/python/plot_stats.py --type paired --journal neurips-single --output Fig_paired.pdf

# 2. 生成 Nature 双栏 Figure 1 Hero 门面复合大图 (左机制流 + 右帕累托前沿)
python scripts/python/compose_figure.py --hero --journal nature-double --output Fig1_hero.pdf

# 3. 生成经典四子图拼版 (a-d)
python scripts/python/compose_figure.py --journal nature-double --output Fig1_composite.pdf

# 4. 运行色彩无障碍与色盲仿真审计
python scripts/python/check_palette.py --palette nature_main_5 --format markdown

# 5. 执行计算机视觉边缘截断与排版质检
python scripts/python/verify_render.py Fig1_hero.png --journal nature-double

# 6. [Track B] 生成 DeepMind Clean 风格自包含 HTML+SVG 系统架构图
python scripts/python/generate_arch_svg.py --type moe-serving --output arch_moe.html

# 7. 运行只读环境诊断体检 (Track A + Track B)
python scripts/python/doctor.py
```

---

## Track B: 研发与 AI 系统架构图工作流 (Systems & AI Architecture Workflow)

除顶刊论文配图（Track A）外，当研发人员需要为 **技术设计文档 (TDD / RFC)、PR 说明、模型结构阐述、分布式集群设计** 绘制高质量架构图时，切换至 **Track B (HTML + 内联 SVG)** 模式：

1. **核心审美铁律 (DeepMind Clean Aesthetic)**：
   - **极简删除法则**：能合并的同生命周期节点合并，能靠空间对齐表达的关系删除连线；
   - **4/10 视觉密度 & 1-Accent 原则**：禁止廉价渐变、大阴影与五颜六色（AI Slop）；仅 1~2 处关键瓶颈/新组件使用高亮焦点色（DeepMind Blue `#1A73E8`），其余保持中性纸底与 1px 细线框；
   - **精确工程标注**：在连线与卡片中使用等宽字体标注张量维度（`[B, S, D]`）、集合通信原语（`AllReduce`, `RDMA`）与延迟指标。
2. **六大高频研发原语 (选型参考 `references/architecture_specs.md` 及 `references/arch_types/`)**：
   - `moe-serving`：Prefill-Decode 分离推理与 PagedAttention KV 缓存；
   - `transformer-block`：现代大模型张量流（RMSNorm / MLA / MoE / 残差连接）；
   - `3d-parallel`：DP/TP/PP 分布式集群与 NVLink/IB 通信拓扑；
   - `agent-loop`：自主研究 Agent 规划-门控-沙盒执行闭环；
   - `data-flywheel`：预训练数据清洗漏斗与合成数据验证飞轮；
   - `rfc-delta`：系统 RFC 架构演进对比（Before vs After + `[+NEW]`/`[-DEL]` 状态徽章）。
3. **自包含交付**：使用 `scripts/python/generate_arch_svg.py` 导出单文件 `.html`（内置 `Copy SVG` 与 `Download .svg` 按钮，浏览器双击即开，无缝粘贴至 Google Docs / Notion / Figma），并自动调用 `canvas.check_geometry()` 校验边界与重叠。

---

## 核心参考资料目录
- **出版物理规格手册**: `references/journal_specs.md` (Nature, Science, Cell, NeurIPS, ICML, CVPR 栏宽与字号)
- **系统架构设计规范 (Track B)**: `references/architecture_specs.md` & `references/arch_types/` (6 大 AI/系统架构原语)
- **图表类型与统计决策树**: `references/figure_types.md` (自包含 Caption、SD/SEM 决策树、配对斜率图)
- **投稿合规 10 维度自检表**: `references/compliance_checklist.md` (投稿前全流程 Check)
- **色板决策与色盲模型**: `references/palette_guide.md` (CVD 仿真与相对亮度公式)
- **示意图语法与三层架构**: `references/diagram_specs.md` (信号通路与装置图元语法)
