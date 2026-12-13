"""Automated tests for Track B HTML+SVG architecture engine, doctor, and plugin manifests."""

import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_PY = REPO_ROOT / "scripts" / "python"
if str(SCRIPTS_PY) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_PY))

import doctor  # noqa: E402
import generate_arch_svg as arch  # noqa: E402
import verify_arch_svg as vas  # noqa: E402
import verify_render as vr  # noqa: E402


class TestArchSvgEngine(unittest.TestCase):
    def test_all_presets_geometry_and_valid_xml(self):
        for preset_name, builder in arch.PRESETS.items():
            for theme_name, theme in [("light", arch.LIGHT_THEME), ("dark", arch.DARK_THEME)]:
                with self.subTest(preset=preset_name, theme=theme_name):
                    canvas = builder(theme)
                    issues = canvas.check_geometry()
                    self.assertEqual(
                        issues,
                        [],
                        f"Geometry issues in {preset_name} ({theme_name}): {issues}",
                    )
                    svg_str = canvas.to_svg()
                    root = ET.fromstring(svg_str)
                    self.assertTrue(root.tag.endswith("svg"))

                    html_str = canvas.to_html(title=preset_name)
                    self.assertIn("<svg", html_str)
                    self.assertIn("copySvg()", html_str)
                    self.assertNotIn("<script src=", html_str)

    def test_geometry_checker_detects_overlap_and_overflow(self):
        c = arch.ArchCanvas(400, 300)
        c.add_card(20, 20, 150, 80, "Node A")
        c.add_card(100, 50, 150, 80, "Node B")
        c.add_card(350, 20, 100, 60, "Node Out")
        issues = c.check_geometry()
        self.assertTrue(any("Card overlap" in i for i in issues))
        self.assertTrue(any("Out of bounds" in i for i in issues))

    def test_cli_outputs_html_and_svg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            html_out = Path(tmpdir) / "arch.html"
            svg_out = Path(tmpdir) / "arch.svg"
            for out, args in [
                (html_out, ["prog", "--type", "rfc-delta", "--output", str(html_out)]),
                (svg_out, ["prog", "--type", "3d-parallel", "--theme", "dark", "--output", str(svg_out)]),
            ]:
                old_argv = sys.argv
                try:
                    sys.argv = args
                    rc = arch.main()
                    self.assertEqual(rc, 0)
                finally:
                    sys.argv = old_argv
                self.assertTrue(out.exists())
                self.assertGreater(out.stat().st_size, 500)

    def test_declarative_row_column_connect_and_svg_audit(self):
        c = arch.ArchCanvas(960, 480)
        c.add_header("Declarative Pipeline", "Auto-laid out with connect()")
        row_ids = c.add_row(
            [
                {"id": "ingest", "title": "Ingest", "subtitle": "gRPC"},
                {"id": "router", "title": "Router", "subtitle": "Top-k", "status": "focal"},
                {"id": "store", "title": "KV Store", "subtitle": "HBM3"},
            ],
            x_start=60,
            y=150,
            card_w=200,
            card_h=80,
            gap=80,
        )
        c.add_column(
            [{"id": "metrics", "title": "Metrics", "subtitle": "Prometheus"}],
            x=340,
            y_start=310,
            card_w=200,
            card_h=78,
        )
        c.connect(row_ids[0], row_ids[1], label="tokens", is_focal=True)
        c.connect(row_ids[1], row_ids[2], label="blocks")
        c.connect("router", "metrics", label="stats", style="dashed")

        with tempfile.TemporaryDirectory() as tmpdir:
            html_path = Path(tmpdir) / "decl.html"
            html_path.write_text(c.to_html("Declarative"), encoding="utf-8")
            report = vas.audit_arch_svg(str(html_path))
            self.assertEqual(report["status"], "PASS", f"Unexpected issues/warnings: {report}")
            self.assertGreaterEqual(report["contrast_checks"], 4)

            # Verify verify_render.py delegates HTML/SVG to verify_arch_svg
            vr_report = vr.audit_rendered_image(str(html_path))
            self.assertEqual(vr_report["status"], "PASS")
            self.assertEqual(vr_report["journal_preset"], "Track-B-Arch-SVG")

    def test_verify_arch_svg_catches_wcag_and_overflow(self):
        bad_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200" viewBox="0 0 400 200">'
            '<rect width="400" height="200" fill="#FFFFFF"/>'
            '<g class="arch-node" transform="translate(20, 20)">'
            '<rect width="100" height="60" fill="#FFFFFF" stroke="#E5E7EB"/>'
            '<text x="14" y="25" font-size="13" fill="#EEEEEE">ExtremelyLongCardTitleThatOverflows</text>'
            "</g></svg>"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = Path(tmpdir) / "bad.svg"
            svg_path.write_text(bad_svg, encoding="utf-8")
            report = vas.audit_arch_svg(str(svg_path))
            self.assertEqual(report["status"], "FAIL")
            self.assertTrue(any("WCAG contrast fail" in i for i in report["issues"]))
            self.assertTrue(any("Text overflow" in w or "Potential text overflow" in w for w in report["warnings"]))

    def test_all_presets_pass_verify_arch_svg(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            for preset_name, builder in arch.PRESETS.items():
                for theme_name, theme in [("light", arch.LIGHT_THEME), ("dark", arch.DARK_THEME)]:
                    with self.subTest(preset=preset_name, theme=theme_name):
                        canvas = builder(theme)
                        out = Path(tmpdir) / f"{preset_name}_{theme_name}.html"
                        out.write_text(canvas.to_html(preset_name), encoding="utf-8")
                        report = vas.audit_arch_svg(str(out))
                        self.assertEqual(
                            report["issues"],
                            [],
                            f"WCAG/geometry issues in {preset_name} ({theme_name}): {report['issues']}",
                        )


class TestDoctorAndManifests(unittest.TestCase):
    def test_doctor_diagnostics(self):
        report = doctor.run_diagnostics()
        self.assertEqual(report["track_b_arch_svg"], "ready")
        self.assertIn(report["status"], {"PASS", "WARN"})
        self.assertIsInstance(report["python_packages"], list)
        tool_names = {b["name"] for b in report["optional_toolchains"]}
        self.assertNotIn("Rscript", tool_names)
        self.assertIn("pdftoppm", tool_names)

    def test_build_from_spec_and_mermaid_redraw(self):
        spec = {
            "title": "AI4Science & Engineering Pipeline",
            "subtitle": "Domain-agnostic method diagram",
            "tag": "METHOD · OVERVIEW",
            "columns": [
                {"zone": "Domain Input", "nodes": [{"id": "in", "title": "Raw Observation", "subtitle": "[B, C, H, W]"}]},
                {"zone": "AI Core", "tone": "focal", "nodes": [{"id": "enc", "title": "Foundation Backbone", "badge": "Focal", "status": "focal"}]},
                {"zone": "Feedback", "nodes": [{"id": "out", "title": "Verified Action", "status": "added"}]},
            ],
            "edges": [
                {"from": "in", "to": "enc", "label": "tokenize", "focal": True},
                {"from": "enc", "to": "out", "label": "decode"},
            ],
            "footer": "Zero manual coordinates; 8px grid snapped.",
        }
        canvas = arch.build_from_spec(spec)
        self.assertEqual(canvas.check_geometry(), [])

        mmd = """
        flowchart LR
          subgraph Data
            A[Observation]
          end
          subgraph Model
            B[Solver Core]
          end
          A -->|embed| B
          B -.->|feedback| A
        """
        mmd_spec = arch.parse_mermaid_flowchart(mmd)
        mmd_canvas = arch.build_from_spec(mmd_spec)
        self.assertEqual(mmd_canvas.check_geometry(), [])

        with tempfile.TemporaryDirectory() as tmpdir:
            out_html = Path(tmpdir) / "spec.html"
            out_html.write_text(canvas.to_html("Spec"), encoding="utf-8")
            rep = vas.audit_arch_svg(str(out_html))
            self.assertEqual(rep["status"], "PASS", f"Unexpected issues: {rep}")

    def test_verify_arch_svg_detects_title_badge_overlap(self):
        c = arch.ArchCanvas(400, 220)
        c.add_card(24, 24, 150, 76, "Very Long Component Title", badge="BadgeText")
        with tempfile.TemporaryDirectory() as tmpdir:
            out_svg = Path(tmpdir) / "collide.svg"
            out_svg.write_text(c.to_svg(), encoding="utf-8")
            rep = vas.audit_arch_svg(str(out_svg))
            self.assertTrue(any("title-badge overlap" in w for w in rep["warnings"]))

    def test_parse_mermaid_handles_styles_aliases_and_chains(self):
        mmd = """
        flowchart LR
          subgraph Stage1 ["Stage 1: Data"]
            A["Raw Input<br/>100k rows"] --> B[Clean] -.-> C[Train]
          end
          style A fill:#F8F9FA,stroke:#4E79A7
          classDef hidden display:none;
        """
        spec = arch.parse_mermaid_flowchart(mmd)
        node_ids = [n["id"] for col in spec["columns"] for n in col["nodes"]]
        self.assertEqual(node_ids, ["A", "B", "C"])
        self.assertEqual(spec["columns"][0]["zone"], "Stage 1: Data")
        self.assertEqual(spec["columns"][0]["nodes"][0]["subtitle"], "100k rows")
        self.assertEqual(len(spec["edges"]), 2)

        canvas = arch.build_from_spec(spec)
        self.assertEqual(canvas.check_geometry(), [])

    def test_connect_detours_around_middle_card(self):
        c = arch.ArchCanvas(860, 360)
        c.add_header("Skip Connection Test", "Detours around intermediate node")
        c.add_row(
            [
                {"id": "A", "title": "Encoder"},
                {"id": "B", "title": "Bottleneck"},
                {"id": "C", "title": "Decoder"},
            ],
            x_start=48,
            y=160,
            card_w=190,
            card_h=80,
            gap=70,
        )
        c.connect("A", "B", label="h1")
        c.connect("B", "C", label="h2")
        c.connect("A", "C", label="residual", style="dashed", is_focal=True)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_html = Path(tmpdir) / "detour.html"
            out_html.write_text(c.to_html("Detour"), encoding="utf-8")
            rep = vas.audit_arch_svg(str(out_html))
            self.assertEqual(rep["status"], "PASS", f"Unexpected detour warnings/issues: {rep}")

    def test_plugin_manifests_valid_json(self):
        manifest_paths = [
            REPO_ROOT / ".claude-plugin" / "plugin.json",
            REPO_ROOT / ".claude-plugin" / "marketplace.json",
            REPO_ROOT / ".codex-plugin" / "plugin.json",
        ]
        for path in manifest_paths:
            with self.subTest(manifest=str(path)):
                self.assertTrue(path.exists(), f"Missing manifest: {path}")
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(data["name"], "sciplotting")


if __name__ == "__main__":
    unittest.main()
