# 顶刊与顶会论文配图 10 维度合规自检清单 (Publication Compliance Checklist)

在将配图提交至 Nature, Science, Cell, PNAS, The Lancet, NEJM 或国际人工智能与计算顶会（NeurIPS, ICML, ICLR, CVPR, IEEE TPAMI）前，请逐条执行以下 10 个维度的严格自检。

---

## 维度 0：图表自包含性与四段式图注 (Self-Containment & Caption)

- [ ] **具备 Takeaway 核心结论标题**：图注首句必须以粗体短语陈述该图的核心科学论点（例如：**`Fig. 1 | Scalable pretraining achieves Pareto optimality in sample efficiency.`**），拒绝平铺直叙。
- [ ] **实验背景交代清楚**：简要交代样本来源、数据集名称、独立生物学或随机种子重复次数 $n$。
- [ ] **严密定义不确定性**：完整定义误差棒含义（如 `Data represent mean ± s.d.` 或 `median ± IQR` 或 `95% bootstrap confidence intervals`），写清统计检验名称（如 `two-sided paired t-test`）与显著性阈值。
- [ ] **符号与缩写无遗漏释义**：图内的特殊符号、标记形状、虚实线型与非通用缩写在图注中均有清晰对照。

---

## 维度 1：物理尺寸与 1:1 无缩放排版 (1:1 Physical Sizing & No-Scaling)

- [ ] **1:1 物理尺寸严格对应**：画布物理宽度（`figsize`）与论文排版单栏或通栏完全一致（如 Nature 单栏 89 mm / 3.5 in；NeurIPS 5.5 in；ICML 单栏 3.25 in / 双栏 6.75 in），绝无在 LaTeX 中通过 `width=\linewidth` 强制压缩导致的缩放变形。
- [ ] **高度未超标**：整图总高度未超过期刊或会议规定的最大版面高度（通常 $\le 225 – 247\ \text{mm}$）。

---

## 维度 2：色彩无障碍与全局语义绑定 (Accessibility & Semantic Persistence)

- [ ] **杜绝纯红-纯绿直接对比**：在同一子图中未同时使用纯红 (#FF0000) 和纯绿 (#00FF00) 作为分类或对立数据标签。
- [ ] **色盲模拟通过**：经由 Protanopia、Deuteranopia 与 Tritanopia 算法模拟后，所有组别与曲线依然清晰可辨（CIE $\Delta E \ge 10$）。
- [ ] **连续色板物理均匀**：热图、密度图彻底摒弃 `jet` / `rainbow`，全部采用 `viridis`、`plasma`、`cividis` 等感知线性均匀色阶。
- [ ] **全篇色彩语义强绑定**：同一概念（如 Baseline 始终为中性灰、核心创新方法始终为珊瑚红/学术蓝）贯穿全篇所有主图与附图，绝无同名模型/组别在各图内颜色乱换的现象。

---

## 维度 3：字体、字号阶梯与 TeX 生态融合 (Typography & TeX Ecosystem)

- [ ] **字体字族领域契合**：
  - 生物医学/综合顶刊（Nature/Science/Cell）：统一使用清晰无衬线字体（Arial/Helvetica）；
  - AI 顶会/物理（NeurIPS/ICML/ICLR）：使用与正文一致的衬线字体（Times/Nimbus Roman）并配置 `mathtext.fontset = 'stix'`。
- [ ] **字号阶梯符合标准**：
  - 子图标号 (Panel Labels **a**, **b** / **A**, **B**)：**8.0 – 9.0 pt 粗体**；
  - 坐标轴标题与主图例：**7.0 – 8.0 pt**；
  - 刻度标签与次要注释：**6.0 – 7.0 pt**；
  - **全图绝对无任何文字小于 5.0 pt**。
- [ ] **矢量字体 100% 嵌入**：导出 PDF 时设置 `pdf.fonttype = 42`（TrueType 嵌入），禁止栅格化 Type 3 字体。

---

## 维度 4：统计真实性、不确定性与配对表达 (Statistical Honesty & Paired Data)

- [ ] **离散样本点显式展示**：柱状图当 $n \le 20$ 时，必须叠加密度散点（Jittered Scatter），禁止光秃柱状图。
- [ ] **极小样本 ($n < 5$) 禁用箱线图**：小样本数据改用带均值线的蜂群散点图（Strip Plot），不使用误导性的箱体或小提琴图。
- [ ] **配对实验强制使用连线点图**：前后对照或同一测试集配对实验使用连线（Paired Slopegraph），禁止拆分为两个无关联的独立柱状图。
- [ ] **禁止恶意截断纵轴**：柱状图起点严禁从非零开始；若必须局部放大，改用折线图或绘制显式的波浪断裂线。

---

## 维度 5：坐标轴语法与 ISO 80000-1 度量衡 (Axis Physics & ISO Syntax)

- [ ] **物理量与单位分离清晰**：物理量使用数学斜体，单位使用正体并置于括号内，如 $t\ (\text{s})$, $\text{Latency}\ (\text{ms})$, $\text{Accuracy}\ (\%)$。
- [ ] **对数坐标次级刻度开启**：对数坐标轴开启次级刻度线（Minor Ticks），反映对数非线性分布；指数刻度格式化为标准科学计数法 $10^3, 10^6$，禁止出现粗糙的 `1e+03`。

---

## 维度 6：认知负荷与直接标注准则 (Cognitive Ergonomics & Direct Labeling)

- [ ] **高信噪比直接标注**：折线图与标度律曲线优先在各线末端直接标注名称（Line-end annotation），减少审稿人反复查阅图例的认知负荷。
- [ ] **数据-油墨比最优化**：去除无信息量的重背景色、三维立体阴影、装饰性渐变与多余边框（保留 Left 和 Bottom，去除 Top 和 Right）。

---

## 维度 7：原始图像完整性与物理标尺 (Imaging Integrity)

- [ ] **内置物理标尺 (Scale Bars)**：显微摄影与电镜图像右下角贴有清晰实体标尺，并在图注中明确说明实际物理长度。
- [ ] **未做局部非线性篡改**：绝无对单一部分图像进行局部擦除、局部对比度篡改；胶图条带拼接处保留清晰虚线分割并在图注中声明。

---

## 维度 8：多子图真正物理对齐与网格统一 (Multi-Panel Baseline Alignment)

- [ ] **绘图区垂直脊线物理对齐**：同一列各子图的 Y 轴纵向脊线（Spine）完全处于同一物理垂线上（通过 `fig.align_ylabels()` 消除因刻度字符长短导致的内框凹凸）。
- [ ] **子图标号左上对齐**：子图序号严格在各子图有效区域左上方整齐划一，未与 Y 轴标题或最高数据点发生遮挡碰撞。

---

## 维度 9：视觉几何与自动化代码级自愈质检 (Visual QC & Self-Healing)

- [ ] **零边缘截断 (Zero Edge Clipping)**：运行 `verify_render.py` 诊断通过，画布四周无轴标签、刻度数字溢出画布。
- [ ] **物理精度达标**：矢量导出格式正常，光栅图物理印刷分辨率 $\ge 600\ \text{DPI}$。
- [ ] **动态对比度充足**：Michelson 对比度 $\ge 0.50$，文字与基线颜色使用深黑度 `#262626`，杜绝浅灰发虚。
