"""
global_style.py - 顶刊风格全局配置模块 (Global Publication Style Engine)

为 Matplotlib 提供符合 Nature, Science, Cell 等顶刊硬规范的全局样式参数、
尺寸计算、色板加载与矢量图导出工具。
"""

from contextlib import contextmanager
import json
import os
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from typing import Callable, Dict, List, Optional, Tuple, Union

# 路径常量
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
PALETTES_JSON_PATH = os.path.join(SKILL_ROOT, "assets", "palettes.json")

# 期刊与学术顶会尺寸定义 (单位: 毫米 mm)
JOURNAL_SPECS_MM = {
    # Nature Portfolio
    "nature-single": {"width": 89.0, "max_height": 247.0},
    "nature-1.5": {"width": 120.0, "max_height": 247.0},
    "nature-double": {"width": 180.0, "max_height": 247.0},
    # Science (AAAS)
    "science-single": {"width": 55.0, "max_height": 250.0},
    "science-1.5": {"width": 120.0, "max_height": 250.0},
    "science-double": {"width": 178.0, "max_height": 250.0},
    # Cell Press
    "cell-single": {"width": 85.0, "max_height": 235.0},
    "cell-1.5": {"width": 114.0, "max_height": 235.0},
    "cell-double": {"width": 174.0, "max_height": 235.0},
    # AI / CS Conferences (NeurIPS, ICLR, ICML, CVPR, IEEE)
    "neurips-single": {"width": 139.7, "max_height": 209.5},  # 5.5 in
    "iclr-single": {"width": 139.7, "max_height": 209.5},     # 5.5 in
    "icml-single": {"width": 82.55, "max_height": 235.0},    # 3.25 in
    "icml-double": {"width": 171.45, "max_height": 235.0},   # 6.75 in
    "cvpr-single": {"width": 82.55, "max_height": 228.6},    # 3.25 in
    "cvpr-double": {"width": 174.6, "max_height": 228.6},    # 6.875 in
    "tpami-single": {"width": 88.9, "max_height": 240.0},    # 3.5 in
    "tpami-double": {"width": 181.8, "max_height": 240.0},   # 7.16 in
    # Clinical & Other
    "pnas-single": {"width": 86.0, "max_height": 225.0},
    "pnas-double": {"width": 178.0, "max_height": 225.0},
    "lancet-single": {"width": 85.0, "max_height": 240.0},
    "lancet-double": {"width": 175.0, "max_height": 240.0},
    "nejm-single": {"width": 86.0, "max_height": 230.0},
    "nejm-double": {"width": 178.0, "max_height": 230.0},
}


def mm_to_inches(mm: float) -> float:
    """将毫米转换为英寸"""
    return mm / 25.4


def load_palettes() -> Dict:
    """加载结构化色板库 assets/palettes.json"""
    if not os.path.exists(PALETTES_JSON_PATH):
        raise FileNotFoundError(f"Palettes file not found at: {PALETTES_JSON_PATH}")
    with open(PALETTES_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_palette(name: str, category: Optional[str] = None) -> List[str]:
    """
    根据名称检索色板色值列表。
    支持分类色、连续色、分歧色、荧光色与强调色。
    """
    data = load_palettes()
    if category and category in data:
        cat_data = data[category]
        if name in cat_data:
            entry = cat_data[name]
            return entry["colors"] if isinstance(entry, dict) and "colors" in entry else entry
    
    # 全局搜寻
    for cat_name, cat_dict in data.items():
        if isinstance(cat_dict, dict) and name in cat_dict:
            entry = cat_dict[name]
            if isinstance(entry, dict) and "colors" in entry:
                return entry["colors"]
            elif isinstance(entry, list):
                return entry
            elif isinstance(entry, dict) and "channels" in entry:
                return entry["colors"]
    
    # 强调色单独处理
    if "accent" in data and name in data["accent"]:
        val = data["accent"][name]
        return val if isinstance(val, list) else [val]
        
    raise KeyError(f"Palette '{name}' not found in {PALETTES_JSON_PATH}")


def get_figsize(journal_key: str = "nature-single", aspect_ratio: float = 0.75) -> Tuple[float, float]:
    """
    根据期刊预设和长宽比计算标准画布宽高 (英寸)。
    例如: nature-single -> 89mm 宽，高度按比例计算。
    """
    key = journal_key.lower().strip()
    if key not in JOURNAL_SPECS_MM:
        # 降级默认按 nature-single
        key = "nature-single"
    spec = JOURNAL_SPECS_MM[key]
    width_in = mm_to_inches(spec["width"])
    height_in = width_in * aspect_ratio
    max_height_in = mm_to_inches(spec["max_height"])
    if height_in > max_height_in:
        height_in = max_height_in
    return (round(width_in, 2), round(height_in, 2))


def apply_journal_style(
    journal: str = "nature",
    style_family: Optional[str] = None,
    font_family: Optional[str] = None,
    base_font_size: float = 7.0,
    line_width: float = 0.8
):
    """
    配置全局 Matplotlib rcParams，严格适配 Nature / Science / Cell 及 AI 顶会 (NeurIPS/ICML/CVPR)。
    - 双轨字族支持:
      * sans: Arial / Helvetica 无衬线 (Nature / Science / Cell 生物医药首选)
      * serif: Times New Roman / STIX 衬线 (NeurIPS / ICML / ICLR / CVPR / LaTeX 论文首选)
    - 字体嵌入: Type 42 (TrueType)，禁止 Type 3 栅格化文字
    - 线条: 0.8pt 坐标轴，刻度线外凸
    - 去除上右边框
    """
    j_key = journal.lower().strip()
    is_ai_conf = any(prefix in j_key for prefix in ["neurips", "iclr", "icml", "cvpr", "tpami", "ieee"])

    if style_family is None:
        style_family = "serif" if is_ai_conf else "sans"

    if style_family == "serif":
        selected_family = "serif"
        font_list = [font_family or "Times New Roman", "Nimbus Roman", "DejaVu Serif", "Times", "serif"]
        math_fontset = "stix"
    else:
        selected_family = "sans-serif"
        font_list = [font_family or "Arial", "Helvetica", "DejaVu Sans", "sans-serif"]
        math_fontset = "dejavusans"

    mpl.rcParams.update({
        # 字体引擎与嵌入
        "font.family": selected_family,
        f"font.{selected_family}": font_list,
        "mathtext.fontset": math_fontset,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "text.usetex": False,

        # 字号阶梯 (7pt 基准)
        "font.size": base_font_size,
        "axes.titlesize": base_font_size + 1.0,
        "axes.labelsize": base_font_size,
        "xtick.labelsize": base_font_size - 0.5,
        "ytick.labelsize": base_font_size - 0.5,
        "legend.fontsize": base_font_size - 0.5,
        "legend.title_fontsize": base_font_size,
        "figure.titlesize": base_font_size + 2.0,

        # 坐标轴与线宽
        "axes.linewidth": line_width,
        "axes.edgecolor": "#262626",
        "axes.labelcolor": "#262626",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,

        # 刻度线
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.minor.size": 2.0,
        "ytick.minor.size": 2.0,
        "xtick.major.width": line_width * 0.8,
        "ytick.major.width": line_width * 0.8,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.color": "#262626",
        "ytick.color": "#262626",

        # 折线与点
        "lines.linewidth": 1.2,
        "lines.markersize": 4.0,
        "patch.linewidth": line_width,

        # 图例
        "legend.frameon": False,
        "legend.borderpad": 0.2,
        "legend.handlelength": 1.0,
        "legend.handletextpad": 0.4,

        # 绘图底色与 DPI
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
        "savefig.edgecolor": "#FFFFFF",
        "savefig.dpi": 600,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.11,
    })


@contextmanager
def journal_style(
    journal: str = "neurips-single",
    style_family: Optional[str] = None,
    font_family: Optional[str] = None,
    base_font_size: float = 7.0,
    line_width: float = 0.8,
):
    """Context manager applying journal rcParams without permanently mutating global state."""
    with mpl.rc_context():
        apply_journal_style(
            journal=journal,
            style_family=style_family,
            font_family=font_family,
            base_font_size=base_font_size,
            line_width=line_width,
        )
        yield


def setup_figure(
    journal: str = "neurips-single",
    aspect_ratio: float = 0.75,
    style_family: Optional[str] = None,
    base_font_size: float = 7.0,
):
    """One-line helper: apply journal style and return a 1:1 physically sized (fig, ax)."""
    apply_journal_style(journal=journal, style_family=style_family, base_font_size=base_font_size)
    return plt.subplots(figsize=get_figsize(journal, aspect_ratio=aspect_ratio))


def load_tabular_data(
    data_path: Optional[str],
    demo_builder: Callable[[], "pd.DataFrame"],
    demo: bool = False,
):
    """
    Safely load tabular/log data (.csv, .tsv, .json, .jsonl).
    Raises FileNotFoundError if an explicit data_path does not exist (never silently fakes data).
    """
    import pandas as pd

    if demo or not data_path:
        return demo_builder()

    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Input data file not found: {data_path}")

    ext = os.path.splitext(data_path)[1].lower()
    if ext in [".tsv", ".txt"]:
        df = pd.read_csv(data_path, sep="\t")
    elif ext == ".jsonl":
        df = pd.read_json(data_path, lines=True)
    elif ext == ".json":
        try:
            df = pd.read_json(data_path)
        except ValueError:
            df = pd.read_json(data_path, lines=True)
    else:
        df = pd.read_csv(data_path)

    print(f"[INFO] Loaded input data from: {data_path} ({len(df)} rows)")
    return df


def despine(ax, top: bool = True, right: bool = True, left: bool = False, bottom: bool = False):
    """移除坐标轴指定外边框"""
    if top:
        ax.spines["top"].set_visible(False)
    if right:
        ax.spines["right"].set_visible(False)
    if left:
        ax.spines["left"].set_visible(False)
    if bottom:
        ax.spines["bottom"].set_visible(False)


def add_significance_bracket(
    ax,
    x1: float,
    x2: float,
    y: float,
    h: float,
    text: str = "***",
    text_offset: float = 0.005,
    lw: float = 0.8,
    color: str = "#262626"
):
    """
    在指定位置绘制统计学显著性横线与星号/p值标注。
    x1, x2: 两端 X 坐标
    y: 横线基础 Y 坐标
    h: 两端下折钩状高差
    text: 标注文字，如 '*', '**', '***', 'P = 0.003', 'ns'
    """
    # 绘制下折横线: (x1, y - h) -> (x1, y) -> (x2, y) -> (x2, y - h)
    ax.plot([x1, x1, x2, x2], [y - h, y, y, y - h], lw=lw, c=color, clip_on=False)
    # 标注文本居中
    ax.text((x1 + x2) * 0.5, y + text_offset, text, ha='center', va='bottom', color=color,
            fontsize=ax.yaxis.label.get_fontsize() - 0.5, clip_on=False)


def direct_label_lines(
    ax,
    lines: List,
    labels: List[str],
    x_offsets: Optional[List[float]] = None,
    y_offsets: Optional[List[float]] = None,
    fontsize: float = 6.5,
    fontweight: str = "normal"
):
    """
    Tufte 直接标注准则 (Direct Line Labeling):
    在折线末端直接标注组别名或模型名，彻底替代右上角孤立图例框，降低审稿人视线跳跃与认知负荷。
    """
    for i, (line, label) in enumerate(zip(lines, labels)):
        xdata = line.get_xdata()
        ydata = line.get_ydata()
        if len(xdata) == 0 or len(ydata) == 0:
            continue
        last_x = xdata[-1]
        last_y = ydata[-1]
        c = line.get_color()

        dx = x_offsets[i] if (x_offsets and i < len(x_offsets)) else 0.0
        dy = y_offsets[i] if (y_offsets and i < len(y_offsets)) else 0.0

        # 如果 X 轴是对数坐标，微调乘法偏移
        if ax.get_xscale() == "log":
            target_x = last_x * (1.03 + dx)
        else:
            xlim = ax.get_xlim()
            span = xlim[1] - xlim[0]
            target_x = last_x + span * 0.015 + dx

        target_y = last_y + dy
        ax.text(
            target_x,
            target_y,
            f" {label}",
            va="center",
            ha="left",
            color=c,
            fontsize=fontsize,
            fontweight=fontweight,
            clip_on=False,
            zorder=5
        )


def plot_paired_comparison(
    ax,
    data_before: Union[List[float], np.ndarray],
    data_after: Union[List[float], np.ndarray],
    group_names: Tuple[str, str] = ("Before", "After"),
    color_before: str = "#4E79A7",
    color_after: str = "#E15759",
    line_color: str = "#A0AEC0",
    line_alpha: float = 0.6,
    point_size: float = 24.0,
    show_mean: bool = True
):
    """
    配对实验斜率连线图 (Paired Slopegraph):
    严禁将配对实验拆解为无关联独立柱状图。本函数使用连线展示每一对样本个体的演变趋势。
    """
    import numpy as np
    b = np.asarray(data_before)
    a = np.asarray(data_after)
    n = len(b)
    if len(a) != n:
        raise ValueError("data_before and data_after must have equal length for paired comparison.")

    x0 = 0
    x1 = 1

    # 1. 绘制个体配对细连线
    for i in range(n):
        ax.plot([x0, x1], [b[i], a[i]], color=line_color, lw=0.8, alpha=line_alpha, zorder=2)

    # 2. 绘制散点
    ax.scatter(np.repeat(x0, n), b, color=color_before, edgecolors="#262626", s=point_size, lw=0.6, alpha=0.9, zorder=3)
    ax.scatter(np.repeat(x1, n), a, color=color_after, edgecolors="#262626", s=point_size, lw=0.6, alpha=0.9, zorder=3)

    # 3. 可选均值横线
    if show_mean:
        mean_b = np.mean(b)
        mean_a = np.mean(a)
        ax.hlines(mean_b, x0 - 0.15, x0 + 0.15, colors="#262626", linewidths=1.5, zorder=4)
        ax.hlines(mean_a, x1 - 0.15, x1 + 0.15, colors="#262626", linewidths=1.5, zorder=4)

    ax.set_xticks([x0, x1])
    ax.set_xticklabels(group_names)
    ax.set_xlim(-0.35, 1.35)


def align_axis_labels(fig):
    """
    强制对齐图表中所有子图的 X 轴和 Y 轴标签 (Pixel-perfect Spine Alignment)。
    消除由于刻度字符长短不一导致的子图内框物理错位。
    """
    try:
        fig.align_ylabels()
        fig.align_xlabels()
    except Exception:
        pass


def format_scientific_log_axis(ax, axis: str = "x", base: int = 10):
    """
    标准化对数坐标轴刻度:
    1. 开启次级刻度线 (Minor Ticks)
    2. 将指数格式化为 LaTeX 数学公式 $10^{k}$，拒绝出现裸字符串 '1e+03'
    """
    import matplotlib.ticker as ticker
    target_axis = ax.xaxis if axis == "x" else ax.yaxis
    target_axis.set_minor_locator(ticker.LogLocator(base=base, subs='auto'))
    target_axis.set_minor_formatter(ticker.NullFormatter())
    target_axis.set_major_formatter(ticker.LogFormatterMathtext(base=base))


def compute_error_summary(
    values,
    err_type: str = "sd",
    n_boot: int = 2000,
    seed: int = 42,
) -> Tuple[float, float, float]:
    """
    Compute (mean, lower_err, upper_err) for 'sd', 'sem', 'ci95', or 'bootstrap' (95% percentile CI).
    """
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return (0.0, 0.0, 0.0)
    center = float(np.mean(arr))
    if len(arr) == 1:
        return (center, 0.0, 0.0)
    sd = float(np.std(arr, ddof=1))
    if err_type == "sem":
        half = sd / float(np.sqrt(len(arr)))
        return (center, half, half)
    if err_type == "ci95":
        half = 1.96 * sd / float(np.sqrt(len(arr)))
        return (center, half, half)
    if err_type == "bootstrap":
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
        boot_means = np.mean(arr[idx], axis=1)
        lo, hi = np.percentile(boot_means, [2.5, 97.5])
        return (center, max(0.0, center - float(lo)), max(0.0, float(hi) - center))
    return (center, sd, sd)


def save_figure(
    fig,
    filepath: str,
    dpi: int = 600,
    transparent: bool = False,
    preview_png: bool = False,
    pad_inches: float = 0.11,
) -> Optional[str]:
    """
    保存高分辨率图表。支持 PDF (首选矢量), SVG, EPS, PNG, TIFF。
    自动保证目录存在，采用无损压缩与抗锯齿；可选同步导出 _preview.png 供视觉自检。
    """
    out_dir = os.path.dirname(filepath)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    
    ext = os.path.splitext(filepath)[1].lower()
    save_kwargs = {
        "dpi": dpi,
        "bbox_inches": "tight",
        "pad_inches": pad_inches,
        "transparent": transparent
    }
    
    if ext in [".pdf", ".eps", ".svg"]:
        # 矢量格式保持无损矢量文字
        fig.savefig(filepath, format=ext[1:], **save_kwargs)
    elif ext in [".tif", ".tiff"]:
        # 高精度 TIFF
        fig.savefig(filepath, format="tiff", pil_kwargs={"compression": "tiff_lzw"}, **save_kwargs)
    else:
        fig.savefig(filepath, **save_kwargs)
    print(f"[OK] Figure successfully saved: {filepath} (Format: {ext.upper() or 'PNG'}, DPI: {dpi})")

    if preview_png and ext in [".pdf", ".eps", ".svg"]:
        preview_path = os.path.splitext(filepath)[0] + "_preview.png"
        fig.savefig(
            preview_path,
            format="png",
            dpi=min(dpi, 300),
            bbox_inches="tight",
            pad_inches=pad_inches,
            transparent=transparent,
        )
        print(f"[OK] Companion preview PNG saved: {preview_path} (DPI: {min(dpi, 300)})")
        return preview_path
    return None


def get_semantic_palette(
    groups: List[str],
    proposed_names: Optional[List[str]] = None,
    baseline_names: Optional[List[str]] = None,
    palette_name: str = "nature_main_5"
) -> Dict[str, str]:
    """
    语义色彩角色映射器 (Semantic Role Palette Mapper):
    解决因数据框列序变化导致的色彩混乱问题。确保:
    - 对照组 / 基线 (Control / Baseline / WT): 赋予统一中性灰 (#8C8C8C / #6C757D)
    - 核心突破方法 (Proposed / SOTA / Ours): 赋予唯一视觉锚点强调色 (珊瑚红 #E15759 或纯净学术蓝 #4E79A7)
    - 次要/消融实验组: 赋予有序分类色板中的低饱和辅助色
    """
    base_keywords = {"control", "vehicle", "baseline", "wt", "standard", "vanilla", "base", "ctrl"}
    prop_keywords = {"ours", "proposed", "combo", "sota", "model-x", "frontier", "lead", "synergy"}

    palette_colors = get_palette(palette_name)
    color_pool = [c for c in palette_colors if c not in ["#E15759", "#8C8C8C", "#6C757D"]]
    
    mapping = {}
    remaining = []
    
    prop_set = set([n.lower() for n in proposed_names]) if proposed_names else set()
    base_set = set([n.lower() for n in baseline_names]) if baseline_names else set()

    for g in groups:
        g_clean = str(g).strip()
        g_lower = g_clean.lower()
        if g_lower in prop_set or any(k in g_lower for k in prop_keywords):
            mapping[g_clean] = "#E15759"  # 核心强调珊瑚红
        elif g_lower in base_set or any(k in g_lower for k in base_keywords):
            mapping[g_clean] = "#8C8C8C"  # 中性低饱和灰
        else:
            remaining.append(g_clean)

    # 为其余组分配分类色
    for i, g in enumerate(remaining):
        mapping[g] = color_pool[i % len(color_pool)] if color_pool else palette_colors[i % len(palette_colors)]

    return mapping


def auto_repel_labels(
    ax,
    x_coords: List[float],
    y_coords: List[float],
    labels: List[str],
    fontsize: float = 6.0,
    color: str = "#262626",
    arrow_color: str = "#8C8C8C",
    box_color: Optional[str] = None
):
    """
    密集数据标签自动避让防遮挡引擎 (Dense Label De-confliction Engine):
    - 优先尝试 adjustText (若已安装)
    - 若未安装，自动执行纯 Python 迭代弹簧斥力场算法 (Force-directed Repulsion)
    - 当标签移动距离超过阈值时，自动附带极细指引连线 (Leader Line)
    """
    import math
    import numpy as np
    try:
        import adjustText
        texts = []
        for x, y, lab in zip(x_coords, y_coords, labels):
            t = ax.text(x, y, lab, fontsize=fontsize, color=color, zorder=5)
            texts.append(t)
        adjustText.adjust_text(texts, ax=ax, arrowprops=dict(arrowstyle="-", color=arrow_color, lw=0.5))
        return texts
    except (ImportError, Exception):
        pass

    # 原生弹簧斥力场算法
    n = len(x_coords)
    if n == 0:
        return []

    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    x_is_log = ax.get_xscale() == "log"
    y_is_log = ax.get_yscale() == "log"

    cur_x = np.array(x_coords, dtype=float)
    cur_y = np.array(y_coords, dtype=float)
    orig_x = np.copy(cur_x)
    orig_y = np.copy(cur_y)

    if x_is_log:
        x_lo, x_hi = np.log10(max(1e-30, xlim[0])), np.log10(max(1e-30, xlim[1]))
        work_x = np.log10(np.maximum(1e-30, cur_x))
    else:
        x_lo, x_hi = float(xlim[0]), float(xlim[1])
        work_x = cur_x

    if y_is_log:
        y_lo, y_hi = np.log10(max(1e-30, ylim[0])), np.log10(max(1e-30, ylim[1]))
        work_y = np.log10(np.maximum(1e-30, cur_y))
    else:
        y_lo, y_hi = float(ylim[0]), float(ylim[1])
        work_y = cur_y

    x_span = max(1e-6, x_hi - x_lo)
    y_span = max(1e-6, y_hi - y_lo)

    norm_x = (work_x - x_lo) / x_span
    norm_y = (work_y - y_lo) / y_span

    # 估计标签在归一化坐标系中的大致尺寸
    w_norm = 0.08
    h_norm = 0.04

    # 迭代斥力优化
    for _ in range(40):
        moved = False
        for i in range(n):
            for j in range(i + 1, n):
                dx = norm_x[i] - norm_x[j]
                dy = norm_y[i] - norm_y[j]
                dist_x = abs(dx)
                dist_y = abs(dy)

                if dist_x < w_norm and dist_y < h_norm:
                    moved = True
                    repel_x = (w_norm - dist_x) * (1.0 if dx >= 0 else -1.0) * 0.4
                    repel_y = (h_norm - dist_y) * (1.0 if dy >= 0 else -1.0) * 0.4
                    if dist_x == 0 and dist_y == 0:
                        repel_x = 0.02
                        repel_y = 0.02

                    norm_x[i] += repel_x
                    norm_x[j] -= repel_x
                    norm_y[i] += repel_y
                    norm_y[j] -= repel_y
        if not moved:
            break

    norm_x = np.clip(norm_x, 0.02, 0.98)
    norm_y = np.clip(norm_y, 0.02, 0.98)

    work_res_x = norm_x * x_span + x_lo
    work_res_y = norm_y * y_span + y_lo
    res_x = (10.0 ** work_res_x) if x_is_log else work_res_x
    res_y = (10.0 ** work_res_y) if y_is_log else work_res_y

    text_objs = []
    for i in range(n):
        ox, oy = orig_x[i], orig_y[i]
        rx, ry = res_x[i], res_y[i]
        dist_norm = math.sqrt(((work_res_x[i] - work_x[i]) / x_span) ** 2 + ((work_res_y[i] - work_y[i]) / y_span) ** 2)

        bbox_props = dict(boxstyle="round,pad=0.15", facecolor=box_color or "#FFFFFF", edgecolor="none", alpha=0.8) if box_color else None

        if dist_norm > 0.025:
            # 距离较远，绘制极细指引线
            ax.plot([ox, rx], [oy, ry], color=arrow_color, lw=0.5, linestyle="-", zorder=4)

        t = ax.text(rx, ry, labels[i], fontsize=fontsize, color=color, ha="center", va="center", bbox=bbox_props, zorder=5)
        text_objs.append(t)

    return text_objs


def generate_latex_snippet(
    image_path: str,
    caption: str,
    label: str = "fig:main",
    is_double_column: bool = False,
    position: str = "t"
) -> str:
    """
    生成可直接复制到 Overleaf / LaTeX 的标准 figure 代码环境块 (Copy-Paste Ready)
    """
    import re
    # 转换 Markdown 格式为 LaTeX 格式，并保护 $...$ 数学公式内部不被错误转义
    tex_caption = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', caption)
    tex_caption = re.sub(r'\*(.*?)\*', r'\\textit{\1}', tex_caption)
    parts = re.split(r'(\$[^$]+\$)', tex_caption)
    for idx in range(0, len(parts), 2):
        parts[idx] = parts[idx].replace("_", "\\_").replace("%", "\\%")
    tex_caption = "".join(parts)

    env = "figure*" if is_double_column else "figure"
    width_macro = "\\textwidth" if is_double_column else "\\linewidth"
    filename = os.path.basename(image_path)

    snippet = [
        f"% ==================== Overleaf / LaTeX Snippet ({filename}) ====================",
        f"\\begin{{{env}}}[{position}]",
        f"  \\centering",
        f"  \\includegraphics[width={width_macro}]{{figures/{filename}}}",
        f"  \\caption{{{tex_caption}}}",
        f"  \\label{{{label}}}",
        f"\\end{{{env}}}",
        f"% ==============================================================================",
    ]
    return "\n".join(snippet)
