"""
compose_figure.py - 顶刊多子图拼版编排器 (Multi-Panel Figure Composer)

专为 Nature / Science / Cell 多子图大版面 (Figure 1a-f) 设计。
解决多子图字体失调、坐标轴粗细不一、标签位置对不齐等顶刊排版通病。
支持:
1. 声明式网格布局 (GridSpec) 与跨行跨列 (Row/Col Span)
2. 顶刊标准化子图标号注入 (Nature 风格 'a'-'z', Science/Cell 风格 'A'-'Z')
3. 动态代码绘制与外部矢量/光栅图 (PDF, PNG, SVG) 混合编排
4. 像素级基线与边距对齐，导出 100% 比例保真的印刷通栏大图
"""

import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.image as mpimg
from typing import Callable, Dict, List, Optional, Tuple, Union

# 导入全局样式引擎
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from global_style import (
    apply_journal_style,
    get_figsize,
    save_figure,
    align_axis_labels,
    direct_label_lines,
    generate_latex_snippet,
    get_semantic_palette,
    auto_repel_labels,
)


class FigureComposer:
    """
    顶刊多子图拼版编排核心类
    """

    def __init__(
        self,
        journal: str = "nature-double",
        nrows: int = 2,
        ncols: int = 2,
        aspect_ratio: float = 0.85,
        wspace: float = 0.35,
        hspace: float = 0.38,
        width_ratios: Optional[List[float]] = None,
        height_ratios: Optional[List[float]] = None,
    ):
        """
        初始化拼版画布
        journal: 期刊预设 (nature-single, nature-double, science-double, cell-double 等)
        nrows, ncols: 网格行列数
        aspect_ratio: 整体画布高宽比
        wspace, hspace: 子图水平与垂直间距
        """
        self.journal = journal.lower()
        self.publisher = self.journal.split("-")[0]
        apply_journal_style(journal=self.publisher)

        self.figsize = get_figsize(self.journal, aspect_ratio=aspect_ratio)
        self.fig = plt.figure(figsize=self.figsize)
        self.gs = gridspec.GridSpec(
            nrows,
            ncols,
            figure=self.fig,
            wspace=wspace,
            hspace=hspace,
            width_ratios=width_ratios,
            height_ratios=height_ratios,
        )
        self.panels = []

    def get_panel_label(self, index: int) -> str:
        """根据目标期刊风格生成标准化子图序号"""
        if self.publisher in ["nature", "lancet"]:
            # Nature / Lancet: 小写加粗 a, b, c, d
            return chr(ord("a") + index)
        else:
            # Science / Cell / PNAS / NEJM: 大写加粗 A, B, C, D
            return chr(ord("A") + index)

    def add_subplot(
        self,
        row_slice: Union[int, slice, Tuple[int, int]],
        col_slice: Union[int, slice, Tuple[int, int]],
        plot_func: Optional[Callable] = None,
        label: Optional[str] = None,
        label_offset: Tuple[float, float] = (-0.14, 1.06),
        label_fontsize: float = 8.5,
        **kwargs,
    ):
        """
        添加一个基于代码动态绘制的子图
        row_slice, col_slice: 切片语法，支持网格合并 (例如 0, slice(0, 2))
        plot_func: 回调函数，签名必须接收 (ax, **kwargs)
        label: 自定义序号 (缺省时按添加顺序自动生成 a, b, c / A, B, C)
        """
        # 处理切片转换
        r = slice(row_slice, row_slice + 1) if isinstance(row_slice, int) else (
            slice(row_slice[0], row_slice[1]) if isinstance(row_slice, tuple) else row_slice
        )
        c = slice(col_slice, col_slice + 1) if isinstance(col_slice, int) else (
            slice(col_slice[0], col_slice[1]) if isinstance(col_slice, tuple) else col_slice
        )

        ax = self.fig.add_subplot(self.gs[r, c])

        # 确定序号文字
        if label is None:
            label = self.get_panel_label(len(self.panels))

        # 注入标准子图序号 (顶级无衬线粗体)
        text_obj = ax.text(
            label_offset[0],
            label_offset[1],
            label,
            transform=ax.transAxes,
            fontsize=label_fontsize,
            fontweight="bold",
            va="top",
            ha="left",
            clip_on=False,
            color="#000000",
        )

        if plot_func:
            plot_func(ax, **kwargs)

        self.panels.append({
            "ax": ax,
            "label": label,
            "text_obj": text_obj,
            "row": r.start or 0,
            "col": c.start or 0,
        })
        return ax

    def add_image_panel(
        self,
        row_slice: Union[int, slice, Tuple[int, int]],
        col_slice: Union[int, slice, Tuple[int, int]],
        image_path: str,
        label: Optional[str] = None,
        label_offset: Tuple[float, float] = (-0.08, 1.05),
        label_fontsize: float = 8.5,
    ):
        """
        嵌入外部显微照片、电镜图或已有分析图
        """
        ax = self.add_subplot(
            row_slice,
            col_slice,
            label=label,
            label_offset=label_offset,
            label_fontsize=label_fontsize,
        )
        ax.axis("off")

        if os.path.exists(image_path):
            img = mpimg.imread(image_path)
            ax.imshow(img)
        else:
            # 文件不存在时绘制提示占位块
            ax.text(0.5, 0.5, f"[Image Placeholder:\n{os.path.basename(image_path)}]", ha="center", va="center", color="#8C8C8C", fontsize=7.0)
            ax.set_facecolor("#F8F9FA")

        return ax

    def align_panel_labels(self):
        """Align panel labels vertically by column and horizontally by row in figure space."""
        if len(self.panels) <= 1:
            return
        try:
            self.fig.canvas.draw()
        except Exception:
            return

        by_col: Dict[int, List[Dict]] = {}
        by_row: Dict[int, List[Dict]] = {}
        for p in self.panels:
            by_col.setdefault(int(p.get("col", 0)), []).append(p)
            by_row.setdefault(int(p.get("row", 0)), []).append(p)

        for col_panels in by_col.values():
            if len(col_panels) <= 1:
                continue
            min_x0 = min(p["ax"].get_position().x0 for p in col_panels)
            any_visible_axis = any(p["ax"].axison for p in col_panels)
            x_fig = min_x0 - (0.048 if any_visible_axis else 0.022)
            for p in col_panels:
                pos = p["ax"].get_position()
                if pos.width > 0:
                    new_x_axes = (x_fig - pos.x0) / pos.width
                    _, cur_y = p["text_obj"].get_position()
                    p["text_obj"].set_position((new_x_axes, cur_y))

        for row_panels in by_row.values():
            if len(row_panels) <= 1:
                continue
            max_y1 = max(p["ax"].get_position().y1 for p in row_panels)
            y_fig = max_y1 + 0.015
            for p in row_panels:
                pos = p["ax"].get_position()
                if pos.height > 0:
                    cur_x, _ = p["text_obj"].get_position()
                    new_y_axes = (y_fig - pos.y0) / pos.height
                    p["text_obj"].set_position((cur_x, new_y_axes))

    def save(self, filepath: str, dpi: int = 600, preview_png: bool = False):
        """导出出版级多子图拼版文件"""
        align_axis_labels(self.fig)
        self.align_panel_labels()
        save_figure(self.fig, filepath, dpi=dpi, preview_png=preview_png)
        plt.close(self.fig)

    def generate_caption_draft(
        self,
        headline: str,
        context: str,
        stats_def: str,
        encodings: str,
        fig_label: str = "Fig. 1"
    ) -> str:
        """
        生成符合顶刊与顶会自包含性规范的标准四段式图注草稿 (4-Part Figure Caption):
        1. 核心结论标题 (Takeaway Headline Title)
        2. 实验背景与方法 (Context & Methodology)
        3. 样本量与不确定性严谨定义 (Statistical & Uncertainty Rigor)
        4. 视觉编码、缩写与符号释义 (Visual Encodings & Symbol Glossary)
        """
        panels_str = f"a–{self.get_panel_label(max(0, len(self.panels) - 1))}"
        caption = (
            f"**{fig_label} | {headline.strip()}**\n\n"
            f"**{panels_str}**, {context.strip()} "
            f"{stats_def.strip()} "
            f"{encodings.strip()}"
        )
        return caption

    def to_latex_snippet(
        self,
        image_path: str,
        headline: str,
        context: str,
        stats_def: str,
        encodings: str,
        label: str = "fig:main",
        is_double_column: Optional[bool] = None
    ) -> str:
        """生成开箱即贴的 Overleaf / LaTeX 代码块"""
        caption = self.generate_caption_draft(headline, context, stats_def, encodings)
        if is_double_column is None:
            is_double_column = "double" in self.journal or "1.5" in self.journal
        return generate_latex_snippet(image_path, caption, label=label, is_double_column=is_double_column)


# =========================================================================
# 内置 Demo 绘制函数 (展示统计图、组学图与时间序列曲线的协同拼版)
# =========================================================================

def _demo_bar_panel(ax):
    import numpy as np
    groups = ["Baseline", "Variant-A", "Variant-B", "Ours"]
    means = [54.5, 68.2, 63.8, 84.4]
    sds = [2.8, 3.4, 2.9, 3.1]
    colors = ["#8C8C8C", "#4E79A7", "#76B7B2", "#E15759"]
    x = np.arange(len(groups))

    ax.bar(x, means, yerr=sds, capsize=2.5, color=colors, alpha=0.8, edgecolor="#262626", linewidth=0.8, error_kw={"elinewidth": 0.8, "ecolor": "#262626"})
    rng = np.random.default_rng(42)
    for i, m in enumerate(means):
        pts = rng.normal(m, sds[i], 6)
        ax.scatter(np.repeat(x[i], 6) + rng.normal(0, 0.04, 6), pts, color=colors[i], edgecolors="#262626", s=18, linewidth=0.6, alpha=0.9, zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels(groups, rotation=20, ha="right")
    ax.set_ylabel("Benchmark Score (%)")
    from global_style import add_significance_bracket
    add_significance_bracket(ax, 0, 3, 92.0, 2.5, text="***", text_offset=1.5)


def _demo_line_panel(ax):
    times = [0, 4, 8, 12, 24, 48]
    ctrl = [100.0, 98.2, 95.1, 93.4, 91.0, 89.2]
    treat = [100.0, 84.5, 62.1, 41.3, 22.8, 11.4]
    (l1,) = ax.plot(times, ctrl, marker="o", markersize=3.5, color="#8C8C8C", lw=1.2)
    (l2,) = ax.plot(times, treat, marker="s", markersize=3.5, color="#E15759", lw=1.2)
    ax.set_xlim(-2, 58)
    direct_label_lines(ax, [l1, l2], ["Baseline", "Ours"])
    ax.set_xlabel("Step (k)")
    ax.set_ylabel("Error Rate (%)")


def _demo_volcano_panel(ax):
    import numpy as np
    np.random.seed(42)
    n = 350
    fc = np.random.normal(0, 1.3, n)
    pval = np.random.uniform(0.0001, 1.0, n) * np.exp(-abs(fc) * 1.2)
    pval = np.clip(pval, 1e-12, 1.0)
    neg_p = -np.log10(pval)

    up = (fc >= 1.0) & (pval <= 0.05)
    down = (fc <= -1.0) & (pval <= 0.05)
    ns = ~up & ~down

    ax.scatter(fc[ns], neg_p[ns], c="#ADB5BD", s=10, alpha=0.5, edgecolors="none")
    ax.scatter(fc[down], neg_p[down], c="#4E79A7", s=14, alpha=0.85, edgecolors="none")
    ax.scatter(fc[up], neg_p[up], c="#E15759", s=14, alpha=0.85, edgecolors="none")
    ax.axvline(1.0, color="#8C8C8C", linestyle="--", lw=0.6)
    ax.axvline(-1.0, color="#8C8C8C", linestyle="--", lw=0.6)
    ax.axhline(-np.log10(0.05), color="#8C8C8C", linestyle="--", lw=0.6)
    ax.set_xlabel(r"$\log_{2}(\mathrm{Fold\ Change})$")
    ax.set_ylabel(r"$-\log_{10}(P\mathrm{-value})$")


def _demo_schematic_panel(ax):
    """绘制流程与机制小插图"""
    import matplotlib.patches as patches
    ax.axis("off")
    # 绘制微流控与靶点概念图
    b1 = patches.FancyBboxPatch((0.05, 0.45), 0.38, 0.40, boxstyle="round,pad=0.05", facecolor="#F8F9FA", edgecolor="#4E79A7", lw=0.8)
    b2 = patches.FancyBboxPatch((0.57, 0.45), 0.38, 0.40, boxstyle="round,pad=0.05", facecolor="#FEE2E2", edgecolor="#E15759", lw=0.8)
    ax.add_patch(b1)
    ax.add_patch(b2)
    ax.text(0.24, 0.65, "Target\nIdentification", ha="center", va="center", fontsize=6.0, color="#262626")
    ax.text(0.76, 0.65, "PROTAC\nDegradation", ha="center", va="center", fontsize=6.0, color="#B91C1C", fontweight="bold")
    arrow = patches.FancyArrowPatch((0.44, 0.65), (0.56, 0.65), arrowstyle="-|>,head_length=4,head_width=2.5", color="#262626", lw=1.0)
    ax.add_patch(arrow)
    ax.text(0.50, 0.22, "Targeted Ubiquitination Cascade", ha="center", fontsize=5.8, color="#64748B", style="italic")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)


def build_demo_figure(journal: str = "nature-double", output_path: str = "Fig1_composite.pdf", preview_png: bool = False):
    """构建四子图标准化主图 (Figure 1a-d) 示例"""
    composer = FigureComposer(journal=journal, nrows=2, ncols=2, aspect_ratio=0.72, wspace=0.32, hspace=0.35)

    # Panel a: 概念路线图
    composer.add_subplot(0, 0, plot_func=_demo_schematic_panel)

    # Panel b: 动力学折线图
    composer.add_subplot(0, 1, plot_func=_demo_line_panel)

    # Panel c: 定量统计柱状图 (带散点叠加)
    composer.add_subplot(1, 0, plot_func=_demo_bar_panel)

    # Panel d: 差异火山图
    composer.add_subplot(1, 1, plot_func=_demo_volcano_panel)

    composer.save(output_path, preview_png=preview_png)
    print(f"[OK] Master composite figure successfully built: {output_path}")


def _hero_schematic_panel(ax):
    """绘制高信噪比方法机制/算法数据流"""
    import matplotlib.patches as patches
    ax.axis("off")
    # 输入模块
    p1 = patches.FancyBboxPatch((0.04, 0.45), 0.25, 0.40, boxstyle="round,pad=0.04", facecolor="#F8F9FA", edgecolor="#94A3B8", lw=0.8)
    # 核心创新模块 (强调色 #E15759)
    p2 = patches.FancyBboxPatch((0.37, 0.40), 0.28, 0.50, boxstyle="round,pad=0.04", facecolor="#FEE2E2", edgecolor="#E15759", lw=1.0)
    # 输出表型
    p3 = patches.FancyBboxPatch((0.73, 0.45), 0.23, 0.40, boxstyle="round,pad=0.04", facecolor="#F0FDF4", edgecolor="#16A34A", lw=0.8)

    ax.add_patch(p1)
    ax.add_patch(p2)
    ax.add_patch(p3)

    ax.text(0.165, 0.65, "Input Data /\nRaw Tokens", ha="center", va="center", fontsize=6.0, color="#262626")
    ax.text(0.51, 0.68, "Proposed\nArchitecture", ha="center", va="center", fontsize=6.2, fontweight="bold", color="#B91C1C")
    ax.text(0.51, 0.50, "(Low-rank Latent\nCompression)", ha="center", va="center", fontsize=5.0, color="#7F1D1D")
    ax.text(0.845, 0.65, "High-Fidelity\nPrediction", ha="center", va="center", fontsize=6.0, color="#166534")

    # 连线箭头
    a1 = patches.FancyArrowPatch((0.29, 0.65), (0.37, 0.65), arrowstyle="-|>,head_length=3.5,head_width=2.5", color="#262626", lw=0.8)
    a2 = patches.FancyArrowPatch((0.65, 0.65), (0.73, 0.65), arrowstyle="-|>,head_length=3.5,head_width=2.5", color="#E15759", lw=1.0)
    ax.add_patch(a1)
    ax.add_patch(a2)

    ax.text(0.5, 0.18, "End-to-End Computational Pipeline", ha="center", fontsize=6.0, color="#64748B", style="italic")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)


def _hero_pareto_panel(ax):
    """绘制破局性定量标杆对比 (自动斥力避让标签)"""
    import numpy as np
    models = ["Baseline-Small", "Baseline-Med", "Baseline-Large", "Ours-7B", "Ours-32B", "Competitor-A", "Competitor-B"]
    latencies = [15.0, 32.0, 68.0, 28.0, 52.0, 45.0, 80.0]
    accuracies = [52.0, 64.0, 71.5, 75.8, 83.2, 66.0, 72.8]

    # 语义色彩绑定
    pal_map = get_semantic_palette(models, proposed_names=["Ours-7B", "Ours-32B"], baseline_names=["Baseline-Small", "Baseline-Med", "Baseline-Large"])

    for m, x, y in zip(models, latencies, accuracies):
        c = pal_map[m]
        size = 38 if "Ours" in m else 22
        ax.scatter(x, y, color=c, edgecolors="#262626", s=size, lw=0.8, zorder=3)

    # 帕累托前沿线
    px = [15.0, 28.0, 52.0]
    py = [52.0, 75.8, 83.2]
    ax.step(px, py, where="post", color="#E15759", linestyle="--", lw=1.0, zorder=2)

    # 自动避让标签
    auto_repel_labels(ax, latencies, accuracies, models, fontsize=5.8, color="#262626")

    ax.set_xlabel(r"$\mathrm{Latency}\ /\ (\mathrm{ms}\cdot\mathrm{token}^{-1})$")
    ax.set_ylabel(r"$\mathrm{Accuracy}\ (\%)$")
    ax.set_xlim(10, 95)
    ax.set_ylim(45, 90)


def build_hero_figure(journal: str = "nature-double", output_path: str = "Fig1_hero.pdf", preview_png: bool = False) -> Dict:
    """
    构建顶级学术论文 Figure 1 'Hero/Teaser' 门面复合大图:
    - a (左侧 55% 宽): 核心算法架构或机制流程图 (纯 Python 矢量生成)
    - b (右侧 45% 宽): 核心破局定量基准与帕累托前沿 (带自动避让标签)
    """
    composer = FigureComposer(
        journal=journal,
        nrows=1,
        ncols=2,
        aspect_ratio=0.42,
        wspace=0.32,
        width_ratios=[1.2, 1.0]
    )

    composer.add_subplot(0, 0, plot_func=_hero_schematic_panel)
    composer.add_subplot(0, 1, plot_func=_hero_pareto_panel)
    composer.save(output_path, preview_png=preview_png)

    headline = "Proposed architecture achieves Pareto optimality in latency-accuracy efficiency."
    context = "System pipeline overview (a) and empirical Pareto frontier comparison across 7 model configurations on standardized evaluation benchmark (b)."
    stats_def = "Markers represent point estimates over n=5 evaluation seeds."
    encodings = "Red dashed step line indicates non-dominated Pareto frontier; red markers highlight our proposed architecture."

    caption = composer.generate_caption_draft(headline, context, stats_def, encodings)
    latex_snip = composer.to_latex_snippet(
        output_path,
        headline=headline,
        context=context,
        stats_def=stats_def,
        encodings=encodings,
        label="fig:hero"
    )

    print(f"[OK] Figure 1 Hero composite successfully built: {output_path}")
    return {"output": output_path, "caption": caption, "latex_snippet": latex_snip}


def _resolve_raster_panel(panel_path: str, tmpdir: str, idx: int) -> str:
    """Resolve PNG/TIFF/JPG directly, or rasterize PDF via companion _preview.png / pdftoppm."""
    if not os.path.exists(panel_path):
        raise FileNotFoundError(f"Panel image not found: {panel_path}")
    ext = os.path.splitext(panel_path)[1].lower()
    if ext != ".pdf":
        return panel_path

    stem = os.path.splitext(panel_path)[0]
    for cand in (f"{stem}_preview.png", f"{stem}.png"):
        if os.path.exists(cand):
            return cand

    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm:
        prefix = os.path.join(tmpdir, f"panel_{idx}")
        proc = subprocess.run([pdftoppm, "-png", "-r", "300", "-singlefile", panel_path, prefix], capture_output=True, text=True)
        out_png = prefix + ".png"
        if proc.returncode == 0 and os.path.exists(out_png):
            return out_png

    raise ValueError(
        f"PDF panel '{panel_path}' requires a companion _preview.png (use --preview) or `pdftoppm` for GridSpec composition."
    )


def build_panels_figure(
    panel_paths: List[str],
    journal: str = "nature-double",
    output_path: str = "Fig1_master.pdf",
    layout: Optional[str] = None,
    labels: Optional[List[str]] = None,
    preview_png: bool = False,
) -> Dict:
    """Compose existing sub-figure files (.png/.tif/.pdf with preview) into an aligned multi-panel figure."""
    n = len(panel_paths)
    if n == 0:
        raise ValueError("At least one panel image path is required.")

    if layout:
        parts = layout.lower().split("x")
        if len(parts) != 2:
            raise ValueError(f"Invalid layout '{layout}'. Expected '<rows>x<cols>', e.g. '2x2'.")
        nrows, ncols = int(parts[0]), int(parts[1])
        if nrows * ncols < n:
            raise ValueError(f"Layout {nrows}x{ncols} cannot accommodate {n} panels.")
    else:
        ncols = n if n <= 3 else 2
        nrows = math.ceil(n / ncols)

    aspect_ratio = round(min(1.25, max(0.38, 0.40 * nrows)), 2)
    composer = FigureComposer(
        journal=journal,
        nrows=nrows,
        ncols=ncols,
        aspect_ratio=aspect_ratio,
        wspace=0.14,
        hspace=0.18,
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        for i, p_path in enumerate(panel_paths):
            r, c = divmod(i, ncols)
            resolved = _resolve_raster_panel(p_path, tmpdir, i)
            lbl = labels[i] if (labels and i < len(labels)) else None
            composer.add_image_panel(r, c, resolved, label=lbl, label_offset=(-0.05, 1.04))

        composer.save(output_path, preview_png=preview_png)

    headline = "Multi-panel experimental evaluation and architectural overview."
    context = f"Composite layout ({nrows}x{ncols}) combining {n} standardized subpanels."
    stats_def = "See individual panel protocols for sample sizes and uncertainty definitions."
    encodings = "Panels arranged in reading order."
    caption = composer.generate_caption_draft(headline, context, stats_def, encodings)
    latex_snip = composer.to_latex_snippet(
        output_path, headline=headline, context=context, stats_def=stats_def, encodings=encodings, label="fig:composite"
    )
    print(f"[OK] Composed {n} panels ({nrows}x{ncols}) -> {output_path}")
    return {"output": output_path, "caption": caption, "latex_snippet": latex_snip}


def main():
    parser = argparse.ArgumentParser(description="顶刊多子图拼版编排器 (compose_figure.py)")
    parser.add_argument("--journal", type=str, default="nature-double", help="目标期刊预设 (如 nature-double, science-double, cell-double)")
    parser.add_argument("--output", type=str, default="Fig1_composite.pdf", help="导出文件路径 (支持 .pdf, .svg, .png, .tiff)")
    parser.add_argument("--panels", nargs="+", default=None, help="直接拼版已有子图文件路径列表 (.png/.tif/.pdf)")
    parser.add_argument("--layout", type=str, default=None, help="网格行列 (例如 1x2, 2x2)")
    parser.add_argument("--labels", nargs="+", default=None, help="自定义子图标号列表 (例如 a b c d)")
    parser.add_argument("--hero", action="store_true", help="构建 Figure 1 Hero 门面复合大图 (左机制流 + 右帕累托)")
    parser.add_argument("--preview", action="store_true", help="导出矢量图时同步保存 _preview.png 供视觉质检")
    parser.add_argument("--latex", action="store_true", help="同步输出 Overleaf / LaTeX figure 代码块")
    parser.add_argument("--demo", action="store_true", default=True, help="运行完整四子图拼版演示")
    args = parser.parse_args()

    if args.panels:
        res = build_panels_figure(
            args.panels,
            journal=args.journal,
            output_path=args.output,
            layout=args.layout,
            labels=args.labels,
            preview_png=args.preview,
        )
        if args.latex:
            print("\n" + res["latex_snippet"])
    elif args.hero:
        res = build_hero_figure(journal=args.journal, output_path=args.output, preview_png=args.preview)
        print("\n" + res["latex_snippet"])
    else:
        build_demo_figure(journal=args.journal, output_path=args.output, preview_png=args.preview)


if __name__ == "__main__":
    main()
