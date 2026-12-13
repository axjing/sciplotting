---
name: sciplotting
version: "3.1.0"
title: AI、AI4Science 与工程科研配图及架构图双轨助手
description: Use this skill when creating publication-ready scientific figures (NeurIPS, ICML, ICLR, CVPR, Nature, Science, Cell) or DeepMind-clean HTML+SVG method/system architecture diagrams for AI, AI4Science & Engineering (training curves, scaling laws, Pareto frontiers, statistical benchmarks, confusion matrices, ROC curves, multi-panel figures, and system/method architectures).
author: "axjing <axjing@users.noreply.github.com>"
metadata:
  author: "axjing <axjing@users.noreply.github.com>"
  version: "3.1.0"
  tags: ["ai-plotting", "scientific-plotting", "ai4science", "neurips", "icml", "nature", "architecture-diagram", "data-visualization"]
tags: ["AI绘图", "AI4Science", "科研绘图", "顶会配图", "NeurIPS配图", "ICML排版", "Nature规范", "多子图拼版", "系统架构图", "SVG架构图"]
triggers:
  - "AI figure"
  - "NeurIPS figure"
  - "ICML figure"
  - "training curve"
  - "scaling law"
  - "pareto frontier"
  - "confusion matrix"
  - "ROC curve"
  - "scientific plotting"
  - "AI4Science figure"
  - "architecture diagram"
  - "method diagram"
  - "科研绘图配色"
  - "顶会论文配图"
  - "顶刊配图规范"
  - "NeurIPS 绘图"
  - "ICML 绘图"
  - "训练曲线"
  - "Scaling Law 绘图"
  - "配对实验连线图"
  - "多子图拼版"
  - "系统架构图"
  - "方法框图"
  - "模型架构图"
  - "HTML SVG 架构图"
  - "科研图合规检查"
---

# sciplotting: AI、AI4Science 与工程科研配图及架构图双轨助手

## Purpose
面向 **AI、AI4Science 与工程研发**人员及 Coding Agent，基于**第一性原理与「简单即有效」**原则，提供 3 类领域无关的通用可视化原语：
1. **定量实验与模型评估原语**（分组统计、配对连线、多 Seed 训练曲线、帕累托前沿、通用双对数幂律/收敛阶、混淆/消融矩阵、ROC 判别曲线、多维雷达）；
2. **方法框图与系统架构图原语（Track B）**（零依赖声明式 HTML + 内联 SVG，支持 `--spec` JSON 与 `--mermaid` 一键重绘）；
3. **出版物理排版与零盲区视觉闭环**（1:1 栏宽、双轨字族、真实统计检验、`--preview` 像素质检自愈、四段式图注 + LaTeX 代码块）。

---

## 核心设计哲学 (Core Publication Philosophy)
1. **1:1 无缩放物理排版铁律 (The 1:1 No-Scaling Principle)**：
   画布物理尺寸（`figsize`）精确匹配目标刊物单/双栏宽度（NeurIPS `5.5 in`；ICML `3.25 in / 6.75 in`；Nature `89 mm / 180 mm`）。在 LaTeX 中直接使用 `\includegraphics[width=\linewidth]{fig.pdf}` 保持 1:1 比例，杜绝二次缩放造成的字体失真。
2. **数据与统计绝对真实 (Statistical Honesty)**：
   - 严禁硬编码假显著性、假 $P$ 值或假 $R^2$；所有显著性括号与相关系数必须由真实数据计算；
   - 显式传入 `--data` 且路径不存在时必须直接报错退出，绝不静默造假数据；
   - 小样本 $n \le 20$ 柱状图叠加散点；极小样本 $n < 5$ 禁止箱线图/小提琴图，自动降级为带均值线的抖动散点图；配对样本使用配对斜率连线图 (`paired`)。
3. **Tufte 直接标注与自包含性 (Direct Labeling & Self-Containment)**：
   - 折线图与多 Seed 训练曲线优先在末端直接标注组名（`direct_label_lines`），减少视线跳跃；
   - 每张主图配套输出**四段式图注草稿**（Takeaway 标题 + 背景 + 统计定义 + 图元释义）与 Overleaf LaTeX 代码块。
4. **双轨排版字族 (Dual-Track Typography)**：
   - **AI/计算顶会**（NeurIPS/ICML/ICLR/CVPR/TPAMI）：衬线 `Times New Roman + STIX` 数学公式，与 LaTeX 正文融合；
   - **自然科学/医学综合顶刊**（Nature/Science/Cell/PNAS/Lancet/NEJM）：无衬线 `Arial / Helvetica`。

---

## Agent 四阶段协作工作流 (4-Phase Agentic Workflow)

### Phase 1: 通用原语路由与零摩擦数据接入
1. **30 秒明确路由**：
   - **模型评估 / 训练动态 / 标度律 / 矩阵** → `scripts/python/plot_benchmark.py`（`training` / `pareto` / `scaling` / `matrix` / `radar`）
   - **统计对比 / 回归 / 配对 / ROC 判别** → `scripts/python/plot_stats.py`（`bar` / `box` / `violin` / `paired` / `line` / `scatter` / `roc`）
   - **方法框图 / 模型结构 / 系统与 Agent 架构** → Track B `scripts/python/generate_arch_svg.py`（`--spec` / `--mermaid` / `--type`）
   - **多子图主图拼版 (Fig. 1a-d)** → `scripts/python/compose_figure.py`
   - **可选垂直领域示例**（临床生存 / Meta / 生物组学）→ `plot_survival.py`、`plot_forest.py`、`plot_omics.py`
2. **零摩擦数据接入**：
   - 脚本直接支持 `.csv`、`.tsv`、`.json`、`.jsonl`（如训练日志）；
   - 用户在对话中粘贴字典或宽表文本时，Agent 直接在内存构造 DataFrame 并调用 `global_style.py`（`with journal_style(...):` / `setup_figure(...)`）出图。

### Phase 2: 规范绘图与代码生成
- **Python 内联极简用法**（不污染全局状态）：
  ```python
  from global_style import journal_style, setup_figure, get_semantic_palette, save_figure

  with journal_style("neurips-single"):
      fig, ax = setup_figure("neurips-single", aspect_ratio=0.75)
      color_map = get_semantic_palette(groups, proposed_names=["Ours"], baseline_names=["Baseline"])
      # ... plot ...
      save_figure(fig, "Fig_main.pdf", preview_png=True)
  ```
- **通用双对数幂律（AI Scaling Laws & 物理/数学收敛阶 $O(h^p)$）**：使用 `plot_benchmark.py --type scaling --slope-triangle --xlabel "..." --ylabel "..."`。
- **坐标轴规范**：默认继承输入表列名，或通过 `--xlabel`/`--ylabel`/`--title` 覆写；对数轴自动开启次级刻度与 $10^k$ 格式（`format_scientific_log_axis`）。

### Phase 3: 伴生输出四段式图注与 Overleaf 代码
使用 `--latex` 参数或 `FigureComposer.to_latex_snippet()` 输出可直接粘贴进 Overleaf 的标准 `figure`/`figure*` 环境与四段式 Caption。

### Phase 4: 零盲区视觉质检与自愈闭环
导出矢量 `.pdf` 时**务必加 `--preview`**（同步保存 `_preview.png`），随后执行质检：
```bash
python scripts/python/verify_render.py <output_path> --journal <journal_preset>
```
- 若报告返回 `WARN`/`FAIL` 及 `self_healing_code` 补丁，Agent 应自动回填修改并重跑直到 `✅ PASS`。

---

## 常用 CLI 速查 (CLI Cheatsheet)

```bash
# 1. AI 多 Seed 训练曲线 (支持 --smooth EMA 平滑 + 显式列名映射) + 伴生预览 + LaTeX 代码块
python scripts/python/plot_benchmark.py --type training --smooth 0.85 --journal neurips-single --preview --latex --output Fig_train.pdf

# 2. 通用双对数幂律/收敛阶（带斜率三角形）
python scripts/python/plot_benchmark.py --type scaling --slope-triangle --xlabel "Mesh Size h" --ylabel "L2 Error" --preview --output Fig_conv.pdf

# 3. 混淆/消融矩阵 & 双向帕累托前沿 (--y-goal min 支持 Loss/FID)
python scripts/python/plot_benchmark.py --type matrix --journal icml-single --preview --output Fig_matrix.pdf
python scripts/python/plot_benchmark.py --type pareto --y-goal max --journal neurips-single --preview --output Fig_pareto.pdf

# 4. 统计对比（支持 --err sd/sem/ci95、分组柱状图 --hue-col 与真实检验 --stats）与通用 ROC 曲线
python scripts/python/plot_stats.py --type bar --err sd --stats --journal nature-single --preview --output Fig_bar.pdf
python scripts/python/plot_stats.py --type roc --journal nature-single --preview --output Fig_roc.pdf

# 5. 多子图真实拼版 (--panels) 与 Figure 1 Hero 门面图
python scripts/python/compose_figure.py --panels Fig_a.png Fig_b.png Fig_c.png Fig_d.png --layout 2x2 --journal nature-double --preview --output Fig1_master.pdf
python scripts/python/compose_figure.py --hero --journal nature-double --preview --output Fig1_hero.pdf

# 6. 像素级视觉质检 & 色盲无障碍审计
python scripts/python/verify_render.py Fig_train.pdf --journal neurips-single
python scripts/python/check_palette.py --palette nature_main_5 --format markdown

# 7. [Track B] 声明式 JSON / Mermaid 重绘 / 内置预设生成 DeepMind-clean HTML+SVG 架构图
python scripts/python/generate_arch_svg.py --spec arch.json --output arch_custom.html
python scripts/python/generate_arch_svg.py --mermaid flow.mmd --output arch_redraw.html
python scripts/python/generate_arch_svg.py --type moe-serving --output arch_moe.html
python scripts/python/verify_arch_svg.py arch_moe.html

# 8. 只读环境体检
python scripts/python/doctor.py
```

---

## Track B: 通用方法框图与系统架构图 (HTML + 内联 SVG)
面向 **AI、AI4Science 论文 Method 图、技术设计文档 (RFC/TDD)、分布式集群、Agent 闭环**：
1. **美学铁律**：4/10 视觉密度、无阴影、1-Accent 原则（主强调色 `#174EA6` 仅用于 1–2 个关键组件）、等宽工程标注（`[B, S, D]`、`AllReduce`、`RDMA`）。
2. **零坐标计算工作流**：优先使用 `--spec arch.json`（自动 8px 网格对齐 + `auto_fit()` + `connect()`）或 `--mermaid flow.mmd`（将粗糙 Mermaid 升维重绘为编辑级 SVG），避免手算像素坐标。
3. **内置 6 大预设**：`moe-serving`、`transformer-block`、`3d-parallel`、`agent-loop`、`data-flywheel`、`rfc-delta`。
4. **交付与论文导入**：单文件 `.html` 内置 `Copy SVG` / `Download .svg`；若需进 LaTeX，支持 `--output arch.pdf`（检测本机 `cairosvg` / `rsvg-convert` / `inkscape`）。

---

## 按需查阅参考目录 (`references/`)
- **出版物理规格**: `references/journal_specs.md`
- **Track B 架构规范与原语**: `references/architecture_specs.md` & `references/arch_types/`
- **图表类型与统计决策树**: `references/figure_types.md`
- **投稿合规自检清单**: `references/compliance_checklist.md`
- **色板选型与色盲模型**: `references/palette_guide.md`
- **示意图三层语法**: `references/diagram_specs.md`
