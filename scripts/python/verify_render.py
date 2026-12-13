"""
verify_render.py - 顶刊配图视觉质检与自愈诊断器 (Autonomous Visual QC & Self-Healing Validator)

作为 Agentic 多模态视觉闭环的核心诊断节点:
在 Agent 生成图像后，自动化执行计算机视觉与像素级质检:
1. 边缘裁剪检测 (Edge Clipping): 检测文字、轴线或散点是否因未设 tight_layout 贴近或溢出画布边缘
2. 图像有效性与退化检测 (Degenerate / Blank Canvas): 检测空图、零方差图或全白图像
3. 物理分辨率与期刊尺寸符合性 (Physical DPI & Dimension Audit)
4. 动态对比度与视觉直方图跨度 (Contrast Ratio & Luminance Spread)
5. 输出包含具体自愈指令 (Actionable Self-healing Feedback) 的诊断报告
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from typing import Dict, List, Optional, Tuple
from PIL import Image
import numpy as np

# 导入全局样式引擎
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from global_style import JOURNAL_SPECS_MM, mm_to_inches


def _audit_raster_image(
    image_path: str,
    journal_key: str = "nature-single",
    expected_dpi: int = 600,
    is_vector_preview: bool = False,
) -> Dict:
    """Run pixel-level clipping, blank canvas, DPI, and contrast checks on a raster image."""
    img = Image.open(image_path).convert("RGB")
    w_px, h_px = img.size
    arr = np.array(img)

    issues = []
    warnings = []
    recommendations = []

    # 1. 物理分辨率与尺寸核查 (对矢量 PDF 伴生预览不误报印刷 DPI 告警)
    spec = JOURNAL_SPECS_MM.get(journal_key, JOURNAL_SPECS_MM["nature-single"])
    expected_w_in = mm_to_inches(spec["width"])
    actual_dpi = w_px / expected_w_in

    if not is_vector_preview:
        if actual_dpi < 280:
            issues.append(f"物理印刷分辨率仅有 {int(actual_dpi)} DPI，低于顶刊 300-600 DPI 最低要求！")
            recommendations.append("在 save_figure() 中明确指定 dpi=600。")
        elif actual_dpi < 450:
            warnings.append(f"当前分辨率为 {int(actual_dpi)} DPI，建议针对线图 (Line Art) 提高至 600 DPI。")

    # 2. 图像有效性与空图核查 (Blank Canvas Check)
    std_per_channel = np.std(arr, axis=(0, 1))
    if np.all(std_per_channel < 1.5):
        issues.append("图像几乎呈现全白或纯单色背景，未检测到有效绘图数据点 (Blank Image Detected)！")
        recommendations.append("检查数据加载是否为空，核对 ax.scatter / ax.plot 的坐标范围与可见性。")

    # 3. 边缘裁剪检测 (Edge Clipping / Overflow Detection)
    # 提取四个边缘区域 (边缘外侧 1.5% 像素厚度)
    margin_x = max(2, int(w_px * 0.015))
    margin_y = max(2, int(h_px * 0.015))

    top_border = arr[:margin_y, :, :]
    bottom_border = arr[-margin_y:, :, :]
    left_border = arr[:, :margin_x, :]
    right_border = arr[:, -margin_x:, :]

    # 背景假定为纯白 (R>245, G>245, B>245)
    def count_non_bg(pixels):
        is_bg = (pixels[:, :, 0] > 245) & (pixels[:, :, 1] > 245) & (pixels[:, :, 2] > 245)
        return int(np.sum(~is_bg))

    border_hits = {
        "top": count_non_bg(top_border),
        "bottom": count_non_bg(bottom_border),
        "left": count_non_bg(left_border),
        "right": count_non_bg(right_border),
    }

    edge_limits = {
        "top": w_px * 0.05,
        "bottom": w_px * 0.05,
        "left": h_px * 0.05,
        "right": h_px * 0.05,
    }
    clipped_edges = [k for k, v in border_hits.items() if v > edge_limits[k]]
    self_healing_code = []

    if clipped_edges:
        warnings.append(f"检测到边缘溢出或文字贴边风险 (发生于: {', '.join(clipped_edges)})，可能存在标签或刻度截断！")
        recommendations.append("使用 tight 裁剪导出时，请增大 save_figure(..., pad_inches=0.16) 或扩展坐标轴边界。")
        self_healing_code.append("save_figure(fig, output_path, pad_inches=0.16)")
        if "bottom" in clipped_edges:
            recommendations.append("X 轴刻度或标签贴边截断：旋转刻度或增加刻度间距。")
            self_healing_code.append("ax.tick_params(axis='x', pad=6, labelrotation=25)")
        if "left" in clipped_edges:
            recommendations.append("Y 轴标签或长数值贴边截断：对齐多子图 Y 轴并保留安全留白。")
            self_healing_code.append("fig.align_ylabels()")
        if "right" in clipped_edges:
            recommendations.append("右侧直接标注或图例贴边：适度向右放宽 xlim。")
            self_healing_code.append("x_lo, x_hi = ax.get_xlim(); ax.set_xlim(x_lo, x_hi + (x_hi - x_lo) * 0.12)")
        if "top" in clipped_edges:
            recommendations.append("顶部标题或图元贴边：适度向上放宽 ylim。")
            self_healing_code.append("y_lo, y_hi = ax.get_ylim(); ax.set_ylim(y_lo, y_hi + (y_hi - y_lo) * 0.08)")

    # 4. 对比度范围 (Michelson Contrast)
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    l_min, l_max = np.min(gray), np.max(gray)
    contrast = (l_max - l_min) / max(1.0, (l_max + l_min))

    if contrast < 0.40:
        warnings.append(f"图像动态对比度偏低 (Michelson Contrast: {contrast:.2f})，浅色线条或灰色文字可能在印刷时发虚。")
        recommendations.append("坐标轴线条与文字颜色推荐使用 #262626 (接近纯黑) 增强黑白区分。")
        self_healing_code.append("ax.tick_params(colors='#262626')\nfor spine in ax.spines.values(): spine.set_color('#262626')")

    if not is_vector_preview and actual_dpi < 280:
        self_healing_code.append("save_figure(fig, output_path, dpi=600)")

    status = "FAIL" if issues else ("WARN" if warnings else "PASS")

    return {
        "status": status,
        "file": image_path,
        "dimensions_px": f"{w_px} x {h_px}",
        "estimated_dpi": "Vector" if is_vector_preview else int(actual_dpi),
        "journal_preset": journal_key,
        "contrast_index": round(contrast, 3),
        "border_safety": border_hits,
        "issues": issues,
        "warnings": warnings,
        "recommendations": recommendations,
        "self_healing_code": self_healing_code,
    }


def _find_companion_preview(vector_path: str) -> Optional[str]:
    stem = os.path.splitext(vector_path)[0]
    for candidate in (f"{stem}_preview.png", f"{stem}.png"):
        if os.path.exists(candidate):
            return candidate
    return None


def audit_rendered_image(image_path: str, journal_key: str = "nature-single", expected_dpi: int = 600) -> Dict:
    """
    对生成的图表进行全维度视觉质检。
    支持 PNG/TIFF/JPG 直接像素扫描、HTML/SVG 委托几何与 WCAG 审计、
    以及 PDF/EPS 通过伴生 _preview.png 或 pdftoppm 进行真实像素扫描（无预览时返回 WARN）。
    """
    if not os.path.exists(image_path):
        return {
            "status": "FAIL",
            "file": image_path,
            "issues": [f"Image file does not exist: {image_path}"],
            "recommendations": ["Ensure save_figure() completed successfully."],
        }

    ext = os.path.splitext(image_path)[1].lower()
    if ext in [".svg", ".html", ".htm"]:
        from verify_arch_svg import audit_arch_svg

        svg_report = audit_arch_svg(image_path)
        return {
            "status": svg_report["status"],
            "file": image_path,
            "format": ext.upper(),
            "journal_preset": "Track-B-Arch-SVG",
            "dimensions_px": svg_report.get("viewport", "N/A"),
            "estimated_dpi": "Vector",
            "contrast_index": f"{svg_report.get('contrast_checks', 0)} WCAG checks",
            "issues": svg_report.get("issues", []),
            "warnings": svg_report.get("warnings", []),
            "recommendations": [
                "Adjust card width/positions or token contrast if any WCAG/geometry issues were flagged."
            ]
            if (svg_report.get("issues") or svg_report.get("warnings"))
            else [],
            "self_healing_code": [],
        }

    if ext in [".pdf", ".eps"]:
        preview_path = _find_companion_preview(image_path)
        if preview_path:
            report = _audit_raster_image(
                preview_path, journal_key=journal_key, expected_dpi=expected_dpi, is_vector_preview=True
            )
            report["file"] = image_path
            report["format"] = ext.upper()
            report["audited_preview"] = preview_path
            return report

        pdftoppm = shutil.which("pdftoppm")
        if ext == ".pdf" and pdftoppm:
            with tempfile.TemporaryDirectory() as tmpdir:
                prefix = os.path.join(tmpdir, "page")
                proc = subprocess.run(
                    [pdftoppm, "-png", "-r", "300", "-singlefile", image_path, prefix],
                    capture_output=True,
                    text=True,
                )
                rendered = prefix + ".png"
                if proc.returncode == 0 and os.path.exists(rendered):
                    report = _audit_raster_image(
                        rendered, journal_key=journal_key, expected_dpi=expected_dpi, is_vector_preview=True
                    )
                    report["file"] = image_path
                    report["format"] = ext.upper()
                    report["audited_preview"] = "pdftoppm@300dpi"
                    return report

        return {
            "status": "WARN",
            "file": image_path,
            "format": ext.upper(),
            "journal_preset": journal_key,
            "dimensions_px": "Vector",
            "estimated_dpi": "Vector",
            "contrast_index": "N/A",
            "issues": [],
            "warnings": [
                f"Vector file ({ext.upper()}) has no companion raster preview for pixel-level clipping/contrast inspection."
            ],
            "recommendations": [
                "Re-run with --preview (or save_figure(..., preview_png=True)) to generate a companion _preview.png for full visual QC."
            ],
            "self_healing_code": [],
        }

    if ext not in [".png", ".tif", ".tiff", ".jpg", ".jpeg"]:
        return {
            "status": "WARN",
            "file": image_path,
            "format": ext.upper() or "UNKNOWN",
            "journal_preset": journal_key,
            "issues": [],
            "warnings": [f"Unsupported image extension '{ext}' for pixel inspection."],
            "recommendations": ["Export to .png, .pdf (with --preview), or .svg/.html."],
            "self_healing_code": [],
        }

    return _audit_raster_image(image_path, journal_key=journal_key, expected_dpi=expected_dpi)


def format_qc_markdown(report: Dict) -> str:
    """生成面向 Agent 的结构化自愈反馈报告"""
    status_icon = "✅ PASS" if report["status"] == "PASS" else ("🟡 WARN" if report["status"] == "WARN" else "❌ FAIL")

    lines = [
        f"## 顶刊视觉质量质检诊断卡 (Visual QC Card): `{os.path.basename(report['file'])}`",
        f"**质检状态**: {status_icon} | **期刊预设**: `{report.get('journal_preset', 'N/A')}`",
        f"- **像素几何**: {report.get('dimensions_px', 'N/A')} (估算物理精度: ~{report.get('estimated_dpi', 'N/A')} DPI)",
        f"- **对比度指数**: {report.get('contrast_index', 'N/A')}",
    ]

    if report.get("issues"):
        lines.append("\n### 🔴 阻断缺陷 (Blocking Issues)")
        for iss in report["issues"]:
            lines.append(f"- {iss}")

    if report.get("warnings"):
        lines.append("\n### 🟡 排版告警 (Warnings)")
        for w in report["warnings"]:
            lines.append(f"- {w}")

    if report.get("recommendations"):
        lines.append("\n### 🛠️ 自愈修复建议 (Actionable Recommendations)")
        for rec in report["recommendations"]:
            lines.append(f"- {rec}")

    if report.get("self_healing_code"):
        lines.append("\n### 🤖 Coding Agent 代码级自愈补丁 (Executable Self-Healing Patches)")
        lines.append("```python")
        for code in report["self_healing_code"]:
            lines.append(f"# 自愈修补: {code}")
            lines.append(f"{code}")
        lines.append("```")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="顶刊配图视觉质检诊断器 (verify_render.py)")
    parser.add_argument("image", type=str, help="待检测图像路径 (PNG, TIFF, PDF 等)")
    parser.add_argument("--journal", type=str, default="nature-single", help="期刊预设")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="输出报告格式")
    args = parser.parse_args()

    report = audit_rendered_image(args.image, journal_key=args.journal)

    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_qc_markdown(report))


if __name__ == "__main__":
    main()
