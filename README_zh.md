# sciplotting · AI、AI4Science 与工程科研配图及架构图 Agent Skill (v3.1.0)

[English](README.md) | [中文说明](README_zh.md)

---

面向 **AI、AI4Science 与工程研发**的出版级科研绘图与架构图工具包，严格遵循 [Agent Skills 开放标准](https://agentskills.io/home)。原生支持 NeurIPS、ICML、ICLR、CVPR、IEEE TPAMI 以及 Nature、Science、Cell、PNAS、The Lancet、NEJM 等顶会/顶刊规范，兼容 Claude Code、Codex、Cursor、Goose、VS Code、Antigravity 等 70+ 主流 AI 编程助手。

---

## ✨ 核心特性 (v3.1 AI、AI4Science 与工程升级)

- 📐 **1:1 无缩放物理排版 (1:1 No-Scaling Principle)**：画布物理尺寸精确对齐 NeurIPS (`5.5 in`)、ICML (`3.25 in / 6.75 in`)、CVPR (`3.25 in / 6.875 in`) 与 Nature (`89 mm / 180 mm`) 等栏宽，在 LaTeX 中以 `\includegraphics[width=\linewidth]` 导入即保持 1:1 黄金字号。
- 🧠 **以 3 类 $O(1)$ 通用原语取代分行业堆砌**：
  - **通用定量实验与评估**：多 Seed `training` 曲线、帕累托前沿 `pareto`（自动标签避让）、通用双对数幂律/收敛阶 `scaling`（支持 `--slope-triangle`）、混淆/消融矩阵 `matrix`、雷达图 `radar`、通用 `roc` 判别曲线及统计对比（`bar`/`box`/`violin`/`paired`/`line`/`scatter`）。
  - **方法框图与系统架构图 (Track B)**：零依赖自包含 **HTML + 内联 SVG** 引擎，支持声明式 `--spec arch.json`（8px 网格自动布局）、`--mermaid` 流程图一键重绘与 6 大内置 AI/系统预设。
  - **多子图拼版与闭环自检**：`GridSpec` 物理对齐拼版、四段式自包含图注 + Overleaf LaTeX 代码块、像素与 SVG 双重审计。
- 📊 **数据与统计绝对真实红线**：所有 `--stats` 假设检验、散点 $P$ 值与双对数 $R^2$ 均严格基于真实数据计算，绝不硬编码假数值；`--data` 文件不存在时直接报 `FileNotFoundError`，绝不静默造假数据；$n < 5$ 自动将箱线/小提琴图降级为散点均值图。
- 👁️ **零盲区视觉闭环 (`--preview` + `verify_render.py`)**：矢量 `.pdf` 导出支持 `--preview` 同步输出 `_preview.png` 供 `verify_render.py` 执行真实像素裁剪与对比度核查（无预览时不再误报假 `PASS`）。
- 🖋️ **双轨字体与两行极简 Python API**：提供不污染全局状态的 `with journal_style(...):` 上下文与 `setup_figure(...)`，支持衬线 Times+STIX（AI 顶会）与无衬线 Arial/Helvetica（综合顶刊），强制 `pdf.fonttype = 42` 嵌入 TrueType 字体。
- 🎨 **色盲仿真与无障碍审计 (`check_palette.py`)**：内置 Brettel-Vienot 三种色盲模拟与 CIE $\Delta E$ 冲突检查。

---

## 📦 一键安装

### 前置依赖
- **Node.js ≥ 22.20**（用于运行 `skills` CLI）
- **Python ≥ 3.9**（运行脚本需安装 `pip install matplotlib numpy pandas scipy pillow`）

```bash
# 从 GitHub 远程全局安装到所有兼容 Agent
npx skills add axjing/sciplotting -g --all

# Windows 如遇符号链接权限受限，添加 --copy
npx skills add axjing/sciplotting -g --all --copy

# 仅安装到指定 Agent
npx skills add axjing/sciplotting -g -a claude-code codex cursor

# 本地源码安装
git clone https://github.com/axjing/sciplotting.git
cd sciplotting
npx skills add . -g --all
```

---

## 🚀 核心功能快速上手

### 1. AI 多 Seed 训练曲线 & 混淆/消融矩阵
```bash
# 多 Seed 均值 ± SD 阴影带 + EMA 平滑 + Tufte 末端直标 + 伴生预览 + LaTeX 代码块
python scripts/python/plot_benchmark.py \
  --type training --smooth 0.85 --journal neurips-single --preview --latex --output Fig_train.pdf

# 混淆 / 消融热力矩阵（按亮度自适应反转单元格数值颜色）
python scripts/python/plot_benchmark.py \
  --type matrix --journal icml-single --preview --output Fig_matrix.pdf
```

### 2. 通用双对数幂律（AI 标度律 & 物理/数学收敛阶）
```bash
# 真实计算 R^2、10^k 次级刻度，支持斜率三角形 O(h^p)
python scripts/python/plot_benchmark.py \
  --type scaling --slope-triangle \
  --xlabel "Mesh Size h" --ylabel "L2 Error" \
  --journal icml-single --preview --output Fig_scaling.pdf
```

### 3. 帕累托前沿 & 通用定量统计与 ROC 判别曲线
```bash
# 帕累托前沿（自动避让标签）
python scripts/python/plot_benchmark.py --type pareto --journal neurips-single --preview --output Fig_pareto.pdf

# 分组定量对比（支持 --err sd/sem/ci95、分组柱状图 --hue-col 与真实检验 --stats）
python scripts/python/plot_stats.py --type bar --err sd --stats --journal nature-single --preview --output Fig_bar.pdf

# 通用多模型 ROC / AUC 判别曲线
python scripts/python/plot_stats.py --type roc --journal nature-single --preview --output Fig_roc.pdf
```

### 4. 多子图主图联合拼版 (已有子图拼接 / Demo / Hero 门面大图)
```bash
python scripts/python/compose_figure.py --panels Fig_a.png Fig_b.png --layout 1x2 --journal nature-double --preview --output Fig1_master.pdf
python scripts/python/compose_figure.py --journal nature-double --preview --output Fig1_master_composite.pdf
python scripts/python/compose_figure.py --hero --journal nature-double --preview --output Fig1_hero.pdf
```

### 5. Track B 通用方法框图与系统架构图 (HTML + 内联 SVG)
```bash
# 声明式 JSON 规格自动排版（8px 网格 + auto_fit，无需手算坐标）
python scripts/python/generate_arch_svg.py --spec arch.json --output arch_custom.html

# 一键将粗糙 Mermaid 流程图重绘为 DeepMind-clean HTML + SVG
python scripts/python/generate_arch_svg.py --mermaid flow.mmd --output arch_redraw.html

# 内置 6 大预设: moe-serving, transformer-block, 3d-parallel, agent-loop, data-flywheel, rfc-delta
python scripts/python/generate_arch_svg.py --type moe-serving --output arch_moe.html
```

### 6. 零盲区视觉质检、色盲审计与环境体检
```bash
# 像素级边缘裁剪与对比度核查（对 PDF 自动检测 _preview.png 或调用 pdftoppm）
python scripts/python/verify_render.py Fig_train.pdf --journal neurips-single

# Track B SVG 几何重叠、Title-Badge 碰撞与 WCAG 对比度审计
python scripts/python/verify_arch_svg.py arch_moe.html

# 色盲仿真与 Delta E 色差矩阵审计
python scripts/python/check_palette.py --palette nature_main_5 --format markdown

# 只读环境体检
python scripts/python/doctor.py
```

### 7. 可选垂直领域示例（生物医药 / 临床）
```bash
python scripts/python/plot_survival.py --journal nature-single --preview --output Fig_survival.pdf
python scripts/python/plot_forest.py --journal nature-single --preview --output Fig_forest.pdf
python scripts/python/plot_omics.py --type volcano --journal nature-single --preview --output Fig_volcano.pdf
```

---

## 📁 技能包目录结构

```
sciplotting/
├── SKILL.md                    # 【主控】AI、AI4Science 与工程三原语路由及四阶段工作流
├── README.md                   # 英文主文档
├── README_zh.md                # 中文说明文档
├── .claude-plugin/             # Claude Code 插件清单
├── .codex-plugin/              # OpenAI Codex 插件清单
├── commands/                   # 快捷命令 (/sci-arch, /sci-doctor)
├── assets/
│   └── palettes.json           # 结构化色板库：分类 / 连续 / 分歧 / 荧光 / 强调色
├── references/
│   ├── journal_specs.md        # 顶会/顶刊物理排版规格
│   ├── figure_types.md         # 统计决策树与图表规范
│   ├── diagram_specs.md        # 示意图三层视觉语法
│   ├── architecture_specs.md   # Track B DeepMind Clean 设计规范 (#174EA6 强调色)
│   ├── arch_types/             # 6 大 AI/系统研发架构原语指南
│   ├── compliance_checklist.md # 投稿合规自检表
│   └── palette_guide.md        # 色板选型与色盲模型
├── scripts/
│   ├── python/
│   │   ├── global_style.py     # 全局样式、journal_style() 上下文、安全 load_tabular_data()
│   │   ├── compose_figure.py   # 多子图拼版与四段式图注 / LaTeX 导出
│   │   ├── plot_benchmark.py   # AI/交叉科学评估原语 (training/pareto/scaling/matrix/radar)
│   │   ├── plot_stats.py       # 通用统计与判别曲线 (bar/box/violin/paired/line/scatter/roc)
│   │   ├── plot_survival.py    # [领域扩展] Kaplan-Meier 生存曲线与风险表
│   │   ├── plot_forest.py      # [领域扩展] Meta 分析森林图
│   │   ├── plot_omics.py       # [领域扩展] 组学热图 / 火山图 / PCA / 气泡图
│   │   ├── draw_diagram.py     # 纯 Python 矢量示意图基础图元
│   │   ├── generate_arch_svg.py# Track B: 声明式 JSON/Mermaid 与预设 HTML+SVG 引擎
│   │   ├── verify_arch_svg.py  # Track B: SVG 几何、Title-Badge 碰撞与 WCAG 对比度审计
│   │   ├── doctor.py           # 只读环境体检 (Track A + Track B)
│   │   ├── check_palette.py    # 色盲仿真与 Delta E 审计
│   │   └── verify_render.py    # 像素级、PDF 伴生预览与 Track B SVG 联合质检
│   ├── tikz/                   # 已验证可编译的 standalone TikZ 模板
│   └── mermaid/                # 轻量 Mermaid 流程图模板
├── tests/
│   ├── test_sciplotting.py     # Track A 自动化回归测试套件
│   └── test_arch_svg.py        # Track B 架构图引擎、质检与清单测试套件
└── .github/
    └── workflows/
        └── ci.yml              # GitHub Actions CI 流水线 (Ubuntu / Windows)
```

---

## 📄 开源协议
基于 [MIT License](LICENSE) 开源，遵循 [Agent Skills Open Standard](https://agentskills.io/home)。
