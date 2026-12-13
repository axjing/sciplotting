"""
sciplotting - Track B: Systems & AI Architecture Diagram Engine (HTML + Inline SVG)

Generates zero-dependency, self-contained HTML files with crisp inline SVG
and editorial DeepMind/Google Research design tokens. Supports raw .svg export,
built-in AI/ML system archetypes, and automated bounding-box geometry checks.
"""

import argparse
import html
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class ArchTheme:
    """Semantic design tokens for editorial system architecture diagrams."""

    name: str
    paper: str
    paper_subtle: str
    paper_card: str
    ink: str
    ink_muted: str
    ink_soft: str
    border: str
    border_strong: str
    accent: str
    accent_tint: str
    success: str
    success_tint: str
    warning: str
    warning_tint: str
    danger: str
    danger_tint: str
    font_sans: str = (
        "system-ui, -apple-system, 'Segoe UI', Roboto, 'Inter', 'Helvetica Neue', sans-serif"
    )
    font_mono: str = (
        "'JetBrains Mono', 'SFMono-Regular', ui-monospace, Consolas, monospace"
    )


LIGHT_THEME = ArchTheme(
    name="light",
    paper="#FFFFFF",
    paper_subtle="#F8F9FA",
    paper_card="#FFFFFF",
    ink="#111827",
    ink_muted="#374151",
    ink_soft="#525C6A",
    border="#E5E7EB",
    border_strong="#CBD5E1",
    accent="#174EA6",
    accent_tint="rgba(23, 78, 166, 0.06)",
    success="#137333",
    success_tint="rgba(19, 115, 51, 0.06)",
    warning="#92400E",
    warning_tint="rgba(146, 64, 14, 0.07)",
    danger="#B3261E",
    danger_tint="rgba(179, 38, 30, 0.06)",
)

DARK_THEME = ArchTheme(
    name="dark",
    paper="#0F172A",
    paper_subtle="#1E293B",
    paper_card="#162032",
    ink="#F8FAFC",
    ink_muted="#CBD5E1",
    ink_soft="#94A3B8",
    border="#334155",
    border_strong="#475569",
    accent="#60A5FA",
    accent_tint="rgba(96, 165, 250, 0.12)",
    success="#4ADE80",
    success_tint="rgba(74, 222, 128, 0.10)",
    warning="#FBBF24",
    warning_tint="rgba(251, 191, 36, 0.10)",
    danger="#F87171",
    danger_tint="rgba(248, 113, 113, 0.10)",
)


@dataclass(frozen=True)
class BoundingBox:
    """Axis-aligned bounding box for geometry overlap & bounds verification."""

    label: str
    x: float
    y: float
    w: float
    h: float


class ArchCanvas:
    """Declarative inline-SVG canvas with semantic tokens and geometry checks."""

    def __init__(
        self,
        width: int = 1120,
        height: int = 640,
        theme: Optional[ArchTheme] = None,
    ) -> None:
        self.width = width
        self.height = height
        self.theme = theme or LIGHT_THEME
        self._layers: Dict[str, List[str]] = {
            "zones": [],
            "edges": [],
            "nodes": [],
            "labels": [],
        }
        self._card_boxes: List[BoundingBox] = []
        self._zone_boxes: List[BoundingBox] = []
        self._nodes_by_id: Dict[str, BoundingBox] = {}

    def _status_style(self, status: str) -> Tuple[str, str, str, str, str]:
        """Return (fill, stroke, stroke_width, title_color, dasharray) for card status."""
        t = self.theme
        mapping = {
            "default": (t.paper_card, t.border, "1.2", t.ink, ""),
            "focal": (t.accent_tint, t.accent, "1.8", t.accent, ""),
            "added": (t.success_tint, t.success, "1.5", t.success, ""),
            "modified": (t.accent_tint, t.accent, "1.5", t.accent, ""),
            "warning": (t.warning_tint, t.warning, "1.5", t.warning, ""),
            "removed": (t.danger_tint, t.danger, "1.2", t.danger, "4,3"),
        }
        return mapping.get(status, mapping["default"])

    def add_header(
        self, title: str, subtitle: Optional[str] = None, tag: Optional[str] = None
    ) -> None:
        """Render top-left editorial diagram title, optional subtitle, and eyebrow tag."""
        t = self.theme
        y_cursor = 34
        if tag:
            self._layers["labels"].append(
                f'<text x="36" y="{y_cursor}" font-family="{t.font_mono}" font-size="10" '
                f'font-weight="600" letter-spacing="1.2" fill="{t.accent}">'
                f"{html.escape(tag.upper())}</text>"
            )
            y_cursor += 22
        self._layers["labels"].append(
            f'<text x="36" y="{y_cursor}" font-family="{t.font_sans}" font-size="19" '
            f'font-weight="600" fill="{t.ink}">{html.escape(title)}</text>'
        )
        if subtitle:
            self._layers["labels"].append(
                f'<text x="36" y="{y_cursor + 20}" font-family="{t.font_sans}" font-size="12" '
                f'fill="{t.ink_soft}">{html.escape(subtitle)}</text>'
            )

    def add_zone(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        dashed: bool = True,
        tone: str = "neutral",
    ) -> None:
        """Draw a containment zone / cluster frame."""
        t = self.theme
        fill = t.paper_subtle
        stroke = t.accent if tone == "focal" else t.border_strong
        label_color = t.accent if tone == "focal" else t.ink_soft
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        self._zone_boxes.append(BoundingBox(label, x, y, w, h))
        self._layers["zones"].append(
            f'<g class="arch-zone">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"{dash}/>'
            f'<text x="{x + 14}" y="{y + 20}" font-family="{t.font_mono}" font-size="10" '
            f'font-weight="600" letter-spacing="0.8" fill="{label_color}">'
            f"{html.escape(label.upper())}</text>"
            f"</g>"
        )

    def add_card(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        subtitle: Optional[str] = None,
        badge: Optional[str] = None,
        meta_footer: Optional[str] = None,
        status: str = "default",
        node_id: Optional[str] = None,
        auto_width: bool = False,
    ) -> str:
        """Draw a clean component card, register its bounding box, and return its node ID."""
        t = self.theme
        if auto_width:
            title_w = len(title) * 13.0 * 0.58 + 28.0
            badge_w = (max(44, len(badge) * 7 + 14) + 18.0) if badge else 0.0
            sub_w = (len(subtitle) * 10.5 * 0.58 + 28.0) if subtitle else 0.0
            foot_w = (len(meta_footer) * 9.5 * 0.58 + 28.0) if meta_footer else 0.0
            req_w = max(w, title_w + badge_w, sub_w, foot_w)
            w = float(math.ceil(req_w / 8.0) * 8)

        fill, stroke, sw, title_color, dash = self._status_style(status)
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        box = BoundingBox(title, x, y, w, h)
        self._card_boxes.append(box)
        key = node_id or title
        self._nodes_by_id[key] = box

        parts = [
            f'<g class="arch-node" transform="translate({x}, {y})">',
            f'<rect width="{w}" height="{h}" rx="6" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>',
            f'<text x="14" y="25" font-family="{t.font_sans}" font-size="13" '
            f'font-weight="600" fill="{title_color}">{html.escape(title)}</text>',
        ]
        if subtitle:
            parts.append(
                f'<text x="14" y="44" font-family="{t.font_mono}" font-size="10.5" '
                f'fill="{t.ink_muted}">{html.escape(subtitle)}</text>'
            )
        if meta_footer:
            parts.append(
                f'<text x="14" y="{h - 12}" font-family="{t.font_mono}" font-size="9.5" '
                f'fill="{t.ink_soft}">{html.escape(meta_footer)}</text>'
            )
        if badge:
            bw = max(44, len(badge) * 7 + 14)
            bx = w - bw - 10
            badge_color = title_color if status != "default" else t.ink_muted
            parts.append(
                f'<g transform="translate({bx}, 11)">'
                f'<rect width="{bw}" height="18" rx="3" fill="{t.paper}" '
                f'stroke="{t.border}" stroke-width="1"/>'
                f'<text x="{bw / 2}" y="12.5" font-family="{t.font_mono}" font-size="9" '
                f'font-weight="600" fill="{badge_color}" text-anchor="middle">'
                f"{html.escape(badge)}</text></g>"
            )
        parts.append("</g>")
        self._layers["nodes"].append("\n".join(parts))
        return key

    def add_row(
        self,
        cards: List[Dict],
        x_start: float = 48.0,
        y: float = 160.0,
        card_w: float = 200.0,
        card_h: float = 84.0,
        gap: float = 48.0,
    ) -> List[str]:
        """Declaratively place a horizontal row of cards without manual coordinate math."""
        ids: List[str] = []
        cx = x_start
        for spec in cards:
            w = float(spec.get("w", card_w))
            h = float(spec.get("h", card_h))
            nid = self.add_card(
                cx,
                y,
                w,
                h,
                title=spec["title"],
                subtitle=spec.get("subtitle"),
                badge=spec.get("badge"),
                meta_footer=spec.get("meta_footer"),
                status=spec.get("status", "default"),
                node_id=spec.get("id"),
            )
            ids.append(nid)
            cx += w + gap
        return ids

    def add_column(
        self,
        cards: List[Dict],
        x: float = 48.0,
        y_start: float = 140.0,
        card_w: float = 220.0,
        card_h: float = 78.0,
        gap: float = 36.0,
    ) -> List[str]:
        """Declaratively place a vertical column of cards without manual coordinate math."""
        ids: List[str] = []
        cy = y_start
        for spec in cards:
            w = float(spec.get("w", card_w))
            h = float(spec.get("h", card_h))
            nid = self.add_card(
                x,
                cy,
                w,
                h,
                title=spec["title"],
                subtitle=spec.get("subtitle"),
                badge=spec.get("badge"),
                meta_footer=spec.get("meta_footer"),
                status=spec.get("status", "default"),
                node_id=spec.get("id"),
            )
            ids.append(nid)
            cy += h + gap
        return ids

    @staticmethod
    def _seg_hits_box(p1: Tuple[float, float], p2: Tuple[float, float], box: BoundingBox) -> bool:
        min_x, max_x = min(p1[0], p2[0]), max(p1[0], p2[0])
        min_y, max_y = min(p1[1], p2[1]), max(p1[1], p2[1])
        return (max_x > box.x + 2.0) and (min_x < box.x + box.w - 2.0) and (max_y > box.y + 2.0) and (min_y < box.y + box.h - 2.0)

    def connect(
        self,
        src_id: str,
        dst_id: str,
        label: Optional[str] = None,
        style: str = "solid",
        is_focal: bool = False,
    ) -> None:
        """Declaratively connect two registered cards with auto-selected ports, orthogonal routing, and obstacle detour."""
        if src_id not in self._nodes_by_id or dst_id not in self._nodes_by_id:
            raise KeyError(f"Unknown node ID in connect({src_id!r}, {dst_id!r})")
        a = self._nodes_by_id[src_id]
        b = self._nodes_by_id[dst_id]
        acx, acy = a.x + a.w / 2.0, a.y + a.h / 2.0
        bcx, bcy = b.x + b.w / 2.0, b.y + b.h / 2.0
        dx, dy = bcx - acx, bcy - acy

        if abs(dx) >= abs(dy):
            if dx >= 0:
                x1, y1 = a.x + a.w, acy
                x2, y2 = b.x, bcy
            else:
                x1, y1 = a.x, acy
                x2, y2 = b.x + b.w, bcy
            points = [((x1 + x2) / 2.0, y1), ((x1 + x2) / 2.0, y2)] if abs(y1 - y2) > 4.0 else None
        else:
            if dy >= 0:
                x1, y1 = acx, a.y + a.h
                x2, y2 = bcx, b.y
            else:
                x1, y1 = acx, a.y
                x2, y2 = bcx, b.y + b.h
            points = [(x1, (y1 + y2) / 2.0), (x2, (y1 + y2) / 2.0)] if abs(x1 - x2) > 4.0 else None

        # Detour cleanly around intermediate non-endpoint cards if a direct/L-path crosses them
        pts_full = [(x1, y1)] + (points or []) + [(x2, y2)]
        obstacles = [
            box for box in self._card_boxes
            if box is not a and box is not b
            and any(self._seg_hits_box(pts_full[k], pts_full[k + 1], box) for k in range(len(pts_full) - 1))
        ]
        if obstacles:
            if abs(dx) >= abs(dy):
                min_top = min([a.y, b.y] + [o.y for o in obstacles])
                max_bot = max([a.y + a.h, b.y + b.h] + [o.y + o.h for o in obstacles])
                if min_top - 26.0 >= 96.0:
                    detour_y = min_top - 24.0
                    x1, y1 = acx, a.y
                    x2, y2 = bcx, b.y
                else:
                    detour_y = max_bot + 24.0
                    x1, y1 = acx, a.y + a.h
                    x2, y2 = bcx, b.y + b.h
                points = [(x1, detour_y), (x2, detour_y)]
            else:
                max_right = max([a.x + a.w, b.x + b.w] + [o.x + o.w for o in obstacles])
                detour_x = max_right + 28.0
                x1, y1 = a.x + a.w, acy
                x2, y2 = b.x + b.w, bcy
                points = [(detour_x, y1), (detour_x, y2)]

        self.add_arrow(x1, y1, x2, y2, label=label, style=style, is_focal=is_focal, points=points)

    def add_junction(
        self, cx: float, cy: float, symbol: str = "+", is_focal: bool = False
    ) -> None:
        """Draw a small residual/combinator junction circle."""
        t = self.theme
        stroke = t.accent if is_focal else t.border_strong
        fill = t.accent_tint if is_focal else t.paper
        text_color = t.accent if is_focal else t.ink
        self._layers["nodes"].append(
            f'<g class="arch-junction">'
            f'<circle cx="{cx}" cy="{cy}" r="11" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
            f'<text x="{cx}" y="{cy + 4}" font-family="{t.font_mono}" font-size="13" '
            f'font-weight="600" fill="{text_color}" text-anchor="middle">{html.escape(symbol)}</text>'
            f"</g>"
        )

    def add_bus(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        label: Optional[str] = None,
        is_focal: bool = True,
    ) -> None:
        """Draw a high-bandwidth interconnect bus bar (e.g., NVSwitch, ICI, Event Bus)."""
        t = self.theme
        color = t.accent if is_focal else t.ink_muted
        self._layers["edges"].append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>'
        )
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self._add_edge_pill(mx, my, label, color)

    def add_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        label: Optional[str] = None,
        style: str = "solid",
        is_focal: bool = False,
        points: Optional[List[Tuple[float, float]]] = None,
        label_pos: Optional[Tuple[float, float]] = None,
    ) -> None:
        """Draw a directed connector (straight or orthogonal polyline) with optional pill label."""
        t = self.theme
        color = t.accent if is_focal else t.ink_muted
        marker = "url(#arrow-accent)" if is_focal else "url(#arrow-muted)"
        dash = ' stroke-dasharray="5,4"' if style == "dashed" else ""
        sw = "1.8" if is_focal else "1.3"

        if points:
            pts = [(x1, y1)] + points + [(x2, y2)]
            d = f"M {pts[0][0]} {pts[0][1]} " + " ".join(
                f"L {px} {py}" for px, py in pts[1:]
            )
            mid_idx = len(pts) // 2
            mx = (pts[mid_idx - 1][0] + pts[mid_idx][0]) / 2
            my = (pts[mid_idx - 1][1] + pts[mid_idx][1]) / 2
        else:
            d = f"M {x1} {y1} L {x2} {y2}"
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2

        self._layers["edges"].append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"'
            f'{dash} marker-end="{marker}"/>'
        )
        if label:
            lx, ly = label_pos if label_pos else (mx, my)
            self._add_edge_pill(lx, ly, label, color)

    def _add_edge_pill(self, x: float, y: float, text: str, color: str) -> None:
        """Render a crisp pill background behind an edge label so lines never strike through text."""
        t = self.theme
        pw = max(36, len(text) * 6.2 + 12)
        ph = 16
        self._layers["labels"].append(
            f'<g transform="translate({x - pw / 2}, {y - ph / 2})">'
            f'<rect width="{pw}" height="{ph}" rx="3" fill="{t.paper}" '
            f'stroke="{t.border}" stroke-width="0.8"/>'
            f'<text x="{pw / 2}" y="11" font-family="{t.font_mono}" font-size="9" '
            f'font-weight="500" fill="{color}" text-anchor="middle">'
            f"{html.escape(text)}</text></g>"
        )

    def add_footer_note(self, text: str) -> None:
        """Render a concise engineering ledger or note along the bottom edge."""
        t = self.theme
        self._layers["labels"].append(
            f'<text x="36" y="{self.height - 18}" font-family="{t.font_mono}" '
            f'font-size="10" fill="{t.ink_soft}">{html.escape(text)}</text>'
        )

    def auto_fit(self, pad_x: float = 40.0, pad_y: float = 44.0) -> None:
        """Expand canvas viewport (8px grid snapped) so all cards and zones fit with clean margins."""
        boxes = self._card_boxes + self._zone_boxes
        if not boxes:
            return
        max_x = max(b.x + b.w for b in boxes) + pad_x
        max_y = max(b.y + b.h for b in boxes) + pad_y
        self.width = max(self.width, int(math.ceil(max_x / 8.0) * 8))
        self.height = max(self.height, int(math.ceil(max_y / 8.0) * 8))

    def check_geometry(self) -> List[str]:
        """Audit all registered cards for viewport overflow or mutual overlaps."""
        issues: List[str] = []
        for box in self._card_boxes:
            if box.x < 0 or box.y < 0 or (box.x + box.w) > self.width or (box.y + box.h) > self.height:
                issues.append(
                    f"Out of bounds: '{box.label}' ({box.x}, {box.y}, {box.w}x{box.h}) "
                    f"exceeds {self.width}x{self.height}"
                )
        for i, a in enumerate(self._card_boxes):
            for b in self._card_boxes[i + 1 :]:
                overlap_x = (a.x < b.x + b.w) and (a.x + a.w > b.x)
                overlap_y = (a.y < b.y + b.h) and (a.y + a.h > b.y)
                if overlap_x and overlap_y:
                    issues.append(f"Card overlap: '{a.label}' overlaps '{b.label}'")
        return issues

    def to_svg(self) -> str:
        """Return standalone, valid XML SVG string."""
        t = self.theme
        body = "\n".join(
            self._layers["zones"]
            + self._layers["edges"]
            + self._layers["nodes"]
            + self._layers["labels"]
        )
        return (
            f'<svg id="sciplotting-arch-svg" xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}">\n'
            f"  <defs>\n"
            f'    <marker id="arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
            f'      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{t.ink_muted}"/>\n'
            f"    </marker>\n"
            f'    <marker id="arrow-accent" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
            f'      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="{t.accent}"/>\n'
            f"    </marker>\n"
            f"  </defs>\n"
            f'  <rect width="{self.width}" height="{self.height}" fill="{t.paper}"/>\n'
            f"{body}\n"
            f"</svg>"
        )

    def to_html(self, title: str = "Architecture Diagram") -> str:
        """Return self-contained HTML document with inline SVG and copy/download toolbar."""
        t = self.theme
        svg = self.to_svg()
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} — sciplotting</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 32px 24px;
      background: {t.paper_subtle};
      color: {t.ink};
      font-family: {t.font_sans};
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
    }}
    .canvas-shell {{
      position: relative;
      background: {t.paper};
      border: 1px solid {t.border};
      border-radius: 10px;
      box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04);
      padding: 16px;
      max-width: 100%;
      overflow-x: auto;
    }}
    .toolbar {{
      display: flex;
      justify-content: flex-end;
      gap: 8px;
      margin-bottom: 10px;
    }}
    .btn {{
      font-family: {t.font_mono};
      font-size: 11px;
      font-weight: 500;
      padding: 5px 11px;
      border-radius: 5px;
      border: 1px solid {t.border_strong};
      background: {t.paper};
      color: {t.ink_muted};
      cursor: pointer;
      transition: background 0.15s, color 0.15s;
    }}
    .btn:hover {{
      background: {t.paper_subtle};
      color: {t.ink};
    }}
    svg {{
      display: block;
      max-width: 100%;
      height: auto;
    }}
  </style>
</head>
<body>
  <div class="canvas-shell">
    <div class="toolbar">
      <button class="btn" id="copy-btn" onclick="copySvg()">Copy SVG</button>
      <button class="btn" onclick="downloadSvg()">Download .svg</button>
    </div>
    {svg}
  </div>
  <script>
    function copySvg() {{
      const svgEl = document.getElementById('sciplotting-arch-svg');
      navigator.clipboard.writeText(svgEl.outerHTML).then(() => {{
        const btn = document.getElementById('copy-btn');
        btn.textContent = 'Copied!';
        setTimeout(() => btn.textContent = 'Copy SVG', 1600);
      }});
    }}
    function downloadSvg() {{
      const svgEl = document.getElementById('sciplotting-arch-svg');
      const blob = new Blob([svgEl.outerHTML], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = '{html.escape(title.lower().replace(" ", "_"))}.svg';
      a.click();
      URL.revokeObjectURL(url);
    }}
  </script>
</body>
</html>
"""


def build_moe_serving(theme: ArchTheme) -> ArchCanvas:
    """Preset 1: Disaggregated Prefill-Decode MoE Inference Serving."""
    c = ArchCanvas(1120, 560, theme)
    c.add_header(
        "Disaggregated MoE Inference Serving Pipeline",
        "Prefill-Decode separation with PagedAttention KV transfer over RDMA",
        tag="INFRASTRUCTURE · SERVING RFC",
    )
    c.add_zone(36, 115, 220, 360, "Ingress & Scheduling")
    c.add_card(54, 155, 184, 78, "API Gateway", "gRPC / SSE Stream", badge="TLS")
    c.add_card(54, 275, 184, 86, "Continuous Batcher", "Iteration-level queue", meta_footer="SLA: TTFT < 120ms")

    c.add_zone(296, 115, 450, 360, "Disaggregated Compute Pools", tone="focal")
    c.add_card(316, 155, 190, 92, "Prefill Pool", "Compute-bound · FP8", badge="TP=8", meta_footer="16x H100 Nodes", status="focal")
    c.add_card(536, 155, 190, 92, "Decode Pool", "Memory-bw bound", badge="EP=16", meta_footer="AllToAll Dispatch")
    c.add_card(316, 315, 410, 96, "Paged KV Cache Pool", "16-token physical blocks · Zero fragmentation", badge="HBM3+DRAM", meta_footer="Prefix Caching Hit Rate: 68%")

    c.add_zone(786, 115, 294, 360, "MoE Expert Fabric")
    c.add_card(806, 155, 254, 78, "Top-2 Gate Router", "Load-balanced capacity", badge="k=2/64")
    c.add_card(806, 268, 254, 78, "Routed Experts (0..63)", "Grouped GEMM kernels", status="focal")
    c.add_card(806, 378, 254, 72, "Shared Expert", "Always-active residual")

    c.add_arrow(146, 233, 146, 275, "prompt")
    c.add_arrow(238, 200, 316, 200, "batch", is_focal=True)
    c.add_arrow(506, 200, 536, 200, "RDMA KV", is_focal=True)
    c.add_arrow(411, 247, 411, 315, "write blocks", style="dashed")
    c.add_arrow(631, 315, 631, 247, "read blocks", style="dashed")
    c.add_arrow(726, 195, 806, 195, "[B*S, D]")
    c.add_arrow(933, 233, 933, 268, "AllToAll", is_focal=True)
    c.add_footer_note("Design Goal: Eliminate prefill interference on decode TPOT (< 18 ms/tok) via RDMA KV handoff.")
    return c


def build_transformer_block(theme: ArchTheme) -> ArchCanvas:
    """Preset 2: Modern LLM Block (RMSNorm + MLA + MoE) Tensor Flow."""
    c = ArchCanvas(1040, 580, theme)
    c.add_header(
        "Decoder Block Tensor Dataflow (MLA + MoE)",
        "Pre-Norm residual topology with Multi-Head Latent Attention & sparse FFN",
        tag="MODEL ARCHITECTURE · TENSOR FLOW",
    )
    c.add_zone(80, 120, 880, 380, "Transformer Layer l = 1..L")
    c.add_card(110, 250, 140, 74, "Input Hidden", "[B, S, D]", badge="BF16")
    c.add_card(290, 250, 140, 74, "RMSNorm", "eps = 1e-6")
    c.add_card(470, 165, 200, 88, "Latent Attention", "Low-rank KV c_KV", badge="MLA", meta_footer="KV Cache: -93% Mem", status="focal")
    c.add_junction(715, 287, "+", is_focal=True)
    c.add_card(770, 250, 165, 74, "Sparse MoE", "Top-k Experts", status="focal")

    c.add_arrow(250, 287, 290, 287)
    c.add_arrow(430, 287, 470, 209, "[B, S, D]", points=[(448, 287), (448, 209)])
    c.add_arrow(670, 209, 715, 276, "O_proj", points=[(715, 209)], is_focal=True)
    c.add_arrow(180, 324, 715, 298, "Residual", style="dashed", points=[(180, 410), (715, 410)], label_pos=(450, 410))
    c.add_arrow(726, 287, 770, 287)
    c.add_footer_note("Note: Latent KV compression reduces per-token cache footprint from 2*n_heads*d_head to d_c + d_R.")
    return c


def build_3d_parallel(theme: ArchTheme) -> ArchCanvas:
    """Preset 3: 3D Parallelism Cluster Topology (DP + TP + PP)."""
    c = ArchCanvas(1100, 560, theme)
    c.add_header(
        "3D Parallelism Cluster Topology (DP=2, PP=2, TP=4)",
        "Hierarchical interconnect mapping: Intra-node NVLink vs Inter-node InfiniBand",
        tag="DISTRIBUTED TRAINING · CLUSTER",
    )
    c.add_zone(36, 115, 490, 360, "Pipeline Stage 0 (Layers 1..32)")
    c.add_card(60, 160, 200, 74, "Node 0 · GPU 0..3", "TP Group 0", badge="DP=0", status="focal")
    c.add_card(295, 160, 200, 74, "Node 1 · GPU 0..3", "TP Group 1", badge="DP=1")
    c.add_bus(60, 275, 495, 275, "NVSwitch 900 GB/s · TP AllReduce", is_focal=True)
    c.add_card(60, 320, 435, 76, "ZeRO-1 Optimizer Shards", "AdamW states partitioned across DP=2", meta_footer="HBM Budget: 62.4 / 80 GB")

    c.add_zone(574, 115, 490, 360, "Pipeline Stage 1 (Layers 33..64)")
    c.add_card(598, 160, 200, 74, "Node 2 · GPU 0..3", "TP Group 2", badge="DP=0")
    c.add_card(833, 160, 200, 74, "Node 3 · GPU 0..3", "TP Group 3", badge="DP=1")
    c.add_bus(598, 275, 1033, 275, "NVSwitch 900 GB/s · TP AllReduce", is_focal=False)
    c.add_card(598, 320, 435, 76, "LM Head & Cross-Entropy", "Vocab-parallel loss reduction")

    c.add_arrow(495, 197, 598, 197, "PP P2P (IB)", is_focal=True)
    c.add_arrow(495, 358, 598, 358, "DP AllReduce", style="dashed")
    c.add_footer_note("1F1B interleaved schedule minimizes pipeline bubble overhead to < 8%.")
    return c


def build_agent_loop(theme: ArchTheme) -> ArchCanvas:
    """Preset 4: Autonomous Coding/Research Agent Orchestration Loop."""
    c = ArchCanvas(1080, 560, theme)
    c.add_header(
        "Autonomous Research Agent Execution Loop",
        "Policy reasoning, schema-gated tool dispatch, and isolated sandbox verification",
        tag="AGENTIC SYSTEMS · ORCHESTRATION",
    )
    c.add_zone(40, 120, 310, 340, "Control Plane")
    c.add_card(64, 165, 262, 88, "Policy LLM & Planner", "Context window + Scratchpad", badge="Reason", status="focal")
    c.add_card(64, 305, 262, 88, "Memory & Skill Registry", "SKILL.md + Vector Retrieval", meta_footer="Top-k relevant context")

    c.add_zone(400, 120, 260, 340, "Governance & Gate")
    c.add_card(424, 165, 212, 88, "Schema & Safety Gate", "Arg validation + Policy check", badge="Guard")
    c.add_card(424, 305, 212, 88, "Termination Evaluator", "Goal Check / Max Steps", badge="QC")

    c.add_zone(710, 120, 330, 340, "Isolated Sandbox (Untrusted)", dashed=True)
    c.add_card(734, 165, 282, 76, "Workspace File & Git Tools", "read / edit / grep")
    c.add_card(734, 265, 282, 76, "Subprocess / Test Runner", "pytest / unittest / build", status="added")
    c.add_card(734, 365, 282, 70, "External Search / Web", "Read-only grounded fetch")

    c.add_arrow(326, 209, 424, 209, "tool_call", is_focal=True)
    c.add_arrow(636, 209, 734, 203, "exec")
    c.add_arrow(734, 303, 636, 349, "stdout/exit", style="dashed")
    c.add_arrow(424, 349, 195, 253, "Observation", points=[(365, 349), (365, 280), (195, 280)], is_focal=True)
    c.add_footer_note("Trust Boundary: Sandbox stdout is sanitized before re-entering Policy Context.")
    return c


def build_data_flywheel(theme: ArchTheme) -> ArchCanvas:
    """Preset 5: Pretraining & Synthetic Data Curation Flywheel."""
    c = ArchCanvas(1120, 520, theme)
    c.add_header(
        "Data Curation & Verifiable RL Alignment Flywheel",
        "Multi-stage funnel with synthetic hard-example regeneration loop",
        tag="DATA PIPELINE · POST-TRAINING",
    )
    c.add_card(48, 175, 200, 92, "1. Raw Corpus", "Web + Code + Papers", badge="15T Tok")
    c.add_card(310, 175, 200, 92, "2. MinHash Dedup", "Exact + Fuzzy LSH", badge="-38%")
    c.add_card(572, 175, 200, 92, "3. Quality Classifier", "Reward / Rubric Filter", badge="Top 20%", status="focal")
    c.add_card(834, 175, 230, 92, "4. Policy Checkpoint", "SFT + Verifiable RL", badge="Eval", status="added")

    c.add_card(440, 345, 280, 84, "Synthetic Data Generator", "Failure-mode targeted augmentation", badge="Loop", status="focal")

    c.add_arrow(248, 221, 310, 221, "ingest")
    c.add_arrow(510, 221, 572, 221, "9.3T")
    c.add_arrow(772, 221, 834, 221, "1.8T", is_focal=True)
    c.add_arrow(949, 267, 720, 387, "Hard Failures", points=[(949, 387)], is_focal=True)
    c.add_arrow(440, 387, 410, 267, "Verified Samples", points=[(410, 387)], style="dashed")
    c.add_footer_note("Flywheel Principle: Only verifier-checked synthetic traces re-enter stage 3.")
    return c


def build_rfc_delta(theme: ArchTheme) -> ArchCanvas:
    """Preset 6: System RFC Architecture Delta (Before vs After Migration)."""
    c = ArchCanvas(1120, 560, theme)
    c.add_header(
        "RFC-042: Feature Store Architecture Migration",
        "Replacing synchronous DB joins with event-driven Redis + Parquet offline store",
        tag="ARCHITECTURE DELTA · BEFORE VS AFTER",
    )
    c.add_zone(36, 120, 490, 340, "BEFORE (Current State)")
    c.add_card(64, 170, 180, 74, "Serving API", "Python FastAPI")
    c.add_card(300, 170, 196, 74, "Monolith Postgres", "High read contention", badge="SPOF", status="removed")
    c.add_card(180, 315, 210, 74, "Cron ETL Batch", "24h stale features", status="removed")
    c.add_arrow(244, 207, 300, 207, "SQL JOIN (120ms)")
    c.add_arrow(285, 315, 398, 244, "nightly", style="dashed")

    c.add_zone(584, 120, 496, 340, "AFTER (Proposed RFC)", tone="focal")
    c.add_card(612, 170, 170, 74, "Serving API", "Async gRPC", status="modified")
    c.add_card(842, 170, 210, 74, "Redis Online Store", "P99 < 4ms lookup", badge="+NEW", status="added")
    c.add_card(612, 315, 190, 74, "Kafka Event Stream", "Real-time CDC", badge="+NEW", status="added")
    c.add_card(852, 315, 200, 74, "Iceberg / Parquet", "Point-in-time training", badge="+NEW", status="added")
    c.add_arrow(782, 207, 842, 207, "MGET (3.5ms)", is_focal=True)
    c.add_arrow(707, 315, 947, 244, "Flink Sink", points=[(947, 315)], is_focal=True)
    c.add_arrow(802, 352, 852, 352, "append")

    c.add_footer_note("Changes Ledger: P99 Latency 120ms -> 3.5ms | Feature Freshness 24h -> <2s | Training-Serving Skew eliminated.")
    return c


def _snap8(val: float) -> float:
    return float(math.ceil(val / 8.0) * 8)


def _estimate_card_width(node: Dict, min_w: float = 176.0) -> float:
    title = str(node.get("title", "Node"))
    subtitle = node.get("subtitle") or ""
    badge = node.get("badge") or ""
    meta_footer = node.get("meta_footer") or ""
    title_w = len(title) * 13.0 * 0.58 + 28.0
    badge_w = (max(44, len(badge) * 7 + 14) + 18.0) if badge else 0.0
    sub_w = (len(subtitle) * 10.5 * 0.58 + 28.0) if subtitle else 0.0
    foot_w = (len(meta_footer) * 9.5 * 0.58 + 28.0) if meta_footer else 0.0
    return _snap8(max(min_w, title_w + badge_w, sub_w, foot_w))


def build_from_spec(spec: Dict, theme: Optional[ArchTheme] = None) -> ArchCanvas:
    """
    Build a DeepMind-clean HTML+SVG diagram from a declarative JSON spec without manual pixel math.
    Supports `columns`, `rows`, or flat `nodes` + `edges`, snapped onto an 8px layout grid.
    """
    t = theme or LIGHT_THEME
    c = ArchCanvas(width=720, height=360, theme=t)
    has_header = bool(spec.get("title") or spec.get("subtitle") or spec.get("tag"))
    if has_header:
        c.add_header(
            spec.get("title", "System Architecture"),
            subtitle=spec.get("subtitle"),
            tag=spec.get("tag"),
        )

    top_y = 112.0 if spec.get("tag") else (96.0 if has_header else 40.0)
    card_h_default = 80.0
    gap_x = float(spec.get("gap_x", 56.0))
    gap_y = float(spec.get("gap_y", 32.0))

    columns = spec.get("columns")
    rows = spec.get("rows")
    if not columns and not rows:
        flat_nodes = spec.get("nodes", [])
        direction = str(spec.get("direction", "LR")).upper()
        if direction in ("TD", "TB"):
            rows = [{"nodes": [n]} for n in flat_nodes]
        else:
            # Chunk flat nodes into clean rows of at most 4 cards
            chunk_size = 4
            rows = [{"nodes": flat_nodes[i : i + chunk_size]} for i in range(0, len(flat_nodes), chunk_size)]

    if columns:
        cur_x = 40.0
        for col in columns:
            nodes = col.get("nodes", [])
            if not nodes:
                continue
            zone_label = col.get("zone")
            col_w = max(_estimate_card_width(n) for n in nodes)
            inner_pad_x = 24.0 if zone_label else 0.0
            inner_pad_top = 40.0 if zone_label else 0.0
            inner_pad_bot = 24.0 if zone_label else 0.0

            card_heights = [float(n.get("h", card_h_default)) for n in nodes]
            total_cards_h = sum(card_heights) + gap_y * max(0, len(nodes) - 1)
            if zone_label:
                c.add_zone(
                    cur_x,
                    top_y,
                    col_w + inner_pad_x * 2,
                    inner_pad_top + total_cards_h + inner_pad_bot,
                    zone_label,
                    dashed=col.get("dashed", True),
                    tone=col.get("tone", "neutral"),
                )

            cur_y = top_y + inner_pad_top
            for node, ch in zip(nodes, card_heights):
                c.add_card(
                    cur_x + inner_pad_x,
                    cur_y,
                    col_w,
                    ch,
                    title=node["title"],
                    subtitle=node.get("subtitle"),
                    badge=node.get("badge"),
                    meta_footer=node.get("meta_footer"),
                    status=node.get("status", "default"),
                    node_id=node.get("id"),
                )
                cur_y += ch + gap_y
            cur_x += col_w + inner_pad_x * 2 + gap_x
    elif rows:
        cur_y = top_y
        for row in rows:
            nodes = row.get("nodes", [])
            if not nodes:
                continue
            zone_label = row.get("zone")
            inner_pad_x = 24.0 if zone_label else 0.0
            inner_pad_top = 40.0 if zone_label else 0.0
            inner_pad_bot = 24.0 if zone_label else 0.0
            row_h = max(float(n.get("h", card_h_default)) for n in nodes)
            widths = [_estimate_card_width(n) for n in nodes]
            total_w = sum(widths) + gap_x * max(0, len(nodes) - 1)

            if zone_label:
                c.add_zone(
                    40.0,
                    cur_y,
                    total_w + inner_pad_x * 2,
                    inner_pad_top + row_h + inner_pad_bot,
                    zone_label,
                    dashed=row.get("dashed", True),
                    tone=row.get("tone", "neutral"),
                )

            cur_x = 40.0 + inner_pad_x
            card_y = cur_y + inner_pad_top
            for node, cw in zip(nodes, widths):
                c.add_card(
                    cur_x,
                    card_y,
                    cw,
                    row_h,
                    title=node["title"],
                    subtitle=node.get("subtitle"),
                    badge=node.get("badge"),
                    meta_footer=node.get("meta_footer"),
                    status=node.get("status", "default"),
                    node_id=node.get("id"),
                )
                cur_x += cw + gap_x
            cur_y += inner_pad_top + row_h + inner_pad_bot + gap_y

    for edge in spec.get("edges", []):
        src = edge.get("from") or edge.get("src")
        dst = edge.get("to") or edge.get("dst")
        if src and dst:
            c.connect(
                src,
                dst,
                label=edge.get("label"),
                style=edge.get("style", "solid"),
                is_focal=bool(edge.get("focal", False)),
            )

    c.auto_fit(pad_x=40.0, pad_y=48.0 if spec.get("footer") else 40.0)
    if spec.get("footer"):
        c.add_footer_note(str(spec["footer"]))
    return c


def _clean_mmd_token(tok: str) -> Tuple[str, Optional[str], Optional[str]]:
    """Parse Mermaid node token like `A[Title<br/>Sub]`, `A(Label)`, `A{Label}`, or bare `A`."""
    tok = tok.strip().rstrip(";")
    m = re.match(r'^([A-Za-z0-9_.-]+)\s*(?:\[\s*"?([^"\]]+)"?\s*\]|\(\s*"?([^")]+)"?\s*\)|\{\s*"?([^"}]+)"?\s*\})$', tok)
    if m:
        nid = m.group(1)
        raw_lbl = next((g for g in m.groups()[1:] if g is not None), nid).strip()
        parts = [p.strip() for p in re.split(r"<br\s*/?>|\\n", raw_lbl) if p.strip()]
        title = parts[0] if parts else nid
        subtitle = " · ".join(parts[1:]) if len(parts) > 1 else None
        return nid, title, subtitle
    nid = re.sub(r"[^A-Za-z0-9_.-]", "", tok)
    return nid or tok, None, None


def parse_mermaid_flowchart(mmd_text: str) -> Dict:
    """
    Lightweight zero-dependency parser converting Mermaid flowchart (LR/TD) into a Track B spec dict.
    Handles style/classDef skipping, `subgraph id ["Title"]` aliases, `<br/>` subtitles, and chained edges.
    """
    direction = "LR"
    nodes_map: Dict[str, Dict] = {}
    edges: List[Dict] = []
    zones: Dict[str, List[str]] = {}
    active_zone: Optional[str] = None

    def ensure_node(nid: str, title: Optional[str] = None, subtitle: Optional[str] = None) -> None:
        if nid not in nodes_map:
            node = {"id": nid, "title": title or nid}
            if subtitle:
                node["subtitle"] = subtitle
            nodes_map[nid] = node
        else:
            if title and nodes_map[nid]["title"] == nid:
                nodes_map[nid]["title"] = title
            if subtitle and "subtitle" not in nodes_map[nid]:
                nodes_map[nid]["subtitle"] = subtitle
        if active_zone:
            zones.setdefault(active_zone, [])
            if nid not in zones[active_zone]:
                zones[active_zone].append(nid)

    arrow_pat = re.compile(
        r'\s*(-->|==>|-\.->|--\s*([^->|]+?)\s*-->|==\s*([^=>|]+?)\s*==>)\s*(?:\|([^|]+)\|\s*)?'
    )

    for raw_line in mmd_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("%%"):
            continue
        if re.match(r'^(?:style|classDef|class|linkStyle|click)\b', line, re.IGNORECASE):
            continue
        dir_m = re.match(r'^(?:flowchart|graph)\s+(LR|RL|TD|TB)\b', line, re.IGNORECASE)
        if dir_m:
            d = dir_m.group(1).upper()
            direction = "TD" if d in ("TD", "TB") else "LR"
            continue
        sub_m = re.match(r'^subgraph\s+(.+)$', line, re.IGNORECASE)
        if sub_m:
            raw_sub = sub_m.group(1).strip()
            alias_m = re.match(r'^[A-Za-z0-9_.-]+\s*\[\s*"?([^"\]]+)"?\s*\]$', raw_sub)
            active_zone = alias_m.group(1).strip() if alias_m else raw_sub.strip('"')
            zones.setdefault(active_zone, [])
            continue
        if line.lower() == "end":
            active_zone = None
            continue

        matches = list(arrow_pat.finditer(line))
        if matches:
            segments: List[str] = []
            last_idx = 0
            for m in matches:
                segments.append(line[last_idx : m.start()])
                last_idx = m.end()
            segments.append(line[last_idx:])

            for idx, m in enumerate(matches):
                src_id, src_title, src_sub = _clean_mmd_token(segments[idx])
                dst_id, dst_title, dst_sub = _clean_mmd_token(segments[idx + 1])
                ensure_node(src_id, src_title, src_sub)
                ensure_node(dst_id, dst_title, dst_sub)
                arrow_tok, inline_lbl, focal_lbl, pipe_lbl = m.groups()
                lbl = (pipe_lbl or inline_lbl or focal_lbl or "").strip() or None
                is_dashed = "-.->" in arrow_tok
                is_focal = "==" in arrow_tok
                edges.append(
                    {
                        "from": src_id,
                        "to": dst_id,
                        "label": lbl,
                        "style": "dashed" if is_dashed else "solid",
                        "focal": is_focal,
                    }
                )
            continue

        nid, title, sub = _clean_mmd_token(line)
        if nid:
            ensure_node(nid, title, sub)

    spec: Dict = {"title": "Architecture Flow", "direction": direction, "edges": edges}
    if zones:
        grouped_ids = set()
        cols = []
        for z_name, nids in zones.items():
            grouped_ids.update(nids)
            cols.append({"zone": z_name, "nodes": [nodes_map[nid] for nid in nids if nid in nodes_map]})
        ungrouped = [n for nid, n in nodes_map.items() if nid not in grouped_ids]
        if ungrouped:
            cols.append({"nodes": ungrouped})
        spec["columns"] = cols
    else:
        spec["nodes"] = list(nodes_map.values())
    return spec


def _export_pdf_from_svg(svg_str: str, pdf_path: Path) -> None:
    """Convert inline SVG to vector PDF using available local tools (cairosvg / rsvg-convert / inkscape)."""
    try:
        import cairosvg  # type: ignore

        cairosvg.svg2pdf(bytestring=svg_str.encode("utf-8"), write_to=str(pdf_path))
        return
    except ImportError:
        pass

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_svg = Path(tmpdir) / "diagram.svg"
        tmp_svg.write_text(svg_str, encoding="utf-8")

        rsvg = shutil.which("rsvg-convert")
        if rsvg:
            subprocess.run([rsvg, "-f", "pdf", "-o", str(pdf_path), str(tmp_svg)], check=True)
            return

        inkscape = shutil.which("inkscape")
        if inkscape:
            subprocess.run([inkscape, str(tmp_svg), "--export-type=pdf", f"--export-filename={pdf_path}"], check=True)
            return

    raise RuntimeError(
        "PDF export from SVG requires `cairosvg` (`pip install cairosvg`), `rsvg-convert`, or `inkscape`. "
        "Export to `.html` or `.svg` instead (zero dependencies)."
    )


PRESETS = {
    "moe-serving": build_moe_serving,
    "transformer-block": build_transformer_block,
    "3d-parallel": build_3d_parallel,
    "agent-loop": build_agent_loop,
    "data-flywheel": build_data_flywheel,
    "rfc-delta": build_rfc_delta,
}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate self-contained HTML+SVG architecture diagrams (Track B)."
    )
    parser.add_argument(
        "--type",
        choices=list(PRESETS.keys()),
        default="moe-serving",
        help="Built-in AI/Systems architecture preset.",
    )
    parser.add_argument(
        "--spec",
        type=str,
        default=None,
        help="Path to declarative JSON architecture spec file.",
    )
    parser.add_argument(
        "--mermaid",
        type=str,
        default=None,
        help="Path to Mermaid flowchart (.mmd) to redraw as DeepMind-clean HTML+SVG.",
    )
    parser.add_argument(
        "--theme",
        choices=["light", "dark"],
        default="light",
        help="Color theme (default: light).",
    )
    parser.add_argument(
        "--output",
        default="arch_diagram.html",
        help="Output path (.html, .svg, or .pdf with cairosvg/rsvg-convert/inkscape).",
    )
    args = parser.parse_args()

    theme = LIGHT_THEME if args.theme == "light" else DARK_THEME
    if args.spec:
        spec_path = Path(args.spec)
        if not spec_path.exists():
            raise FileNotFoundError(f"Spec file not found: {args.spec}")
        spec_data = json.loads(spec_path.read_text(encoding="utf-8-sig"))
        canvas = build_from_spec(spec_data, theme=theme)
        source_label = f"spec={spec_path.name}"
        page_title = spec_data.get("title", "Architecture Diagram")
    elif args.mermaid:
        mmd_path = Path(args.mermaid)
        if not mmd_path.exists():
            raise FileNotFoundError(f"Mermaid file not found: {args.mermaid}")
        spec_data = parse_mermaid_flowchart(mmd_path.read_text(encoding="utf-8-sig"))
        canvas = build_from_spec(spec_data, theme=theme)
        source_label = f"mermaid={mmd_path.name}"
        page_title = spec_data.get("title", "Mermaid Redraw")
    else:
        canvas = PRESETS[args.type](theme)
        source_label = f"preset={args.type}"
        page_title = f"sciplotting - {args.type}"

    issues = canvas.check_geometry()
    if issues:
        for issue in issues:
            print(f"[WARN] Geometry check: {issue}", file=sys.stderr)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ext = out_path.suffix.lower()
    if ext == ".svg":
        out_path.write_text(canvas.to_svg(), encoding="utf-8")
    elif ext == ".pdf":
        _export_pdf_from_svg(canvas.to_svg(), out_path)
    else:
        out_path.write_text(canvas.to_html(title=page_title), encoding="utf-8")

    print(f"[OK] Generated architecture diagram: {out_path} ({source_label}, theme={args.theme})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
