"""
plot_stats.py - 通用定量统计与评估对比图生成器 (Universal Quantitative & Statistical Plotter)

领域无关的通用统计原语，适用于任意 AI 与交叉研究场景:
- bar / box / violin (含 n < 5 小样本自动退化守卫 + 可选真实统计检验 --stats)
- paired (配对前后斜率连线图)
- line (分组趋势折线 + 误差带 + Tufte 末端直接标注)
- scatter (散点回归 + 95% 置信带 + 真实 Pearson R^2 与 P 值)
- roc (多模型通用判别 ROC/AUC 曲线)
"""

import argparse
import os
import sys
from typing import List, Optional, Tuple
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats as scipy_stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from global_style import (
    apply_journal_style,
    compute_error_summary,
    get_figsize,
    get_palette,
    add_significance_bracket,
    direct_label_lines,
    generate_latex_snippet,
    load_tabular_data,
    plot_paired_comparison,
    save_figure,
)


def generate_synthetic_data(plot_type: str) -> pd.DataFrame:
    """生成演示用通用定量数据集（仅在 --demo 或未指定 --data 时使用）。"""
    rng = np.random.default_rng(42)
    if plot_type in ["bar", "box", "violin"]:
        groups = ["Baseline", "Variant-A", "Variant-B", "Ours"]
        means = [24.5, 38.2, 33.1, 56.4]
        sds = [3.2, 4.1, 3.8, 5.0]
        n_replicates = 8
        rows = []
        for g, m, s in zip(groups, means, sds):
            for v in rng.normal(m, s, n_replicates):
                rows.append({"Group": g, "Value": round(float(v), 2)})
        return pd.DataFrame(rows)

    if plot_type == "line":
        steps = [0, 2, 4, 8, 12, 24]
        groups = ["Baseline", "Ours"]
        rows = []
        for g in groups:
            decay = 0.05 if g == "Baseline" else 0.45
            for t in steps:
                for _ in range(5):
                    mean_val = 100.0 * np.exp(-decay * t) if g == "Ours" else 100.0 - 0.5 * t
                    val = max(5.0, float(rng.normal(mean_val, 4.0)))
                    rows.append({"Step": t, "Metric": round(val, 2), "Method": g})
        return pd.DataFrame(rows)

    if plot_type == "scatter":
        n = 45
        x = rng.uniform(1.0, 10.0, n)
        y = 2.4 * x + 5.5 + rng.normal(0, 1.2, n)
        return pd.DataFrame({"Feature_X": np.round(x, 2), "Target_Y": np.round(y, 2)})

    if plot_type == "paired":
        n_subjects = 12
        before = rng.normal(50.0, 8.0, n_subjects)
        after = before + rng.normal(18.0, 5.0, n_subjects)
        return pd.DataFrame(
            {
                "Subject": [f"Item_{i + 1:02d}" for i in range(n_subjects)],
                "Before": np.round(before, 2),
                "After": np.round(after, 2),
            }
        )

    if plot_type == "roc":
        n = 200
        y_true = np.concatenate([np.zeros(n // 2, dtype=int), np.ones(n // 2, dtype=int)])
        score_base = np.clip(y_true * 0.35 + rng.normal(0.32, 0.22, n), 0.0, 1.0)
        score_comp = np.clip(y_true * 0.52 + rng.normal(0.24, 0.18, n), 0.0, 1.0)
        score_ours = np.clip(y_true * 0.68 + rng.normal(0.16, 0.14, n), 0.0, 1.0)
        return pd.DataFrame(
            {
                "Label": y_true,
                "Baseline": np.round(score_base, 4),
                "Competitor": np.round(score_comp, 4),
                "Ours": np.round(score_ours, 4),
            }
        )

    return pd.DataFrame()


def _format_p_stars(p_val: float) -> str:
    if np.isnan(p_val):
        return "ns"
    if p_val < 0.001:
        return "***"
    if p_val < 0.01:
        return "**"
    if p_val < 0.05:
        return "*"
    return "ns"


def _add_real_stats_brackets(ax, data_list: List[np.ndarray], test_type: str = "ttest") -> None:
    """Compute real pairwise tests against group 0 and draw non-overlapping brackets."""
    if len(data_list) < 2:
        return
    base = data_list[0]
    global_max = max(float(np.max(arr)) for arr in data_list if len(arr) > 0)
    global_min = min(float(np.min(arr)) for arr in data_list if len(arr) > 0)
    span = max(1e-6, global_max - global_min)
    step = span * 0.11
    hook = span * 0.03

    drawn = 0
    for idx in range(1, len(data_list)):
        other = data_list[idx]
        if len(base) < 2 or len(other) < 2:
            continue
        if test_type == "mannwhitney":
            _, p_val = scipy_stats.mannwhitneyu(base, other, alternative="two-sided")
        else:
            _, p_val = scipy_stats.ttest_ind(base, other, equal_var=False)
        stars = _format_p_stars(float(p_val))
        y_pos = global_max + span * 0.07 + drawn * step
        add_significance_bracket(ax, 0, idx, y_pos, hook, text=stars, text_offset=hook * 0.35)
        drawn += 1

    if drawn > 0:
        cur_lo, cur_hi = ax.get_ylim()
        ax.set_ylim(cur_lo, max(cur_hi, global_max + span * 0.12 + drawn * step))


def _plot_small_n_dots(ax, groups, data_list: List[np.ndarray], colors: list, xlabel: str, ylabel: str) -> None:
    """Small-sample (n < 5) compliant dot plot with horizontal mean bars."""
    rng = np.random.default_rng(42)
    x_pos = np.arange(len(groups))
    for i, vals in enumerate(data_list):
        c = colors[i % len(colors)]
        jitter = rng.normal(0, 0.04, size=len(vals))
        ax.scatter(
            x_pos[i] + jitter,
            vals,
            color=c,
            edgecolors="#262626",
            linewidths=0.6,
            s=26,
            alpha=0.9,
            zorder=3,
        )
        if len(vals) > 0:
            mean_val = float(np.mean(vals))
            ax.hlines(mean_val, x_pos[i] - 0.18, x_pos[i] + 0.18, colors="#262626", linewidths=1.5, zorder=4)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(groups)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)


def plot_bar(
    df: pd.DataFrame,
    colors: list,
    ax,
    value_col: str,
    group_col: str,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    run_stats: bool = False,
    test_type: str = "ttest",
    err_type: str = "sd",
    hue_col: Optional[str] = None,
):
    """绘制顶刊规范柱状图: 支持单列对比或分组柱状图 (--hue-col) + SD/SEM/CI95/Bootstrap 误差棒 + 散点叠加。"""
    rng = np.random.default_rng(42)
    groups = list(df[group_col].unique())
    x_pos = np.arange(len(groups))

    if hue_col and hue_col in df.columns:
        hues = list(df[hue_col].unique())
        total_w = 0.78
        bar_w = total_w / max(1, len(hues))
        for hi, h_val in enumerate(hues):
            c = colors[hi % len(colors)]
            for xi, g_val in enumerate(groups):
                sub = df[(df[group_col] == g_val) & (df[hue_col] == h_val)][value_col].values
                if len(sub) == 0:
                    continue
                mean, err_lo, err_hi = compute_error_summary(sub, err_type=err_type)
                cx = x_pos[xi] - total_w / 2.0 + (hi + 0.5) * bar_w
                ax.bar(
                    cx,
                    mean,
                    width=bar_w * 0.9,
                    color=c,
                    alpha=0.78,
                    edgecolor="#262626",
                    linewidth=0.7,
                    yerr=[[err_lo], [err_hi]],
                    capsize=2.0,
                    error_kw={"elinewidth": 0.7, "ecolor": "#262626", "capthick": 0.7},
                    label=str(h_val) if xi == 0 else None,
                    zorder=2,
                )
                if len(sub) <= 20:
                    jitter = rng.normal(0, bar_w * 0.12, size=len(sub))
                    ax.scatter(
                        cx + jitter,
                        sub,
                        color=c,
                        edgecolors="#262626",
                        linewidths=0.5,
                        s=16,
                        alpha=0.9,
                        zorder=3,
                    )
        ax.set_xticks(x_pos)
        ax.set_xticklabels(groups)
        ax.set_xlabel(xlabel or group_col)
        ax.set_ylabel(ylabel or value_col)
        ax.legend(frameon=False, loc="best", fontsize=5.8)
        return

    width = 0.55
    data_list = [df[df[group_col] == g][value_col].values for g in groups]

    for i, sub in enumerate(data_list):
        mean, err_lo, err_hi = compute_error_summary(sub, err_type=err_type)
        c = colors[i % len(colors)]

        ax.bar(
            x_pos[i],
            mean,
            width=width,
            color=c,
            alpha=0.75,
            edgecolor="#262626",
            linewidth=0.8,
            yerr=[[err_lo], [err_hi]],
            capsize=2.5,
            error_kw={"elinewidth": 0.8, "ecolor": "#262626", "capthick": 0.8},
            zorder=2,
        )
        if len(sub) <= 20:
            jitter = rng.normal(0, 0.04, size=len(sub))
            ax.scatter(
                x_pos[i] + jitter,
                sub,
                color=c,
                edgecolors="#262626",
                linewidths=0.6,
                s=22,
                alpha=0.9,
                zorder=3,
            )

    ax.set_xticks(x_pos)
    ax.set_xticklabels(groups)
    ax.set_xlabel(xlabel or group_col)
    ax.set_ylabel(ylabel or value_col)

    if run_stats:
        _add_real_stats_brackets(ax, data_list, test_type=test_type)


def plot_box(
    df: pd.DataFrame,
    colors: list,
    ax,
    value_col: str,
    group_col: str,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    run_stats: bool = False,
    test_type: str = "ttest",
):
    """绘制顶刊规范箱线图: n < 5 自动退化为散点均值图以遵守统计真实性红线。"""
    rng = np.random.default_rng(42)
    groups = df[group_col].unique()
    data_list = [df[df[group_col] == g][value_col].values for g in groups]
    min_n = min((len(v) for v in data_list), default=0)

    if min_n < 5:
        print(f"[GUARD] Minimum group size n={min_n} < 5; switching box plot to dot plot with mean bars.")
        _plot_small_n_dots(ax, groups, data_list, colors, xlabel or group_col, ylabel or value_col)
    else:
        x_pos = np.arange(len(groups))
        bp = ax.boxplot(
            data_list,
            positions=x_pos,
            widths=0.45,
            patch_artist=True,
            showmeans=False,
            showfliers=False,
            medianprops={"color": "#262626", "linewidth": 1.2},
            whiskerprops={"color": "#262626", "linewidth": 0.8},
            capprops={"color": "#262626", "linewidth": 0.8},
            boxprops={"linewidth": 0.8},
            zorder=2,
        )

        for i, patch in enumerate(bp["boxes"]):
            c = colors[i % len(colors)]
            patch.set_facecolor(c)
            patch.set_alpha(0.65)
            patch.set_edgecolor("#262626")

            vals = data_list[i]
            if len(vals) <= 30:
                jitter = rng.normal(0, 0.05, size=len(vals))
                ax.scatter(
                    x_pos[i] + jitter,
                    vals,
                    color=c,
                    edgecolors="#262626",
                    linewidths=0.6,
                    s=20,
                    alpha=0.85,
                    zorder=3,
                )

        ax.set_xticks(x_pos)
        ax.set_xticklabels(groups)
        ax.set_xlabel(xlabel or group_col)
        ax.set_ylabel(ylabel or value_col)

    if run_stats:
        _add_real_stats_brackets(ax, data_list, test_type=test_type)


def plot_violin(
    df: pd.DataFrame,
    colors: list,
    ax,
    value_col: str,
    group_col: str,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    run_stats: bool = False,
    test_type: str = "ttest",
):
    """绘制小提琴图: n < 5 自动退化为散点均值图以遵守统计真实性红线。"""
    groups = df[group_col].unique()
    data_list = [df[df[group_col] == g][value_col].values for g in groups]
    min_n = min((len(v) for v in data_list), default=0)

    if min_n < 5:
        print(f"[GUARD] Minimum group size n={min_n} < 5; switching violin plot to dot plot with mean bars.")
        _plot_small_n_dots(ax, groups, data_list, colors, xlabel or group_col, ylabel or value_col)
    else:
        x_pos = np.arange(len(groups))
        parts = ax.violinplot(
            data_list,
            positions=x_pos,
            widths=0.6,
            showmeans=True,
            showextrema=True,
            showmedians=False,
        )

        for i, pc in enumerate(parts["bodies"]):
            c = colors[i % len(colors)]
            pc.set_facecolor(c)
            pc.set_edgecolor("#262626")
            pc.set_linewidth(0.8)
            pc.set_alpha(0.7)

        for k in ["cbars", "cmins", "cmaxes", "cmeans"]:
            if k in parts:
                parts[k].set_edgecolor("#262626")
                parts[k].set_linewidth(0.8)

        ax.set_xticks(x_pos)
        ax.set_xticklabels(groups)
        ax.set_xlabel(xlabel or group_col)
        ax.set_ylabel(ylabel or value_col)

    if run_stats:
        _add_real_stats_brackets(ax, data_list, test_type=test_type)


def plot_line(
    df: pd.DataFrame,
    colors: list,
    ax,
    x_col: str,
    y_col: str,
    group_col: str,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    direct_label: bool = True,
):
    """绘制分组趋势线: 均值轨迹 + SEM 误差阴影带 + 默认 Tufte 末端直接标注。"""
    groups = list(df[group_col].unique())
    line_objs = []
    for i, g in enumerate(groups):
        sub = df[df[group_col] == g]
        grouped = sub.groupby(x_col)[y_col]
        means = grouped.mean().sort_index()
        counts = grouped.count().reindex(means.index)
        stds = grouped.std().reindex(means.index).fillna(0.0)
        sems = stds / np.sqrt(np.maximum(1, counts.values))
        xs = means.index.values
        c = colors[i % len(colors)]

        (line,) = ax.plot(xs, means.values, marker="o", markersize=3.5, color=c, lw=1.2, label=str(g))
        line_objs.append(line)
        ax.fill_between(
            xs,
            means.values - sems.values,
            means.values + sems.values,
            color=c,
            alpha=0.18,
            edgecolor="none",
        )

    ax.set_xlabel(xlabel or x_col)
    ax.set_ylabel(ylabel or y_col)

    if direct_label and line_objs:
        x_lo, x_hi = ax.get_xlim()
        ax.set_xlim(x_lo, x_hi + (x_hi - x_lo) * 0.16)
        direct_label_lines(ax, line_objs, [str(g) for g in groups])
    else:
        ax.legend(frameon=False, loc="best")


def plot_scatter(
    df: pd.DataFrame,
    colors: list,
    ax,
    x_col: str,
    y_col: str,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
):
    """绘制散点图 + 线性回归趋势线 + 95% 置信带 + 真实计算 R^2 与 Pearson P 值。"""
    x = df[x_col].values.astype(float)
    y = df[y_col].values.astype(float)
    c = colors[0]

    ax.scatter(x, y, color=c, alpha=0.8, edgecolors="#262626", s=24, linewidth=0.6, zorder=3)

    n = len(x)
    if n >= 3 and np.std(x) > 0 and np.std(y) > 0:
        slope, intercept = np.polyfit(x, y, 1)
        x_line = np.linspace(x.min(), x.max(), 100)
        y_line = slope * x_line + intercept
        ax.plot(x_line, y_line, color="#E15759", lw=1.2, zorder=2)

        r_val, p_val = scipy_stats.pearsonr(x, y)
        r2 = float(r_val ** 2)

        y_pred = slope * x + intercept
        residuals = y - y_pred
        s_err = np.sqrt(np.sum(residuals ** 2) / max(1, n - 2))
        denom = max(1e-12, np.sum((x - np.mean(x)) ** 2))
        ci = 1.96 * s_err * np.sqrt(1.0 / n + (x_line - np.mean(x)) ** 2 / denom)
        ax.fill_between(x_line, y_line - ci, y_line + ci, color="#E15759", alpha=0.15, edgecolor="none")

        p_str = "$P < 0.001$" if p_val < 0.001 else f"$P = {p_val:.3f}$"
        ax.text(
            0.05,
            0.92,
            f"$R^2 = {r2:.3f}$\n{p_str}",
            transform=ax.transAxes,
            fontsize=ax.yaxis.label.get_fontsize(),
            va="top",
        )

    ax.set_xlabel(xlabel or x_col)
    ax.set_ylabel(ylabel or y_col)


def _compute_roc_auc(y_true: np.ndarray, y_score: np.ndarray) -> Tuple[np.ndarray, np.ndarray, float]:
    """Pure-NumPy ROC curve and trapezoidal AUC calculation."""
    order = np.argsort(-y_score, kind="mergesort")
    y_sorted = y_true[order]
    pos = max(1.0, float(np.sum(y_sorted == 1)))
    neg = max(1.0, float(np.sum(y_sorted == 0)))
    tps = np.cumsum(y_sorted == 1)
    fps = np.cumsum(y_sorted == 0)
    fpr = np.concatenate([[0.0], fps / neg, [1.0]])
    tpr = np.concatenate([[0.0], tps / pos, [1.0]])
    auc = float(np.trapezoid(tpr, fpr) if hasattr(np, "trapezoid") else np.trapz(tpr, fpr))
    return fpr, tpr, auc


def plot_roc(
    df: pd.DataFrame,
    colors: list,
    ax,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
):
    """通用多模型 ROC/AUC 判别曲线（支持预计算 FPR/TPR/Model 或 Label + 多模型得分列）。"""
    cols_lower = {c.lower(): c for c in df.columns}
    if "fpr" in cols_lower and "tpr" in cols_lower:
        fpr_col = cols_lower["fpr"]
        tpr_col = cols_lower["tpr"]
        grp_col = cols_lower.get("model") or cols_lower.get("group")
        groups = df[grp_col].unique() if grp_col else ["Model"]
        for i, g in enumerate(groups):
            sub = df[df[grp_col] == g] if grp_col else df
            fpr = sub[fpr_col].values.astype(float)
            tpr = sub[tpr_col].values.astype(float)
            order = np.argsort(fpr)
            auc = float(np.trapezoid(tpr[order], fpr[order]) if hasattr(np, "trapezoid") else np.trapz(tpr[order], fpr[order]))
            c = colors[i % len(colors)]
            ax.plot(fpr[order], tpr[order], color=c, lw=1.3, label=f"{g} (AUC = {auc:.3f})")
    else:
        label_col = df.columns[0]
        y_true = df[label_col].values.astype(int)
        model_cols = list(df.columns[1:])
        for i, m_col in enumerate(model_cols):
            fpr, tpr, auc = _compute_roc_auc(y_true, df[m_col].values.astype(float))
            c = colors[i % len(colors)]
            ax.plot(fpr, tpr, color=c, lw=1.3, label=f"{m_col} (AUC = {auc:.3f})")

    ax.plot([0, 1], [0, 1], linestyle="--", color="#8C8C8C", lw=0.8, label="Random (AUC = 0.500)")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.02)
    ax.set_xlabel(xlabel or "False Positive Rate")
    ax.set_ylabel(ylabel or "True Positive Rate")
    ax.legend(frameon=False, loc="lower right", fontsize=5.8)


def main():
    parser = argparse.ArgumentParser(description="通用定量统计与评估图生成器 (plot_stats.py)")
    parser.add_argument(
        "--type",
        choices=["bar", "box", "violin", "line", "scatter", "paired", "roc"],
        default="bar",
        help="统计图类型: bar, box, violin, line, scatter, paired, roc",
    )
    parser.add_argument("--data", type=str, default=None, help="输入数据路径 (.csv/.tsv/.json/.jsonl)")
    parser.add_argument("--x-col", type=str, default=None, help="指定 X 轴 / 分组列名")
    parser.add_argument("--y-col", type=str, default=None, help="指定数值列名")
    parser.add_argument("--group-col", type=str, default=None, help="指定曲线分组列名")
    parser.add_argument("--hue-col", type=str, default=None, help="bar 模式下指定次级分组列（绘制分组柱状图）")
    parser.add_argument("--err", choices=["sd", "sem", "ci95", "bootstrap"], default="sd", help="误差棒统计度量 (默认 sd)")
    parser.add_argument("--journal", type=str, default="nature-single", help="目标期刊/顶会预设")
    parser.add_argument("--palette", type=str, default="nature_main_5", help="色板名称 (取自 assets/palettes.json)")
    parser.add_argument("--output", type=str, default="Fig_stats.pdf", help="输出图片路径")
    parser.add_argument("--xlabel", type=str, default=None, help="自定义 X 轴标签")
    parser.add_argument("--ylabel", type=str, default=None, help="自定义 Y 轴标签")
    parser.add_argument("--title", type=str, default=None, help="可选图标题")
    parser.add_argument("--stats", action="store_true", help="计算真实两两假设检验并绘制显著性括号")
    parser.add_argument("--test", choices=["ttest", "mannwhitney"], default="ttest", help="假设检验方法")
    parser.add_argument("--no-direct-label", action="store_true", help="折线图关闭末端直接标注，改用图例")
    parser.add_argument("--preview", action="store_true", help="导出矢量图时同步保存 _preview.png 供视觉质检")
    parser.add_argument("--latex", action="store_true", help="同步输出 Overleaf / LaTeX figure 代码块")
    parser.add_argument("--demo", action="store_true", help="强制运行演示模式")
    args = parser.parse_args()

    apply_journal_style(journal=args.journal)
    figsize = get_figsize(args.journal, aspect_ratio=0.85)
    colors = get_palette(args.palette)

    df = load_tabular_data(args.data, lambda: generate_synthetic_data(args.type), demo=args.demo)
    fig, ax = plt.subplots(figsize=figsize)

    cols = list(df.columns)
    if args.type == "bar":
        g_col = args.x_col or args.group_col or cols[0]
        v_col = args.y_col or cols[1]
        hue_col = args.hue_col
        if hue_col is None and len(cols) == 3 and args.x_col is None and args.y_col is None and args.group_col is None:
            if not pd.api.types.is_numeric_dtype(df[cols[2]]):
                hue_col = cols[2]
        plot_bar(df, colors, ax, v_col, g_col, xlabel=args.xlabel, ylabel=args.ylabel, run_stats=args.stats, test_type=args.test, err_type=args.err, hue_col=hue_col)
    elif args.type == "box":
        g_col = args.x_col or args.group_col or cols[0]
        v_col = args.y_col or cols[1]
        plot_box(df, colors, ax, v_col, g_col, xlabel=args.xlabel, ylabel=args.ylabel, run_stats=args.stats, test_type=args.test)
    elif args.type == "violin":
        g_col = args.x_col or args.group_col or cols[0]
        v_col = args.y_col or cols[1]
        plot_violin(df, colors, ax, v_col, g_col, xlabel=args.xlabel, ylabel=args.ylabel, run_stats=args.stats, test_type=args.test)
    elif args.type == "line":
        t_col = args.x_col or (cols[0] if len(cols) >= 3 else "Step")
        v_col = args.y_col or (cols[1] if len(cols) >= 3 else "Metric")
        g_col = args.group_col or (cols[2] if len(cols) >= 3 else "Method")
        plot_line(df, colors, ax, t_col, v_col, g_col, xlabel=args.xlabel, ylabel=args.ylabel, direct_label=not args.no_direct_label)
    elif args.type == "scatter":
        x_col = args.x_col or cols[0]
        y_col = args.y_col or cols[1]
        plot_scatter(df, colors, ax, x_col, y_col, xlabel=args.xlabel, ylabel=args.ylabel)
    elif args.type == "paired":
        b_col = args.x_col or (cols[1] if len(cols) >= 3 else cols[0])
        a_col = args.y_col or (cols[2] if len(cols) >= 3 else cols[1])
        plot_paired_comparison(
            ax,
            df[b_col].values,
            df[a_col].values,
            group_names=(b_col, a_col),
            color_before=colors[0],
            color_after=colors[2] if len(colors) > 2 else "#E15759",
        )
        if args.xlabel:
            ax.set_xlabel(args.xlabel)
        ax.set_ylabel(args.ylabel or "Measured Value")
    elif args.type == "roc":
        plot_roc(df, colors, ax, xlabel=args.xlabel, ylabel=args.ylabel)

    if args.title:
        ax.set_title(args.title)

    save_figure(fig, args.output, preview_png=args.preview)
    plt.close(fig)

    if args.latex:
        is_double = "double" in args.journal.lower() or "1.5" in args.journal.lower()
        caption = f"**{args.title or f'Quantitative comparison ({args.type})'}.** Summary across {len(df)} observations."
        print("\n" + generate_latex_snippet(args.output, caption, label=f"fig:{args.type}", is_double_column=is_double))


if __name__ == "__main__":
    main()
