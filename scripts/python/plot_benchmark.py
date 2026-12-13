"""
plot_benchmark.py - AI 及交叉科学通用基准与动态评估图生成器

适用于 AI、AI4Science 与工程领域的高频定量展示原语:
1. pareto: 帕累托最优前沿图 (任意权衡指标 + 自动标签避让)
2. scaling: 通用双对数幂律回归与外推图 (AI Compute Scaling / 物理数学收敛阶 O(h^p) + 真实 R^2)
3. training: 多 Seed 训练/优化动态曲线 (均值轨迹 + SD 置信阴影带 + Tufte 末端直标)
4. matrix: 混淆矩阵 / 消融对比 / 跨任务性能热力矩阵
5. radar: 多维能力雷达图
"""

import argparse
import os
import sys
from typing import Optional
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from global_style import (
    apply_journal_style,
    auto_repel_labels,
    compute_error_summary,
    direct_label_lines,
    format_scientific_log_axis,
    generate_latex_snippet,
    get_figsize,
    get_palette,
    get_semantic_palette,
    load_tabular_data,
    save_figure,
)


def generate_benchmark_data(plot_type: str) -> pd.DataFrame:
    """生成 AI 与交叉科学评估演示数据（仅在 --demo 或未指定 --data 时使用）。"""
    rng = np.random.default_rng(42)
    if plot_type == "pareto":
        models = [
            "Model-Small", "Model-Med", "Model-Base", "Model-Large", "Model-XL",
            "Dense-7B", "MoE-8x7B", "MoE-8x22B", "Frontier-70B", "Frontier-405B",
        ]
        latency = [12.0, 25.0, 45.0, 85.0, 140.0, 35.0, 48.0, 92.0, 160.0, 320.0]
        accuracy = [54.2, 62.5, 68.4, 73.1, 75.8, 65.0, 74.2, 79.5, 82.1, 86.4]
        params = [1.5, 3.0, 7.0, 13.0, 30.0, 7.0, 12.0, 39.0, 70.0, 405.0]
        return pd.DataFrame({"Model": models, "Latency_ms": latency, "Score": accuracy, "Params_B": params})

    if plot_type == "scaling":
        compute = np.array([1e19, 3e19, 1e20, 3e20, 1e21, 3e21, 1e22, 3e22, 1e23, 3e23, 1e24])
        loss = 1.6 * (compute / 1e21) ** (-0.075) + rng.normal(0, 0.008, len(compute))
        return pd.DataFrame({"Compute_FLOPs": compute, "Test_Loss": np.round(loss, 4)})

    if plot_type == "training":
        steps = np.arange(0, 101, 10)
        configs = [
            ("Baseline", 2.2, 0.72, 0.025),
            ("Ablation", 2.2, 0.56, 0.032),
            ("Ours", 2.2, 0.34, 0.045),
        ]
        rows = []
        for model_name, start, floor, rate in configs:
            for seed in range(5):
                curve = floor + (start - floor) * np.exp(-rate * steps) + rng.normal(0, 0.035, len(steps))
                for s, val in zip(steps, curve):
                    rows.append({"Step": int(s), "Loss": round(float(max(0.05, val)), 4), "Model": model_name, "Seed": seed})
        return pd.DataFrame(rows)

    if plot_type == "matrix":
        labels = ["Class-A", "Class-B", "Class-C", "Class-D"]
        mat = np.array(
            [
                [0.91, 0.05, 0.03, 0.01],
                [0.04, 0.87, 0.06, 0.03],
                [0.02, 0.07, 0.85, 0.06],
                [0.01, 0.02, 0.05, 0.92],
            ]
        )
        df = pd.DataFrame(mat, columns=labels)
        df.insert(0, "True_Label", labels)
        return df

    if plot_type == "radar":
        benchmarks = ["Reasoning", "Mathematics", "Coding", "Multilingual", "Safety", "Tool Use"]
        return pd.DataFrame(
            {
                "Capability": benchmarks,
                "Base_Model": [65.0, 52.0, 58.0, 70.0, 62.0, 50.0],
                "Instruction_Tuned": [74.0, 68.0, 71.0, 76.0, 80.0, 66.0],
                "Frontier_RLHF": [86.0, 82.0, 85.0, 84.0, 93.0, 81.0],
            }
        )

    return pd.DataFrame()


def plot_pareto(
    df: pd.DataFrame,
    colors: list,
    ax,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    y_goal: str = "max",
    name_col: Optional[str] = None,
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
    log_x: bool = False,
    log_y: bool = False,
):
    """绘制帕累托最优前沿图: 支持 y_goal='max' (Accuracy) 或 'min' (Loss/FID) + 自动标签避让。"""
    cols = list(df.columns)
    name_col = name_col or ("Model" if "Model" in df.columns else cols[0])
    x_col = x_col or ("Latency_ms" if "Latency_ms" in df.columns else cols[1])
    y_col = y_col or ("Score" if "Score" in df.columns else cols[2])
    size_col = "Params_B" if "Params_B" in df.columns else (cols[3] if len(cols) >= 4 else None)

    x = df[x_col].values.astype(float)
    y = df[y_col].values.astype(float)
    models = df[name_col].astype(str).values
    sizes = (df[size_col].values.astype(float) * 0.8 + 25.0) if size_col else np.full(len(x), 30.0)

    sorted_indices = np.argsort(x)
    pareto_indices = []
    if y_goal == "min":
        best_y = float("inf")
        for idx in sorted_indices:
            if y[idx] < best_y:
                pareto_indices.append(idx)
                best_y = y[idx]
    else:
        best_y = -float("inf")
        for idx in sorted_indices:
            if y[idx] > best_y:
                pareto_indices.append(idx)
                best_y = y[idx]

    non_pareto = [i for i in range(len(x)) if i not in pareto_indices]

    if non_pareto:
        ax.scatter(
            x[non_pareto],
            y[non_pareto],
            s=sizes[non_pareto],
            color="#CED4DA",
            edgecolors="#6C757D",
            lw=0.6,
            alpha=0.75,
            zorder=2,
            label="Sub-optimal",
        )

    pal_map = get_semantic_palette(models.tolist())
    frontier_colors = [
        "#E15759" if ("ours" in str(m).lower() or "proposed" in str(m).lower()) else colors[0]
        for m in models[pareto_indices]
    ]
    ax.scatter(
        x[pareto_indices],
        y[pareto_indices],
        s=sizes[pareto_indices] + 8.0,
        c=frontier_colors,
        edgecolors="#262626",
        lw=0.8,
        alpha=0.92,
        zorder=4,
        label="Pareto Frontier",
    )

    px = x[pareto_indices]
    py = y[pareto_indices]
    ax.step(px, py, where="post", color=colors[0], linestyle="--", lw=1.0, zorder=3)

    if log_x:
        ax.set_xscale("log")
        format_scientific_log_axis(ax, "x")
    if log_y:
        ax.set_yscale("log")
        format_scientific_log_axis(ax, "y")

    auto_repel_labels(ax, px.tolist(), py.tolist(), models[pareto_indices].tolist(), fontsize=5.6, color="#262626")

    ax.set_xlabel(xlabel or x_col.replace("_", " "))
    ax.set_ylabel(ylabel or y_col.replace("_", " "))
    ax.legend(frameon=False, loc="lower right" if y_goal == "max" else "upper right", fontsize=6.0)


def plot_scaling_laws(
    df: pd.DataFrame,
    colors: list,
    ax,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    slope_triangle: bool = False,
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
):
    """绘制通用双对数幂律回归图（支持 AI 标度律与物理/数学收敛阶，真实计算 R^2 与次级刻度）。"""
    cols = list(df.columns)
    x_col = x_col or ("Compute_FLOPs" if "Compute_FLOPs" in df.columns else cols[0])
    y_col = y_col or ("Test_Loss" if "Test_Loss" in df.columns else cols[1])

    x_vals = df[x_col].values.astype(float)
    y_vals = df[y_col].values.astype(float)
    mask = (x_vals > 0) & (y_vals > 0)
    x_vals, y_vals = x_vals[mask], y_vals[mask]

    log_x = np.log10(x_vals)
    log_y = np.log10(y_vals)
    slope, intercept = np.polyfit(log_x, log_y, 1)
    r_val = float(np.corrcoef(log_x, log_y)[0, 1]) if len(log_x) >= 2 and np.std(log_x) > 0 and np.std(log_y) > 0 else 1.0
    r2 = r_val ** 2

    log_x_ext = np.linspace(log_x.min(), log_x.max() + 0.8, 100)
    log_y_ext = slope * log_x_ext + intercept
    x_ext = 10.0 ** log_x_ext
    y_ext = 10.0 ** log_y_ext

    split_idx = int(np.searchsorted(log_x_ext, log_x.max(), side="right"))
    ax.scatter(x_vals, y_vals, color=colors[0], edgecolors="#262626", s=28, lw=0.8, zorder=3, label="Empirical")
    ax.plot(x_ext[:split_idx], y_ext[:split_idx], color="#E15759", lw=1.2, zorder=2, label="Power-Law Fit")
    if split_idx < len(x_ext):
        ax.plot(
            x_ext[max(0, split_idx - 1) :],
            y_ext[max(0, split_idx - 1) :],
            color="#E15759",
            linestyle="--",
            lw=1.0,
            alpha=0.75,
            zorder=2,
            label="Extrapolation",
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    format_scientific_log_axis(ax, "x")
    format_scientific_log_axis(ax, "y")

    if slope_triangle and len(log_x) >= 2:
        lx0 = float(np.percentile(log_x, 30))
        lx1 = lx0 + 0.45 * (log_x.max() - log_x.min())
        ly0 = slope * lx0 + intercept
        ly1 = slope * lx1 + intercept
        px0, px1 = 10.0 ** lx0, 10.0 ** lx1
        py0, py1 = 10.0 ** ly0, 10.0 ** ly1
        ax.plot([px0, px1, px1, px0], [py0, py0, py1, py0], color="#4B5563", lw=0.75, zorder=3)
        ax.text(
            10.0 ** ((lx0 + lx1) / 2.0),
            py0 * (1.08 if slope < 0 else 0.90),
            f"slope = {slope:.2f}",
            ha="center",
            va="bottom" if slope < 0 else "top",
            fontsize=5.5,
            color="#374151",
        )

    ax.text(
        0.06,
        0.18,
        f"$y \\propto x^{{{slope:.3f}}}$\n$R^2 = {r2:.3f}$",
        transform=ax.transAxes,
        fontsize=6.5,
        va="bottom",
        color="#262626",
    )

    ax.set_xlabel(xlabel or x_col.replace("_", " "))
    ax.set_ylabel(ylabel or y_col.replace("_", " "))
    ax.legend(frameon=False, loc="upper right", fontsize=6.0)


def _ema_smooth(values: np.ndarray, alpha: float) -> np.ndarray:
    """Single-pass exponential moving average for noisy training curves."""
    if alpha <= 0.0 or len(values) == 0:
        return values
    alpha = min(0.99, float(alpha))
    out = np.empty_like(values, dtype=float)
    out[0] = float(values[0])
    for i in range(1, len(values)):
        out[i] = alpha * out[i - 1] + (1.0 - alpha) * float(values[i])
    return out


def plot_training_curves(
    df: pd.DataFrame,
    colors: list,
    ax,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    direct_label: bool = True,
    smooth: float = 0.0,
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
    group_col: Optional[str] = None,
    err_type: str = "sd",
):
    """绘制多 Seed 训练/优化轨迹: 支持 EMA 平滑 + 均值实线 + SD/SEM/Bootstrap CI 带 + Tufte 末端直标。"""
    cols = list(df.columns)
    x_col = x_col or ("Step" if "Step" in df.columns else cols[0])
    y_col = y_col or ("Loss" if "Loss" in df.columns else cols[1])
    grp_col = group_col or ("Model" if "Model" in df.columns else (cols[2] if len(cols) >= 3 else None))

    groups = list(df[grp_col].unique()) if grp_col else ["Run"]
    line_objs = []

    for i, g in enumerate(groups):
        sub = df[df[grp_col] == g] if grp_col else df
        grouped = sub.groupby(x_col)[y_col]
        xs = np.array(sorted(grouped.groups.keys()))
        raw_vals = np.empty(len(xs), dtype=float)
        lo_vals = np.empty(len(xs), dtype=float)
        hi_vals = np.empty(len(xs), dtype=float)
        for xi, x_val in enumerate(xs):
            center, err_lo, err_hi = compute_error_summary(grouped.get_group(x_val).values, err_type=err_type)
            raw_vals[xi] = center
            lo_vals[xi] = center - err_lo
            hi_vals[xi] = center + err_hi

        c = colors[i % len(colors)]

        if smooth > 0.0:
            ax.plot(xs, raw_vals, color=c, lw=0.7, alpha=0.25, zorder=2)
            main_vals = _ema_smooth(raw_vals, smooth)
            band_lo = _ema_smooth(lo_vals, smooth)
            band_hi = _ema_smooth(hi_vals, smooth)
        else:
            main_vals = raw_vals
            band_lo = lo_vals
            band_hi = hi_vals

        (line,) = ax.plot(xs, main_vals, color=c, lw=1.35, label=str(g), zorder=3)
        line_objs.append(line)
        if np.any(band_hi > band_lo):
            ax.fill_between(
                xs,
                band_lo,
                band_hi,
                color=c,
                alpha=0.14,
                edgecolor="none",
                zorder=1,
            )

    ax.set_xlabel(xlabel or x_col.replace("_", " "))
    ax.set_ylabel(ylabel or y_col.replace("_", " "))

    if direct_label and line_objs:
        x_lo, x_hi = ax.get_xlim()
        ax.set_xlim(x_lo, x_hi + (x_hi - x_lo) * 0.16)
        direct_label_lines(ax, line_objs, [str(g) for g in groups])
    else:
        ax.legend(frameon=False, loc="best", fontsize=6.0)


def plot_matrix(
    df: pd.DataFrame,
    ax,
    fig,
    cmap_name: str = "viridis",
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
):
    """绘制标准化混淆/消融/性能热力矩阵，按亮度自适应反转单元格数值文字颜色。"""
    if not pd.api.types.is_numeric_dtype(df.iloc[:, 0]):
        row_labels = df.iloc[:, 0].astype(str).tolist()
        numeric_df = df.iloc[:, 1:].astype(float)
        y_default = df.columns[0].replace("_", " ")
    else:
        row_labels = [str(i) for i in df.index]
        numeric_df = df.astype(float)
        y_default = "Row"

    col_labels = [str(c) for c in numeric_df.columns]
    mat = numeric_df.values
    vmin, vmax = float(np.min(mat)), float(np.max(mat))
    span = max(1e-12, vmax - vmin)

    im = ax.imshow(mat, cmap=cmap_name, aspect="auto", vmin=vmin, vmax=vmax)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.6)

    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_xticklabels(col_labels, rotation=20, ha="right")
    ax.set_yticks(np.arange(len(row_labels)))
    ax.set_yticklabels(row_labels)

    for r in range(mat.shape[0]):
        for c in range(mat.shape[1]):
            val = mat[r, c]
            norm_v = (val - vmin) / span
            txt_color = "#111827" if norm_v > 0.55 else "#FFFFFF"
            txt = f"{val:.2f}" if not float(val).is_integer() else f"{int(val)}"
            ax.text(c, r, txt, ha="center", va="center", color=txt_color, fontsize=5.8, fontweight="bold")

    ax.set_xlabel(xlabel or "Predicted / Column")
    ax.set_ylabel(ylabel or y_default)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(labelsize=5.5)


def plot_radar(df: pd.DataFrame, colors: list, fig, figsize):
    """绘制多维度模型能力评估雷达图 (Polar Chart)。"""
    cat_col = df.columns[0]
    categories = list(df[cat_col])
    n_cat = len(categories)

    angles = np.linspace(0, 2 * np.pi, n_cat, endpoint=False).tolist()
    angles += angles[:1]

    ax = fig.add_subplot(111, polar=True)
    models_cols = [c for c in df.columns if c != cat_col]
    for i, m_col in enumerate(models_cols):
        values = df[m_col].values.tolist()
        values += values[:1]
        c = colors[i % len(colors)]
        ax.plot(angles, values, color=c, linewidth=1.2, label=m_col.replace("_", " "))
        ax.fill(angles, values, color=c, alpha=0.15)

    max_val = max((float(df[c].max()) for c in models_cols), default=100.0)
    if max_val <= 1.0:
        r_max = 1.0
        ticks = [0.25, 0.50, 0.75, 1.00]
        tick_labels = ["0.25", "0.50", "0.75", "1.00"]
    elif max_val <= 100.0:
        r_max = 100.0
        ticks = [25, 50, 75, 100]
        tick_labels = ["25", "50", "75", "100"]
    else:
        import math
        mag = 10.0 ** math.floor(math.log10(max_val))
        r_max = math.ceil((max_val * 1.1) / (mag * 0.5)) * (mag * 0.5)
        ticks = [round(r_max * k / 4.0, 2) for k in range(1, 5)]
        tick_labels = [f"{int(t)}" if float(t).is_integer() else f"{t:g}" for t in ticks]

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=6.0, color="#262626")
    ax.set_ylim(0, r_max)
    ax.set_yticks(ticks)
    ax.set_yticklabels(tick_labels, fontsize=5.0, color="#8C8C8C")
    ax.grid(color="#E2E8F0", linestyle="--", linewidth=0.6)
    ax.spines["polar"].set_color("#CBD5E1")
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.15), frameon=False, fontsize=5.8)


def main():
    parser = argparse.ArgumentParser(description="AI 及交叉科学通用标杆图生成器 (plot_benchmark.py)")
    parser.add_argument(
        "--type",
        choices=["pareto", "scaling", "training", "matrix", "radar"],
        default="pareto",
        help="图类型: pareto, scaling, training, matrix, radar",
    )
    parser.add_argument("--data", type=str, default=None, help="输入数据路径 (.csv/.tsv/.json/.jsonl)")
    parser.add_argument("--x-col", type=str, default=None, help="指定 X 轴列名")
    parser.add_argument("--y-col", type=str, default=None, help="指定 Y 轴列名")
    parser.add_argument("--group-col", type=str, default=None, help="指定分组/Run 列名 (training)")
    parser.add_argument("--name-col", type=str, default=None, help="指定模型名称列名 (pareto)")
    parser.add_argument("--smooth", type=float, default=0.0, help="training 模式 EMA 平滑系数 [0, 0.99)")
    parser.add_argument("--err", choices=["sd", "sem", "ci95", "bootstrap"], default="sd", help="training 模式误差带度量 (默认 sd)")
    parser.add_argument("--y-goal", choices=["max", "min"], default="max", help="pareto 模式 Y 轴优化方向 (max=越大越好, min=越小越好)")
    parser.add_argument("--log-x", action="store_true", help="pareto 模式下 X 轴使用对数坐标")
    parser.add_argument("--log-y", action="store_true", help="pareto 模式下 Y 轴使用对数坐标")
    parser.add_argument("--journal", type=str, default="neurips-single", help="目标顶会/期刊预设")
    parser.add_argument("--palette", type=str, default="nature_main_5", help="色板名称")
    parser.add_argument("--output", type=str, default="Fig_benchmark.pdf", help="导出文件路径")
    parser.add_argument("--xlabel", type=str, default=None, help="自定义 X 轴标签")
    parser.add_argument("--ylabel", type=str, default=None, help="自定义 Y 轴标签")
    parser.add_argument("--title", type=str, default=None, help="可选图标题")
    parser.add_argument("--slope-triangle", action="store_true", help="scaling 模式下绘制幂律/收敛阶斜率三角形")
    parser.add_argument("--no-direct-label", action="store_true", help="training 模式下改用图例")
    parser.add_argument("--preview", action="store_true", help="导出矢量图时同步保存 _preview.png 供视觉质检")
    parser.add_argument("--latex", action="store_true", help="同步输出 Overleaf / LaTeX figure 代码块")
    parser.add_argument("--demo", action="store_true", help="强制运行演示数据")
    args = parser.parse_args()

    apply_journal_style(journal=args.journal)
    colors = get_palette(args.palette)
    aspect = 1.0 if args.type == "radar" else (0.9 if args.type == "matrix" else 0.85)
    figsize = get_figsize(args.journal, aspect_ratio=aspect)

    df = load_tabular_data(args.data, lambda: generate_benchmark_data(args.type), demo=args.demo)

    if args.type == "radar":
        fig = plt.figure(figsize=figsize)
        plot_radar(df, colors, fig, figsize)
        if args.title:
            fig.suptitle(args.title, fontsize=8.0)
    else:
        fig, ax = plt.subplots(figsize=figsize)
        if args.type == "pareto":
            plot_pareto(df, colors, ax, xlabel=args.xlabel, ylabel=args.ylabel, y_goal=args.y_goal, name_col=args.name_col, x_col=args.x_col, y_col=args.y_col, log_x=args.log_x, log_y=args.log_y)
        elif args.type == "scaling":
            plot_scaling_laws(df, colors, ax, xlabel=args.xlabel, ylabel=args.ylabel, slope_triangle=args.slope_triangle, x_col=args.x_col, y_col=args.y_col)
        elif args.type == "training":
            plot_training_curves(df, colors, ax, xlabel=args.xlabel, ylabel=args.ylabel, direct_label=not args.no_direct_label, smooth=args.smooth, x_col=args.x_col, y_col=args.y_col, group_col=args.group_col, err_type=args.err)
        elif args.type == "matrix":
            cmap_name = args.palette if args.palette in {"viridis", "plasma", "cividis", "inferno", "magma", "RdBu", "PRGn"} else "viridis"
            plot_matrix(df, ax, fig, cmap_name=cmap_name, xlabel=args.xlabel, ylabel=args.ylabel)
        if args.title:
            ax.set_title(args.title)

    save_figure(fig, args.output, preview_png=args.preview)
    plt.close(fig)

    if args.latex:
        is_double = "double" in args.journal.lower() or "1.5" in args.journal.lower()
        caption = f"**{args.title or f'Benchmark evaluation ({args.type})'}.** Empirical results across {len(df)} records."
        print("\n" + generate_latex_snippet(args.output, caption, label=f"fig:{args.type}", is_double_column=is_double))


if __name__ == "__main__":
    main()
