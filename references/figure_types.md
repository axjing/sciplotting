# 顶刊与顶会科研配图定义、设计准则与最佳实践指南

科研配图是论文论据传递与学术交流的第一媒介。顶级机构（DeepMind, OpenAI, Anthropic, DeepSeek, Nature Portfolio, Science/AAAS）对科研配图有着近乎苛刻的标准：**极高的数据-油墨比（Data-Ink Ratio）、绝对的自包含性（Self-Containment）、无可挑剔的统计真实性、与正文完全统一的排版物理学。**

---

## 0. 核心元规则：图表自包含性与四段式图注 (Self-Containment & 4-Part Caption)

在顶级学术论文审稿中，第一铁律是：**“图表必须自成一体，审稿人脱离正文亦能完全理解（Figures must be completely self-contained）”**。

每幅主图在生成代码的同时，必须配套生成标准的四段式图注草稿：
1. **核心科学结论标题 (Takeaway Title)**：以粗体短语陈述该图传达的核心结论（例：**`Fig. 2 | Model-X achieves Pareto efficiency and state-of-the-art generalization.`**），切忌使用平铺直叙的“XX对YY的影响”；
2. **实验设计与环境背景 (Context & Methodology)**：简明陈述实验条件、数据集或队列背景、自变量与因变量；
3. **统计学与不确定性严密定义 (Statistical & Uncertainty Rigor)**：
   - 显式声明样本量 $n$（如 $n=6$ independent runs / replicates）；
   - 严密定义误差棒含义（如 `Data represent mean ± s.d.` 或 `median ± IQR` 或 `95% bootstrap confidence intervals across 10,000 resamples`）；
   - 明确统计检验方法（如 `Two-tailed unpaired Welch's t-test` 或 `Log-rank Mantel-Cox test`）及显著性阈值；
4. **图元、缩写与视觉编码释义 (Encodings & Legend Definitions)**：
   - 详细定义图内的特殊标记、星号含义（`*P < 0.05`, `**P < 0.01`）、线型含义与非通用缩写。

---

## 1. 定量数据统计图 (Quantitative Statistical Figures)

### 1.1 统计表达与不确定性决策树 (Uncertainty Decision Tree)

```
确定要展示的统计分布类型
│
├── A. 极小样本 (n < 5)
│   └── 强制红线：严禁绘制箱线图、小提琴图或纯柱状图！
│   └── 正确做法：纯散点蜂群图 (Dot Plot / Strip Plot)，中间叠加一条粗横线代表均值或中位数。
│
├── B. 前后对照 / 配对实验 (Paired Experimental Design)
│   └── 强制红线：严禁绘制独立的双柱状图或独立箱线图！
│   └── 正确做法：配对斜率连线图 (Paired Slopegraph / Connected Points)，
│       用细灰线将每一位个体的前后状态连接起来，清晰呈现个体内部演变。
│
├── C. 描述生物/物理个体的真实分散范围 (Variability of Population)
│   └── 统计度量：采用 标准差 (Standard Deviation, SD) 或 四分位距 (IQR)。
│   └── 语义：告知读者 68% 或 50% 的个体落在什么区间内。
│
├── D. 比较两组均值估计的统计学可靠性 (Uncertainty of Mean Estimate)
│   └── 统计度量：采用 95% 置信区间 (95% CI) 或 标准误 (SEM)。
│   └── 现代 AI 推荐：采用 10,000 次重采样的分层 Bootstrap 95% 置信区间带。
│
└── E. 大样本非正态 / 重尾分布 (n > 30, 如强化学习奖励、长文本 Token 分布)
    └── 统计度量：箱线图叠加真实离散点、截断分位数均值 (IQM) 或小提琴图。
    └── 小提琴图约束：必须内置中位数横线与 IQR 骨架，严禁使用纯核密度外壳（防止 KDE 带宽虚饰双峰）。
```

### 1.2 Tufte 高信噪比准则：直接标注优先于孤立图例 (Direct Labeling)
- **拒绝视线跳跃**：在折线图、生长曲线、标度律曲线中，**优先在每条曲线的终点右侧直接标注组别名或模型名**（Line-end Callouts），避免读者在右上角图例框和图内线条之间来回反复扫描；
- 仅当曲线终点极度聚集碰撞、且力导向避让算法无法分开时，才降级使用右上角紧凑图例。

### 1.3 避坑红线 (Red Flags)
1. ❌ **严禁光秃柱状图 (Dynamite Plunger Plots)**：仅有柱子加一根 T 型误差棒，隐藏了样本分布和 $n$ 值。小样本 $n \le 20$ 必须叠加密度散点。
2. ❌ **严禁隐匿非零 Y 轴起点 (Zero Baseline Violations)**：柱状图的高度直接对应数值大小，Y 轴底端**必须从 0 开始**；若必须局部放大，改用折线图或点图，或在折断处绘制显式的破轴波浪双斜线。
3. ❌ **严禁混淆 SD 与 SEM**：图注中必须明确写明误差棒含义，不可混用。

---

## 2. 高通量组学分析图 (High-Throughput Omics Figures)

### 2.1 核心定义与子类型
高维组学（转录组、蛋白组、单细胞、代谢组、微生物多样性）的压缩展示与模式识别。
- **聚类表达热图 (Clustered Heatmap)**：基因/蛋白在多样本间的差异表达谱，配有层次聚类树（Dendrogram）及样本注释色条。
- **火山图 (Volcano Plot)**：横坐标 $\log_2(\text{Fold Change})$，纵坐标 $-\log_{10}(P\text{-value})$ 或 $-\log_{10}(\text{FDR})$，标记差异显著基因。
- **降维图 (PCA / t-SNE / UMAP)**：展示细胞分群或样本空间分布，标出主要聚类置信椭圆 (95% CI)。
- **富集气泡图 (Pathway Enrichment Bubble)**：展示 GO/KEGG 通路富集，横轴为 Gene Ratio，纵轴为 Pathway 名称，气泡大小对应 Count，颜色对应校正 $P$ 值。

### 2.2 排版规范与配色原则
- **连续数值**：强制使用感知均匀色板（Perceptually Uniform Colormaps），如 `viridis`, `plasma`, `cividis`。
- **正负差异（中心为 0）**：使用对称分歧色板，经典推荐 `RdBu`（红上调/蓝下调）或色盲友好 `PRGn`（紫上调/绿下调）。
- **色阶映射范围 (vmax/vmin)**：必须对称截断极端离群值（例如 Z-score 截断在 $[-2, +2]$ 或 $[-3, +3]$），避免个别超大离群值将整个热图漂白。

### 2.3 避坑红线
1. ❌ **严禁使用 Jet / Rainbow 彩虹色板**：绿色中间存在非物理的亮度跃变，会凭空制造虚假边界。
2. ❌ **降维图缺失方差解释率**：PCA 轴必须注明解释方差百分比，如 `PC1 (42.5%)`。
3. ❌ **标签遮挡**：火山图显著基因标签禁止互相覆盖，必须使用防碰撞排布算法。

---

## 3. 实验成像与表征图 (Experimental Imaging & Characterization)

### 3.1 核心定义与子类型
仪器原始微观/介观数据的直接呈现。
- **免疫荧光共聚焦 (Confocal Immunofluorescence)**：多通道荧光标记与共定位（Merge 图）。
- **电子显微图 (SEM / TEM / Cryo-EM)**：超微结构、晶格条纹与纳米尺度形貌。
- **蛋白免疫印迹 (Western Blot) / 核酸凝胶 (DNA Agarose Gel)**：特异性条带及其分子量 Marker。
- **材料与化学谱图 (XRD / NMR / FTIR / Raman / Mass Spectrometry)**：衍射峰位与光谱特征峰。

### 3.2 排版规范与配色原则
- **荧光成像通道分配**：
  - 双通道：**绿色 + 品红 (Green + Magenta)**，代替传统的红绿双染，色盲读者能够清晰分辨共定位产生的白/亮粉区域。
  - 三通道：**青色 + 品红 + 黄色 (Cyan + Magenta + Yellow)**，或 **蓝 (DAPI) + 绿 (Target 1) + 橙红 (Target 2)**。
  - 必须提供各通道拆分的灰度图（人类肉眼对灰度对比度的敏感度远高于彩色单通道）。
- **标尺 (Scale Bar)**：
  - 右下角贴附纯白或纯黑标尺，标尺线宽 1.5 – 3 pt，长度清晰可见；
  - 必须在图例中指明实际长度：“Scale bars: $20\ \mu\text{m}$ (main), $5\ \mu\text{m}$ (inset)”。
- **WB 条带**：
  - 紧密裁剪条带上下必须保留至少 3-5 倍条带高度的背景，证明无拼接剪贴；
  - 侧面必须标注明确的蛋白质分子量（kDa）刻度。

### 3.3 避坑红线
1. ❌ **严禁非线性对比度调节**：禁止局部调节伽马值、擦除背景噪点或拼接不同胶的条带且不加虚线隔开。
2. ❌ **未注明的裁切与插图**：放大图必须用方框标出取样原位，并在方框与插图间建立对应连线。

---

## 4. 机制原理与模式图 (Mechanism & Conceptual Schematics)

### 4.1 核心定义与子类型
论文科学思想的最高度抽象总结，常作为最后一幅主图或 Graphical Abstract。
- **信号转导通路图 (Signaling Transduction Pathway)**：配体-受体结合、胞内激酶级联磷酸化、入核转录。
- **分子机制模型图 (Molecular Mechanism Schematic)**：受体构象改变、别构效应、催化口袋结合。
- **图文摘要 (Graphical Abstract)**：面向大众与跨学科读者的单图论文全貌概括。

### 4.2 排版规范与配色原则
- **3 层色彩层级法则**：
  - 纯白或极浅背景（灰色 5%）；
  - 结构性次要元件（细胞膜、核膜、非核心辅因子）统一采用中性灰阶（#CED4DA ~ #8C8C8C）；
  - **全图只允许 1 种主强调色（Primary Accent）**高亮核心突破分子，另可配 1 种反向调节强调色。
- **标准符号语义**：
  - 激活/促进：实线箭头 ($\rightarrow$)；
  - 抑制/阻断：实线平头 T 字线 ($\dashv$)；
  - 物理结合：双向无箭头连线或接触面形变；
  - 易位/转运：虚线弯曲箭头。

### 4.3 避坑红线
1. ❌ **“彩虹糖”式无序配色**：全图五颜六色，每个蛋白换一个高饱和颜色，导致读者无法抓取核心机制。
2. ❌ **视觉通道过载**：过度使用 3D 渲染立体发光球体、阴影和渐变，导致学术专业性丧失。

---

## 5. 技术流程与方案图 (Technical Workflow & Pipelines)

### 5.1 核心定义与子类型
研究方案的具体操作工序与算法逻辑流。
- **实验技术路线图 (Experimental Workflow)**：从队列收集、给药、取材到多指标检测的完整链条。
- **生物信息分析管线 (Bioinformatics Pipeline)**：Raw FASTQ $\rightarrow$ Filter $\rightarrow$ Alignment $\rightarrow$ Variant Call。
- **临床试验入组流程 (CONSORT Flow Diagram)**：筛选、入组、随机化、干预分配、失访与最终纳入统计。

### 5.2 排版规范与配色原则
- **流向标准**：一律由左向右（主流）或自上而下；禁止蛇形或反复回折连线。
- **模块化对齐**：使用统一大小的圆角矩形节点，内部文本水平垂直双向居中。
- **多阶段区分**：上方设置时间轴或阶段色带（如：`Phase 1: Discovery` $\rightarrow$ `Phase 2: Validation`）。

### 5.3 避坑红线
1. ❌ **箭头交叉缠绕**：节点排布不合理导致连线像迷宫蛛网。
2. ❌ **图标风格不一致**：部分图标使用拟物扁平，部分使用手绘线稿，导致视觉断裂。

---

## 6. 结构与装置示意图 (Structural & Apparatus Schematics)

### 6.1 核心定义与子类型
物质空间构型、工程器械或微流控装置的构造示意。
- **材料与微流控结构图 (Microfluidic & Material Architecture)**：微通道层叠、进样口、反应微腔。
- **合成/物理实验装置图 (Laboratory Setup Schematic)**：激光器、分束镜、流动反应器、质谱接口。
- **动物解剖与给药定位图 (Anatomical & In Vivo Model)**：立体定位注射脑区、皮下成瘤模型、导管植入。

### 6.2 排版规范与配色原则
- **工程级几何精度**：严格按比例绘制通道尺寸或在图注中明确“Not to scale (示意图)”。
- **材质区分**：液体用半透明（alpha=0.6），玻璃基底用灰蓝线性渐变，金属构件用低反光哑光银灰。
- **标注指引线**：使用带小圆点的指引折线指向关键结构，末端文字水平对齐。

### 6.3 避坑红线
1. ❌ **透视失真与逻辑错误**：3D 轴测角度不一致（例如俯视角与侧视角在同一图中违背几何投影）。
2. ❌ **缺乏流动方向指示**：流体或光路未在管路内部标注微小方向箭头。

---

## 7. 临床医学与流行病学专精配图 (Clinical & Epidemiological Figures)

### 7.1 Kaplan-Meier 生存分析曲线 (Survival Analysis)
- **必备核心元素**：
  - 阶梯式递减生存概率曲线 (Step Plot)，展示中位生存时间与平台期。
  - 95% 置信区间透明阴影带 (Greenwood 方差估计)。
  - 每一个无进展删失个体以十字刻度点 (`+`) 准确标记在阶梯拐角处。
  - **底部对齐风险人群表 (Number at risk table)**：必须与主图时间轴严格物理对齐，列出关键随访时间点各组依然在组的受访患者数。
  - Log-rank 检验 $P$ 值与风险比 Hazard Ratio (HR) 及 95% CI。

### 7.2 Meta 分析与随机对照试验森林图 (Forest Plot)
- **必备核心元素**：
  - 垂直无效参考线：$x = 1.0$ (比值比/风险比) 或 $x = 0.0$ (均数差)。
  - 点估计方块大小：面积与该研究的样本量权重（逆方差权重 Inverse-Variance Weight）成正比。
  - 水平须线：代表各试验的 95% 置信区间。
  - 效应量倾向说明：底部标注“$\longleftarrow$ Favours Treatment”与“Favours Control $\longrightarrow$”。
  - 汇总效应棱形 (Summary Diamond)：棱形横向对角线端点对应合并效应量的 95% CI 下限与上限。

---

## 8. 人工智能与前沿计算标杆图 (AI & Computational Benchmarks)

### 8.1 帕累托最优前沿图 (Pareto Frontier)
- 横轴为成本/代价（如推理时延 ms/token 或训练计算量 FLOPs），纵轴为标准评测表现（如 MMLU/HumanEval 得分）。
- 最优模型处于非支配凸包（Convex Hull）曲线上，使用高对比强调色；非前沿次优模型使用低对比度中性灰，气泡半径映射参数规模（Billion parameters）。

### 8.2 双对数标度律曲线 (Scaling Laws)
- 横纵坐标强制采用 $\log_{10}$ 对数尺度，展示计算量/Token 数与测试集交叉熵损失的幂律关系。
- 给出实线线性回归区间与虚线理论外推预测区间，注明幂律指数 $\alpha$ 与拟合优度 $R^2$。

---

## 9. 顶刊多子图复合大图板拼版规范 (Multi-panel Figure Composition)

### 9.1 统一缩放法则 (Uniform Scaling Rule)
- 严禁将各个独立绘制的子图拉伸变形以凑满版面。
- 拼版大图中，所有子图的坐标轴线宽一律为 0.8 pt，Tick 线宽 0.6 pt，刻度字号一律为 6.5 pt，轴标题一律为 7.5 pt。

### 9.2 子图标号规范 (Panel Labels)
- **Nature 家族**：加粗小写无衬线，如 **a**, **b**, **c**，位于子图外框左上方 1.5 mm 处。
- **Science / Cell**：加粗大写无衬线，如 **A**, **B**, **C**。
- **网格对齐**：并排子图必须顶部基线对齐，上下子图左侧 Y 轴必须垂直平齐。
