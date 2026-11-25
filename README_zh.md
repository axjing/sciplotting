# sciplotting · 顶刊与顶会科研配图 Agent Skill (v3.0.0)

[English](README.md) | [中文说明](README_zh.md)

---

全场景科研绘图技能包，符合 [Agent Skills 开放标准](https://agentskills.io/home)，支持 Nature / Science / Cell / PNAS / Lancet / NEJM 等顶刊，以及 NeurIPS / ICML / ICLR / CVPR 等 AI/计算顶会官方投稿规范。面向全球顶级研究机构（DeepMind, OpenAI, Anthropic, DeepSeek）标准设计，原生兼容 Claude Code、Codex、Cursor、Goose、VS Code、Antigravity 等所有主流 AI 编程工具与 Coding Agent。

---

## ✨ 核心特性 (v3.0 顶级出版升级)
- 📐 **1:1 无缩放物理排版 (1:1 No-Scaling Principle)**：画布物理尺寸精准对齐 Nature (89mm/180mm) 及 NeurIPS (5.5in)、ICML (3.25in/6.75in)，在 LaTeX 中以 `width=\linewidth` 导入恰为 100% 黄金字号，彻底告别二次压缩引起的字体畸变。
- 🖋️ **双轨排版与 TeX 数学融合**：支持生物医学顶刊无衬线（Arial/Helvetica）与 AI 顶会衬线（Times New Roman + STIX 数学公式引擎），配图公式与 LaTeX 正文完美融合。
- 📝 **图表自包含性与四段式图注**：自动伴生输出符合顶刊规范的标准 Caption（含核心结论短语、实验背景、误差与检验定义、图元释义），满足“脱离正文亦能自成一体”的学术铁律。
- 🎯 **Tufte 直接标注准则 (Direct Labeling)**：内置曲线末端直接标注，消除孤立图例框，极大降低审稿人视线来回跳跃的认知负荷。
- 📊 **统计严谨性与配对连线**：杜绝光秃柱状图；为前后对照或同一测试集实验提供**配对斜率连线图 (Paired Slopegraph)**；对极小样本 ($n < 5$) 强制切换蜂群散点图。
- 🤖 **代码级视觉自愈质检闭环**：`verify_render.py` 检测到边缘截断、刻度贴边或对比度不足时，直接输出**确定性的可执行 Python 自愈补丁代码**，让 Coding Agent 具备全自动重绘修复闭环。
- 🎨 **顶刊标准色板库与色盲合规**：结构化内置 Nature、Okabe-Ito、Science、Cell 等经典色板，自动执行 Brettel-Vienot CVD 三种色盲模拟与 CIE $\Delta E$ 检验。
- 🧩 **多子图物理对齐拼版**：内置 `FigureComposer` 编排引擎，解决 Nature/Science 组合主图（Fig 1a-f）绘图区内框物理对齐顽疾。
- 🏗️ **研发架构与 AI 系统图引擎 (`generate_arch_svg.py`)**：新增 Track B **零依赖自包含 HTML + 内联 SVG** 引擎，服务日常技术设计文档（RFC）、模型张量流、3D 并行集群拓扑、MoE 推理与 Agent 编排图，内置一键 `Copy SVG`。
- 🩺 **环境体检诊断 (`doctor.py` & `/sci-doctor`)**：一键检测 Python 科学包、R、LaTeX 与学术/工程字体就绪状态。

---

## 📦 一键安装

### 前置依赖
- **Node.js ≥ 22.20**（用于运行 `skills` CLI 安装工具）
- **Python ≥ 3.9**（运行绘图脚本可选；Agent 调用规范无需 Python 环境）
- 可选依赖库：`pip install matplotlib numpy pandas scipy pillow`

### 1. 从 GitHub 远程直接安装（推荐）
无需先手动克隆代码仓库，直接在终端中执行即可全局安装到所有已识别的兼容 Agent：
```bash
npx skills add axjing/sciplotting -g --all
```

参数说明：
- `axjing/sciplotting`：GitHub 仓库地址（支持完整 URL `https://github.com/axjing/sciplotting`）
- `-g`：全局安装，所有项目与对话会话均可调用
- `--all`：自动识别并安装到所有兼容的 Agent 工具

### 2. 安装到指定的 Agent
仅将技能安装到你当前日常使用的指定编程工具：
```bash
# 示例：仅安装到 Claude Code + Codex + Cursor
npx skills add axjing/sciplotting -g -a claude-code codex cursor
```

支持的主流 Agent 清单：
Claude Code、Anthropic Codex、Cursor、Goose、VS Code、OpenCode、Letta、Gemini CLI、GitHub Copilot 等 70+ 工具。

### 3. Windows 兼容说明
Windows 系统下若因权限限制无法创建符号链接（symlink），可添加 `--copy` 参数切换为文件复制模式：
```bash
npx skills add axjing/sciplotting -g --all --copy
```

### 4. 本地源码安装（适用于二次开发/离线使用）
```bash
git clone https://github.com/axjing/sciplotting.git
cd sciplotting
npx skills add . -g --all
```

### 5. 验证安装与卸载
```bash
# 查看全局已安装技能
npx skills list -g

# 更新技能到最新版本
npx skills update sciplotting -g

# 卸载技能
npx skills remove sciplotting -g
```

---

## 🚀 核心功能快速上手

### 1. 多子图主图联合拼版 (Figure 1 复合大图)
解决 Nature / Science 投稿时各小图字体失调与轴对不齐的顽疾：
```bash
python scripts/python/compose_figure.py \
  --journal nature-double \
  --output Fig1_master_composite.pdf
```

### 2. 临床生存分析曲线 (Kaplan-Meier + 风险人群表)
带有时间对齐的 Number at Risk 表、95% 置信区间与 Log-rank 检验：
```bash
python scripts/python/plot_survival.py \
  --journal nature-single \
  --output Fig2_survival.pdf
```

### 3. Meta 分析与风险比森林图 (Forest Plot)
严谨呈现 RCT 效应量、逆方差样本权重与底部合并效应棱形 (Diamond)：
```bash
python scripts/python/plot_forest.py \
  --journal nature-single \
  --output Fig3_forest.pdf
```

### 4. AI 标杆与计算标度律 (Scaling Laws / Pareto Frontier)
绘制计算量 vs 测试损失的双对数标度律与帕累托前沿图：
```bash
python scripts/python/plot_benchmark.py \
  --type scaling \
  --output Fig4_scaling.pdf
```

### 5. 定量统计图 (均值柱 + SEM + 离散样本散点叠加)
```bash
python scripts/python/plot_stats.py \
  --type bar \
  --journal nature-single \
  --palette nature_main_5 \
  --output Fig5_bar.pdf
```

### 6. 高通量组学差异火山图 (带防重叠引线标注)
```bash
python scripts/python/plot_omics.py \
  --type volcano \
  --journal nature-single \
  --output Fig6_volcano.pdf
```

### 7. 纯 Python 矢量机制图 (零 LaTeX 依赖)
```bash
python scripts/python/draw_diagram.py \
  --template pathway \
  --journal nature-double \
  --output Fig7_pathway.pdf
```

### 8. R / ggplot2 顶刊主题使用 (生信与单细胞推荐)
```r
source("scripts/r/global_style.R")

# 自动注入 Arial 7pt 无衬线轴线与 Nature 5 色板
p <- ggplot(df, aes(x = Group, y = Value, fill = Group)) +
  geom_bar(stat = "identity", width = 0.55) +
  scale_fill_nature("nature_main_5") +
  theme_nature(base_size = 7)

# 自动匹配 Nature 单栏 89 mm 宽度高保真导出
save_journal_figure(p, "Fig8_R_nature.pdf", journal = "nature-single")
```

### 9. 视觉自愈质检与色盲无障碍审计
```bash
# 像素级边缘裁剪、截断与动态对比度核查
python scripts/python/verify_render.py Fig1_master_composite.png --journal nature-double

# 色盲仿真与 Delta E 色差矩阵审计
python scripts/python/check_palette.py --palette nature_main_5 --format markdown
```

### 10. 研发系统与 AI 架构图生成 (Track B: 自包含 HTML + SVG)
面向日常技术设计文档（RFC）、模型与集群设计，一键生成浏览器双击即开且支持一键复制 SVG 的架构图：
```bash
# 支持预设: moe-serving, transformer-block, 3d-parallel, agent-loop, data-flywheel, rfc-delta
python scripts/python/generate_arch_svg.py --type moe-serving --output arch_moe.html

# 运行环境依赖体检
python scripts/python/doctor.py
```

---

## 📁 技能包目录结构

```
sciplotting/
├── SKILL.md                    # 【主控】Agent 执行入口：元数据、5步工作流、多模态自愈闭环
├── README.md                   # 【使用说明】英文主文档
├── README_zh.md                # 【使用说明】中文完整指南
├── .claude-plugin/             # Claude Code 插件市场与清单配置
├── .codex-plugin/              # OpenAI Codex 插件清单配置
├── commands/                   # 快捷命令 (/sci-arch, /sci-doctor)
├── assets/
│   └── palettes.json           # 结构化色值库：分类/连续/分歧/荧光/强调色全场景
├── references/
│   ├── journal_specs.md        # 顶刊投稿硬规范：尺寸/分辨率/字体/文件格式
│   ├── figure_types.md         # 八类配图定义、适用场景与最佳实践
│   ├── diagram_specs.md        # 流程/机制/装置图的排版符号与布局规范
│   ├── architecture_specs.md   # 【Track B】DeepMind Clean HTML+SVG 架构图设计规范
│   ├── arch_types/             # 6 大 AI/系统研发架构原语指南 (MoE/3D并行/RFC)
│   ├── compliance_checklist.md # 投稿前 7 维度合规校验清单
│   └── palette_guide.md        # 色板选型决策树 + 色盲友好灰度适配说明
├── scripts/
│   ├── python/
│   │   ├── global_style.py     # 顶刊风格全局配置（统一字体/线宽/色板/毫米转换）
│   │   ├── compose_figure.py   # 【多子图拼版】主图联合编排器 (GridSpec, a-d 标号)
│   │   ├── plot_stats.py       # 定量统计图生成器（柱/箱/线/散点+误差棒+显著性）
│   │   ├── plot_survival.py    # 【临床图】Kaplan-Meier 生存分析曲线与风险人群表
│   │   ├── plot_forest.py      # 【临床图】Meta 分析与风险比 (HR/RR) 森林图
│   │   ├── plot_benchmark.py   # 【AI/前沿】帕累托最优、标度律与多维雷达图
│   │   ├── plot_omics.py       # 组学图生成器（热图/火山图/PCA/富集气泡图）
│   │   ├── draw_diagram.py     # 矢量示意图生成器（流程/通路/微流控芯片）
│   │   ├── generate_arch_svg.py# 【Track B】声明式与预设 HTML+SVG 系统架构图引擎
│   │   ├── verify_arch_svg.py  # 【Track B】SVG 几何碰撞、文本溢出与 WCAG 对比度审计
│   │   ├── doctor.py           # 只读环境依赖体检脚本 (Track A + Track B)
│   │   ├── check_palette.py    # 配色合规校验（色盲模拟/灰度对比度/感知均匀性）
│   │   └── verify_render.py    # 【视觉质检】像素级边缘截断 + Track B SVG 联合审计
│   ├── r/
│   │   ├── global_style.R      # R / ggplot2 顶刊主题与色板注入引擎
│   │   └── demo_plot.R         # R 语言标准绘图与导出脚本示例
│   ├── tikz/
│   │   ├── linear_workflow.tex     # 线性技术路线图模板 (已过 pdflatex 编译)
│   │   ├── parallel_workflow.tex   # 并行多模块实验流程图模板 (已过 pdflatex 编译)
│   │   ├── signaling_pathway.tex   # 信号通路/分子机制图模板 (已过 pdflatex 编译)
│   │   └── apparatus_schematic.tex # 实验装置/结构示意图模板 (已过 pdflatex 编译)
│   └── mermaid/
│       └── diagram_templates.md    # 轻量级流程图模板（生信/CONSORT/机制回路）
├── tests/
│   ├── test_sciplotting.py     # Track A 科研绘图回归测试套件 (22 组用例)
│   └── test_arch_svg.py        # Track B 架构图引擎、几何对比度质检与诊断测试套件
└── .github/
    └── workflows/
        └── ci.yml              # GitHub Actions 跨平台 (Ubuntu/Windows) CI 流水线
```

---

## 🛠️ 常用参数速查

### 期刊版面预设 (`--journal`)
| 选项 | 适用出版物 | 单栏宽度 | 双栏宽度 |
| :--- | :--- | :--- | :--- |
| `nature-single` / `nature-double` | Nature, Nature Communications, Nature Methods | 89 mm | 180 mm |
| `science-single` / `science-double` | Science, Science Advances, Science Immunology | 55 mm | 178 mm |
| `cell-single` / `cell-double` | Cell, Cancer Cell, Immunity, Molecular Cell | 85 mm | 174 mm |
| `pnas-single` / `pnas-double` | PNAS (Proc. Natl. Acad. Sci. U.S.A.) | 86 mm | 178 mm |
| `lancet-single` / `lancet-double` | The Lancet 系列期刊 | 85 mm | 175 mm |
| `nejm-single` / `nejm-double` | New England Journal of Medicine | 86 mm | 178 mm |

### 内置色板预设 (`--palette`)
- **离散分类色**：`nature_main_5`（Nature 低饱和 5 色）、`okabe_ito_8`（色盲绝对友好 8 色）、`science_classic_6`、`cell_press_6`、`nejm_classic_5`
- **连续数值色**：`viridis`（感知均匀）、`plasma`（高对比）、`cividis`（全色盲无障碍优化）
- **双极分歧色**：`RdBu`（经典差异上调红/下调蓝）、`PRGn`（色盲友好紫/绿差异）
- **显微多通道**：`dual_channel`（绿 + 品红）、`triple_channel`（青 + 品红 + 黄）

---

## ❓ 常见问题 (FAQ)

**Q：安装后 Agent 提示找不到技能？**  
A：请确认技能文件夹名与 `SKILL.md` 中 `name` 字段完全一致（均为 `sciplotting`）；并尝试重启 Coding Agent 重新加载技能缓存。

**Q：没有安装 LaTeX/TeXLive 环境，能使用示意图与流程图功能吗？**  
A：完全可以！运行纯 Python 脚本 `scripts/python/draw_diagram.py` 即可直接生成同等专业度的矢量 PDF/SVG 示意图，零额外环境依赖。

**Q：导出的 PDF 字体在不同操作系统中打开会发生跑版或缺失吗？**  
A：不会。`global_style.py` 严格配置了 `pdf.fonttype = 42`（TrueType 字体完全嵌入），保证跨 Mac、Windows、Linux 与出版商排版系统打开时 100% 字体保真。

**Q：可以直接输入我自己的 CSV 数据文件进行绘图吗？**  
A：可以。通过 `--data your_data.csv` 参数传入即可；缺省该参数时脚本会自动生成具有标准学术特征的模拟数据方便调试。

**Q：可以用于商业项目或专利申请配图吗？**  
A：完全可以。本技能代码与色板规范遵循开放学术协议，所用色板均为国际学术界公开标准，可自由用于学术论文、学术专著、基金申报书及专利撰写。

---

## 📄 许可证
遵循 MIT 许可证及 [Agent Skills 开放标准](https://agentskills.io/home)，允许自由使用、分发与二次定制。
