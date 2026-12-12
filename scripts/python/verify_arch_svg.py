"""
verify_arch_svg.py - Standalone SVG & HTML+SVG Geometry and WCAG Contrast Auditor.

Audits Track B architecture diagrams (.html with inline <svg> or standalone .svg):
1. Viewport bounds & card-to-card overlap detection
2. Text-vs-card bounding-box overflow estimation
3. Connector segment intersection through non-endpoint cards
4. WCAG 2.x text contrast ratio verification (with rgba compositing)
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _parse_float(val: Optional[str], default: float = 0.0) -> float:
    if not val:
        return default
    m = re.search(r"[-+]?\d*\.?\d+", str(val))
    return float(m.group(0)) if m else default


def _parse_translate(transform: Optional[str]) -> Tuple[float, float]:
    if not transform:
        return 0.0, 0.0
    m = re.search(r"translate\(\s*([^,\s)]+)(?:[\s,]+([^)]+))?\s*\)", transform)
    if not m:
        return 0.0, 0.0
    return float(m.group(1)), float(m.group(2) or 0.0)


def parse_color(color_str: Optional[str], bg: Tuple[int, int, int] = (255, 255, 255)) -> Optional[Tuple[int, int, int]]:
    """Parse hex, rgb(), or rgba() and alpha-composite over bg."""
    if not color_str or color_str.strip().lower() in ("none", "transparent"):
        return None
    s = color_str.strip()
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            return tuple(int(c * 2, 16) for c in h)  # type: ignore[return-value]
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        return None
    m = re.match(r"rgba?\(\s*([^)]+)\s*\)", s, re.IGNORECASE)
    if m:
        parts = [p.strip() for p in m.group(1).split(",")]
        if len(parts) >= 3:
            r, g, b = float(parts[0]), float(parts[1]), float(parts[2])
            a = float(parts[3]) if len(parts) >= 4 else 1.0
            return (
                int(round(r * a + bg[0] * (1.0 - a))),
                int(round(g * a + bg[1] * (1.0 - a))),
                int(round(b * a + bg[2] * (1.0 - a))),
            )
    return None


def relative_luminance(rgb: Tuple[int, int, int]) -> float:
    """Compute WCAG 2.x relative luminance."""
    def channel(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(c1: Tuple[int, int, int], c2: Tuple[int, int, int]) -> float:
    """Compute WCAG 2.x contrast ratio between two RGB colors."""
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _point_in_rect(px: float, py: float, rx: float, ry: float, rw: float, rh: float, pad: float = 0.0) -> bool:
    return (rx - pad <= px <= rx + rw + pad) and (ry - pad <= py <= ry + rh + pad)


def _ccw(ax: float, ay: float, bx: float, by: float, cx: float, cy: float) -> bool:
    return (cy - ay) * (bx - ax) > (by - ay) * (cx - ax)


def _segments_intersect(
    p1: Tuple[float, float], p2: Tuple[float, float], p3: Tuple[float, float], p4: Tuple[float, float]
) -> bool:
    return (_ccw(p1[0], p1[1], p3[0], p3[1], p4[0], p4[1]) != _ccw(p2[0], p2[1], p3[0], p3[1], p4[0], p4[1])) and (
        _ccw(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1]) != _ccw(p1[0], p1[1], p2[0], p2[1], p4[0], p4[1])
    )


def _segment_intersects_rect(
    p1: Tuple[float, float], p2: Tuple[float, float], rx: float, ry: float, rw: float, rh: float
) -> bool:
    if _point_in_rect(p1[0], p1[1], rx, ry, rw, rh) or _point_in_rect(p2[0], p2[1], rx, ry, rw, rh):
        return True
    tl = (rx, ry)
    tr = (rx + rw, ry)
    br = (rx + rw, ry + rh)
    bl = (rx, ry + rh)
    for e1, e2 in [(tl, tr), (tr, br), (br, bl), (bl, tl)]:
        if _segments_intersect(p1, p2, e1, e2):
            return True
    return False


def _parse_path_points(d: str) -> List[Tuple[float, float]]:
    """Extract straight-line vertices from M/L path commands."""
    tokens = re.findall(r"[MLHVZmlhvz]|[-+]?\d*\.?\d+", d)
    pts: List[Tuple[float, float]] = []
    cmd = ""
    i = 0
    cx, cy = 0.0, 0.0
    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            continue
        if cmd in ("M", "L") and i + 1 < len(tokens):
            cx, cy = float(tokens[i]), float(tokens[i + 1])
            pts.append((cx, cy))
            i += 2
        elif cmd == "H":
            cx = float(tokens[i])
            pts.append((cx, cy))
            i += 1
        elif cmd == "V":
            cy = float(tokens[i])
            pts.append((cx, cy))
            i += 1
        else:
            i += 1
    return pts


def extract_svg_root(file_path: str) -> ET.Element:
    """Load .svg or extract inline <svg> from .html file."""
    content = Path(file_path).read_text(encoding="utf-8")
    ext = Path(file_path).suffix.lower()
    if ext in (".html", ".htm"):
        m = re.search(r"<svg\b[^>]*>.*?</svg>", content, re.DOTALL | re.IGNORECASE)
        if not m:
            raise ValueError(f"No inline <svg> found in HTML file: {file_path}")
        svg_text = m.group(0)
    else:
        svg_text = content
    return ET.fromstring(svg_text)


def audit_arch_svg(file_path: str) -> Dict:
    """Run geometry, text overflow, edge-routing, and WCAG 2.x contrast audit."""
    path = Path(file_path)
    if not path.exists():
        return {"status": "FAIL", "file": file_path, "issues": [f"File not found: {file_path}"], "warnings": []}

    try:
        root = extract_svg_root(file_path)
    except Exception as exc:
        return {"status": "FAIL", "file": file_path, "issues": [f"Invalid SVG/HTML XML: {exc}"], "warnings": []}

    vb = root.attrib.get("viewBox", "")
    vb_nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", vb)]
    if len(vb_nums) == 4:
        vw, vh = vb_nums[2], vb_nums[3]
    else:
        vw = _parse_float(root.attrib.get("width"), 1120.0)
        vh = _parse_float(root.attrib.get("height"), 640.0)

    # Detect canvas background color
    canvas_bg = (255, 255, 255)
    for child in root:
        if _strip_ns(child.tag) == "rect":
            w = _parse_float(child.attrib.get("width"))
            h = _parse_float(child.attrib.get("height"))
            if w >= vw * 0.9 and h >= vh * 0.9:
                parsed = parse_color(child.attrib.get("fill"))
                if parsed:
                    canvas_bg = parsed
                break

    issues: List[str] = []
    warnings: List[str] = []
    cards: List[Tuple[str, float, float, float, float]] = []
    contrast_checks = 0

    def walk(elem: ET.Element, tx: float, ty: float, local_bg: Tuple[int, int, int]) -> None:
        nonlocal contrast_checks
        tag = _strip_ns(elem.tag)
        dx, dy = _parse_translate(elem.attrib.get("transform"))
        cur_x, cur_y = tx + dx, ty + dy
        cls = elem.attrib.get("class", "")

        if tag == "g" and "arch-node" in cls:
            card_rect = None
            card_title = "Unnamed"
            for sub in elem:
                if _strip_ns(sub.tag) == "rect" and card_rect is None:
                    card_rect = sub
                elif _strip_ns(sub.tag) == "text" and card_title == "Unnamed":
                    card_title = "".join(sub.itertext()).strip() or "Unnamed"
            if card_rect is not None:
                rx = cur_x + _parse_float(card_rect.attrib.get("x"))
                ry = cur_y + _parse_float(card_rect.attrib.get("y"))
                rw = _parse_float(card_rect.attrib.get("width"))
                rh = _parse_float(card_rect.attrib.get("height"))
                cards.append((card_title, rx, ry, rw, rh))

                if rx < 0 or ry < 0 or rx + rw > vw or ry + rh > vh:
                    issues.append(f"Out of bounds: '{card_title}' ({rx:.0f},{ry:.0f},{rw:.0f}x{rh:.0f}) exceeds {vw:.0f}x{vh:.0f}")

                fill_rgb = parse_color(card_rect.attrib.get("fill"), bg=local_bg) or local_bg
                # Detect right-aligned badge x-coordinate for title-vs-badge collision check
                badge_left_x: Optional[float] = None
                for sub in elem:
                    if _strip_ns(sub.tag) == "g":
                        bx, _ = _parse_translate(sub.attrib.get("transform"))
                        if bx > 0:
                            badge_left_x = bx if badge_left_x is None else min(badge_left_x, bx)

                # Check text overflow, title-badge collision & contrast inside card
                first_text = True
                for sub in elem:
                    if _strip_ns(sub.tag) == "text":
                        txt = "".join(sub.itertext()).strip()
                        if not txt:
                            continue
                        fs = _parse_float(sub.attrib.get("font-size"), 12.0)
                        tx_off = _parse_float(sub.attrib.get("x"))
                        anchor = sub.attrib.get("anchor") or sub.attrib.get("text-anchor", "start")
                        est_w = len(txt) * fs * 0.56
                        if anchor == "start" and (tx_off + est_w > rw - 4):
                            warnings.append(f"Potential text overflow in '{card_title}': '{txt}' (~{est_w:.0f}px) vs card width {rw:.0f}px")
                        elif anchor == "middle" and (est_w > rw - 4):
                            warnings.append(f"Potential centered text overflow in '{card_title}': '{txt}'")
                        if first_text and badge_left_x is not None and anchor == "start" and (tx_off + est_w > badge_left_x - 6):
                            warnings.append(
                                f"Potential title-badge overlap in '{card_title}': title reaches ~{tx_off + est_w:.0f}px vs badge at {badge_left_x:.0f}px"
                            )
                        first_text = False

                        fg = parse_color(sub.attrib.get("fill"), bg=fill_rgb)
                        if fg:
                            ratio = contrast_ratio(fg, fill_rgb)
                            contrast_checks += 1
                            min_ratio = 3.0 if fs >= 18.0 else 4.5
                            if ratio < min_ratio:
                                issues.append(
                                    f"WCAG contrast fail in '{card_title}' for '{txt}': {ratio:.2f}:1 < {min_ratio}:1"
                                )
                return  # Handled card children directly

        if tag == "text":
            txt = "".join(elem.itertext()).strip()
            if txt:
                fs = _parse_float(elem.attrib.get("font-size"), 12.0)
                fg = parse_color(elem.attrib.get("fill"), bg=local_bg)
                if fg:
                    ratio = contrast_ratio(fg, local_bg)
                    contrast_checks += 1
                    min_ratio = 3.0 if fs >= 18.0 else 4.5
                    if ratio < min_ratio:
                        issues.append(f"WCAG contrast fail for '{txt}': {ratio:.2f}:1 < {min_ratio}:1")

        # Update local_bg if this group is a zone/pill with a background rect
        next_bg = local_bg
        if tag == "g":
            for sub in elem:
                if _strip_ns(sub.tag) == "rect":
                    parsed = parse_color(sub.attrib.get("fill"), bg=local_bg)
                    if parsed:
                        next_bg = parsed
                    break

        for child in elem:
            walk(child, cur_x, cur_y, next_bg)

    walk(root, 0.0, 0.0, canvas_bg)

    # Pairwise card overlap check
    for i, (name_a, ax, ay, aw, ah) in enumerate(cards):
        for name_b, bx, by, bw, bh in cards[i + 1 :]:
            if (ax < bx + bw) and (ax + aw > bx) and (ay < by + bh) and (ay + ah > by):
                issues.append(f"Card overlap: '{name_a}' overlaps '{name_b}'")

    # Connector-through-card check
    for elem in root.iter():
        tag = _strip_ns(elem.tag)
        pts: List[Tuple[float, float]] = []
        if tag == "path" and elem.attrib.get("marker-end"):
            pts = _parse_path_points(elem.attrib.get("d", ""))
        elif tag == "line" and elem.attrib.get("stroke-width") == "3.5":
            pts = [
                (_parse_float(elem.attrib.get("x1")), _parse_float(elem.attrib.get("y1"))),
                (_parse_float(elem.attrib.get("x2")), _parse_float(elem.attrib.get("y2"))),
            ]
        if len(pts) >= 2:
            start_pt, end_pt = pts[0], pts[-1]
            for seg_idx in range(len(pts) - 1):
                p1, p2 = pts[seg_idx], pts[seg_idx + 1]
                for cname, rx, ry, rw, rh in cards:
                    # Skip cards that serve as source or target endpoint
                    if _point_in_rect(start_pt[0], start_pt[1], rx, ry, rw, rh, pad=4.0) or _point_in_rect(
                        end_pt[0], end_pt[1], rx, ry, rw, rh, pad=4.0
                    ):
                        continue
                    if rw > 8 and rh > 8 and _segment_intersects_rect(p1, p2, rx + 3, ry + 3, rw - 6, rh - 6):
                        warnings.append(f"Connector passes through non-endpoint card '{cname}'")

    status = "FAIL" if issues else ("WARN" if warnings else "PASS")
    return {
        "status": status,
        "file": str(path),
        "viewport": f"{int(vw)}x{int(vh)}",
        "cards_audited": len(cards),
        "contrast_checks": contrast_checks,
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit HTML+SVG architecture diagrams (Track B).")
    parser.add_argument("file", help="Path to .html or .svg architecture diagram.")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format.")
    args = parser.parse_args()

    report = audit_arch_svg(args.file)
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(
            f"verify_arch_svg: [{report['status']}] {Path(report['file']).name} | "
            f"cards={report.get('cards_audited', 0)}, contrast_checks={report.get('contrast_checks', 0)}"
        )
        for iss in report["issues"]:
            print(f"  [FAIL] {iss}")
        for warn in report["warnings"]:
            print(f"  [WARN] {warn}")
    return 1 if report["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
