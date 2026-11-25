# 顶刊与顶会配图硬规范速查手册 (Publication Specifications)

本规范整理自 Nature Portfolio、Science (AAAS)、Cell Press、The Lancet、NEJM，以及国际顶级人工智能与计算会议（NeurIPS, ICML, ICLR, CVPR, ICCV, IEEE TPAMI）的官方出版规范（Author Guidelines / Formatting Instructions），用于指导科研图表的物理尺寸设定、排版字体、坐标轴语法、线宽控制与矢量导出。

---

## 1. 核心期刊与学术顶会版面物理尺寸

学术排版采用网格分栏制。在绘图初始化时，**画布物理尺寸（`figsize`）必须 100% 精确匹配最终论文的印刷栏宽（1:1 无缩放物理排版原则，The 1:1 No-Scaling Principle）**。
严禁在大画布绘制后再于 LaTeX 中使用 `\includegraphics[width=\columnwidth]` 强制大幅缩小，否则会导致字号缩小为无法辨认的蚂蚁字、线条细如蛛丝。

| 出版机构 / 会议期刊 | 单栏宽度 (Single Column) | 1.5 栏 / 跨栏 (1.5 Column) | 双栏/通栏 (Double Column) | 最大允许高度 (Max Height) | 排版风格推荐 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Nature Portfolio** (Nature, Nat Comms) | **89 mm** (3.50 in) | **120 – 136 mm** (4.72 – 5.35 in) | **180 mm** (7.08 in) | 247 mm | 无衬线 (Arial/Helvetica) |
| **Science** (AAAS 系列) | **55 mm** (2.17 in) | **120 mm** (4.72 in) | **178 mm** (7.00 in) | 250 mm | 无衬线 (Helvetica/Arial) |
| **Cell Press** (Cell, Cancer Cell) | **85 mm** (3.35 in) | **114 mm** (4.49 in) | **174 mm** (6.85 in) | 235 mm | 无衬线 (Arial) |
| **NeurIPS / ICLR** (AI 顶会单栏制) | **139.7 mm** (5.50 in) | – | – | 209.5 mm (8.25 in) | 衬线 (Times/STIX) 或无衬线 |
| **ICML / CVPR / ICCV** (AI 顶会双栏制) | **82.55 mm** (3.25 in) | – | **171.5 – 174.6 mm** (6.75 – 6.875 in) | 228.6 mm (9.00 in) | 衬线 (Times) 匹配 LaTeX 正文 |
| **IEEE TPAMI / Transactions** | **88.9 mm** (3.50 in) | – | **181.8 mm** (7.16 in) | 240 mm | 衬线 (Times) 或 Helvetica |
| **PNAS** | **86 mm** (3.38 in) | **114 mm** (4.49 in) | **178 mm** (7.00 in) | 225 mm | 无衬线 (Arial) |
| **The Lancet** | **85 mm** (3.35 in) | 120 mm (4.72 in) | **175 mm** (6.89 in) | 240 mm | 无衬线 (Arial) |
| **NEJM** (新英格兰医学杂志) | **86 mm** (3.38 in) | 125 mm (4.92 in) | **178 mm** (7.00 in) | 230 mm | 无衬线 (Arial) |

> [!IMPORTANT]
> **1:1 无缩放物理排版铁律 (The 1:1 No-Scaling Principle)**：
> - 投递 Nature 单栏时：设置 `figsize=(3.5, 2.8)`（英寸），对应 89 mm。
> - 投递 NeurIPS 时：设置 `figsize=(5.5, 3.8)`（英寸），对应全文本栏宽。
> - 投递 ICML/CVPR 单栏时：设置 `figsize=(3.25, 2.6)`（英寸），对应 82.55 mm。
> 这样在 LaTeX 中导入 `\includegraphics[width=\linewidth]{fig.pdf}` 时，图内文字尺寸与论文正文字号恰好呈现黄金比例，绝无任何拉伸与压缩。

---

## 2. 国际度量衡与物理量标注规范 (ISO 80000-1 Syntax)

坐标轴标注是体现科研严谨性的首要窗口。严禁使用不规范的口语化标注或代码原生变量名（如 `Loss_val`, `acc_score`）。

### 2.1 物理量与单位分离法则
按照 ISO 80000-1 国际标准，物理量数值为纯数，应表示为“物理量 / 单位”：
1. **推荐表示法一（正斜杜绝混淆）**：物理量使用数学斜体，单位使用正体并置于括号内。
   - 正确：$t\ (\text{s})$, $T\ (\text{K})$, $\text{Concentration}\ (\mu\text{M})$, $\text{Latency}\ (\text{ms})$
   - 错误：`Time (s)`, `t(s)`, `conc(uM)`
2. **推荐表示法二（比值除号法）**：物理量符号除以测量单位。
   - 正确：$t\ /\ \text{s}$, $E\ /\ \text{keV}$, $\text{Speed}\ /\ (\text{m}\cdot\text{s}^{-1})$
3. **无量纲量（Dimensionless Quantities）**：
   - 准确率、F1 分数、归一化比值无单位，直接写清物理意义与百分比标号，如：$\text{Accuracy}\ (\%)$, $\text{Normalized Intensity}\ (\text{a.u.})$。

### 2.2 对数坐标（Log Scale）与数学刻度规范
- **禁止原始编程字符**：绝不可出现 `1e+20`、`1e-04` 这种 Matplotlib 默认生成的粗糙文本，必须使用 LaTeX 格式化为指数上标：$10^{20}$, $10^{-4}$。
- **次级刻度线（Minor Ticks）强制要求**：对数坐标轴必须开启次级刻度线（在 2, 3, 4...9 处），体现对数空间的非线性疏密感。

---

## 3. 字体体系与双轨排版生态 (Typography & TeX Ecosystem)

根据学术领域与投稿宿主环境，采用双轨字体策略：

### 3.1 领域双轨策略
1. **生命科学 / 医学 / 综合顶刊（Nature, Science, Cell, Lancet, NEJM）**：
   - 全图统一使用**无衬线字体（Sans-Serif）**：`Helvetica`, `Arial`, `DejaVu Sans`。
   - 视觉特征：现代、极简、高清晰度，适合显微摄影与大密度统计图并置。
2. **人工智能 / 计算机顶会 / 理论物理（NeurIPS, ICML, ICLR, CVPR, IEEE）**：
   - 全图统一使用**衬线字体（Serif）**并配合数学公式引擎：`Times New Roman`, `Nimbus Roman`, `DejaVu Serif`。
   - 数学公式配置 `mathtext.fontset = 'stix'`，保证图内的 $x, y, \mathbf{W}, \mathcal{L}, \alpha$ 与 LaTeX 正文的公式完全无缝融合。

### 3.2 严苛字号阶梯 (Font Hierarchy)

| 元素层级 | 推荐字号 (磅数 pt) | 样式 | 说明 |
| :--- | :--- | :--- | :--- |
| **子图序号 (Panel Label)** | **8.0 – 9.0 pt** | **加粗 (Bold)** | Nature 为 **a**, **b**；Science/NeurIPS/Cell 为 **A**, **B** |
| **图表标题 / 核心结论注** | **7.0 – 8.0 pt** | 加粗或半粗 | 简明扼要，可作为 Takeaway title |
| **坐标轴标题 (Axis Label)** | **7.0 – 8.0 pt** | 常规 (Regular) | 物理量斜体，单位正体 |
| **图例文本 (Legend Text)** | **6.0 – 7.0 pt** | 常规 (Regular) | 优先直接标注，减少独立图例框 |
| **刻度标签 (Tick Label)** | **6.0 – 7.0 pt** | 常规 (Regular) | 数字清晰，避免多余小数位 |
| **统计显著性标注 / 注脚** | **5.0 – 6.0 pt** | 常规或上标 | **全图最小允许字号严禁低于 5.0 pt** |

---

## 4. 图像分辨率与格式导出标准

| 图像类别 | 最低分辨率 (DPI) | 推荐导出格式 | 技术指标 |
| :--- | :--- | :--- | :--- |
| **纯线条矢量图 (Line Art)** | **1000 – 1200 DPI** | **PDF (首选矢量)**, EPS, SVG | 必须设置 `pdf.fonttype = 42`（TrueType 嵌入） |
| **组合图 (Combination)** | **500 – 600 DPI** | TIFF (LZW 压缩), PDF | 统计图与照片合并版，保留文字矢量图层 |
| **灰度/彩色摄影 (Halftone)** | **300 – 400 DPI** | TIFF (无损), 高清 PNG | 严禁局部过度调节对比度与锐化 |

---

## 5. 线条粗细与几何图元规范 (Line Weights)

- **坐标轴脊线 (Spines)**：`0.6 – 0.8 pt`（去除 Top 和 Right 轴，保留 Left 和 Bottom）。
- **主刻度线 (Major Ticks)**：`0.5 – 0.7 pt`，长度约 `3.0 – 3.5 pt`，方向向外 (`direction='out'`)。
- **次刻度线 (Minor Ticks)**：`0.4 – 0.5 pt`，长度约 `1.8 – 2.2 pt`，对数坐标必须开启。
- **数据核心折线 / 拟合线**：`1.0 – 1.5 pt`。
- **误差棒 (Error Bars)**：`0.8 – 1.0 pt`，端点横杠（cap size）$\le 2.0\ \text{pt}$ 或不设横杠。
- **网格辅助参考线**：`0.4 – 0.5 pt`，浅灰虚线（`alpha=0.4`），杜绝遮挡真实数据点。
