"""
test_sciplotting.py - 全场景科研绘图自动化回归测试套件 (Test Suite)
"""

import os
import sys
import tempfile
import unittest

# 注入 scripts/python 路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYTHON_SCRIPTS_DIR = os.path.join(PROJECT_ROOT, "scripts", "python")
sys.path.insert(0, PYTHON_SCRIPTS_DIR)

from global_style import (
    load_palettes,
    get_palette,
    get_figsize,
    mm_to_inches,
    apply_journal_style,
    journal_style,
    setup_figure,
    load_tabular_data,
    save_figure,
    direct_label_lines,
    plot_paired_comparison,
    get_semantic_palette,
    auto_repel_labels,
    generate_latex_snippet,
)
from check_palette import audit_palette
from verify_render import audit_rendered_image
from compose_figure import build_demo_figure, build_hero_figure, build_panels_figure, FigureComposer
import plot_stats
import plot_benchmark
from plot_stats import generate_synthetic_data
from plot_omics import generate_synthetic_omics_data
from plot_survival import generate_synthetic_survival_data, compute_km_survival
from plot_forest import generate_synthetic_meta_data
from plot_benchmark import generate_benchmark_data


class TestGlobalStyle(unittest.TestCase):
    """测试全局样式与色板加载"""

    def test_palettes_json_exists_and_valid(self):
        palettes = load_palettes()
        self.assertIn("categorical", palettes)
        self.assertIn("sequential", palettes)
        self.assertIn("diverging", palettes)
        self.assertIn("fluorescence", palettes)
        self.assertIn("accent", palettes)

    def test_get_palette_retrieval(self):
        colors = get_palette("nature_main_5")
        self.assertEqual(len(colors), 5)
        self.assertEqual(colors[0], "#4E79A7")

        okabe = get_palette("okabe_ito_8")
        self.assertEqual(len(okabe), 8)

    def test_journal_dimensions(self):
        w, h = get_figsize("nature-single", aspect_ratio=0.75)
        expected_w = round(mm_to_inches(89.0), 2)
        self.assertEqual(w, expected_w)
        self.assertGreater(h, 0.0)

    def test_ai_conference_dimensions(self):
        w_neurips, _ = get_figsize("neurips-single")
        self.assertEqual(w_neurips, round(mm_to_inches(139.7), 2))

        w_icml, _ = get_figsize("icml-single")
        self.assertEqual(w_icml, round(mm_to_inches(82.55), 2))

        w_cvpr, _ = get_figsize("cvpr-double")
        self.assertEqual(w_cvpr, round(mm_to_inches(174.6), 2))

    def test_dual_track_typography(self):
        import matplotlib as mpl
        # AI 顶会默认衬线与 STIX 数学公式
        apply_journal_style("neurips-single")
        self.assertEqual(mpl.rcParams["font.family"][0], "serif")
        self.assertEqual(mpl.rcParams["mathtext.fontset"], "stix")

        # Nature 默认无衬线 Arial
        apply_journal_style("nature-single")
        self.assertEqual(mpl.rcParams["font.family"][0], "sans-serif")

    def test_semantic_palette_mapping(self):
        groups = ["Control_Vehicle", "Competitor_X", "Ours_Proposed"]
        mapping = get_semantic_palette(groups, proposed_names=["Ours_Proposed"], baseline_names=["Control_Vehicle"])
        self.assertEqual(mapping["Ours_Proposed"], "#E15759")  # 核心强调红
        self.assertEqual(mapping["Control_Vehicle"], "#8C8C8C")  # 中性基线灰
        self.assertNotIn(mapping["Competitor_X"], ["#E15759", "#8C8C8C"])

    def test_auto_repel_labels(self):
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        # 制造两个极度重叠的点
        texts = auto_repel_labels(ax, [1.0, 1.01], [5.0, 5.02], ["Model-A", "Model-B"])
        self.assertEqual(len(texts), 2)
        plt.close(fig)

    def test_latex_snippet_generation(self):
        snip = generate_latex_snippet("figures/fig1.pdf", "**Headline** *Context*", label="fig:test", is_double_column=False)
        self.assertIn(r"\begin{figure}[t]", snip)
        self.assertIn(r"\includegraphics[width=\linewidth]{figures/fig1.pdf}", snip)
        self.assertIn(r"\textbf{Headline} \textit{Context}", snip)
        self.assertIn(r"\label{fig:test}", snip)


class TestPaletteAuditor(unittest.TestCase):
    """测试色彩合规与色盲仿真诊断"""

    def test_nature_palette_compliance(self):
        colors = get_palette("nature_main_5")
        report = audit_palette(colors, "nature_main_5")
        self.assertTrue(report["overall_pass"])
        self.assertEqual(len(report["issues"]), 0)

    def test_okabe_ito_compliance(self):
        colors = get_palette("okabe_ito_8")
        report = audit_palette(colors, "okabe_ito_8")
        self.assertTrue(report["overall_pass"])
        self.assertEqual(len(report["issues"]), 0)

    def test_pure_red_green_rejection(self):
        bad_palette = ["#FF0000", "#00FF00"]
        report = audit_palette(bad_palette, "bad_rg")
        self.assertFalse(report["overall_pass"])
        self.assertGreater(len(report["issues"]), 0)

    def test_sequential_and_diverging_palette_audits(self):
        for name in ("viridis", "cividis", "RdBu", "PRGn"):
            with self.subTest(palette=name):
                rep = audit_palette(get_palette(name), name)
                self.assertTrue(rep["overall_pass"], f"Expected {name} to pass: {rep['issues']}")
        non_monotonic = ["#101010", "#FFFFFF", "#202020", "#E0E0E0"]
        bad_seq = audit_palette(non_monotonic, "bad_seq", kind="sequential")
        self.assertFalse(bad_seq["overall_pass"])


class TestPlotGenerators(unittest.TestCase):
    """测试各图表生成逻辑与合成数据集构造"""

    def test_stats_data_generation(self):
        df_bar = generate_synthetic_data("bar")
        self.assertFalse(df_bar.empty)
        self.assertIn("Group", df_bar.columns)
        self.assertIn("Value", df_bar.columns)

    def test_omics_data_generation(self):
        df_volcano = generate_synthetic_omics_data("volcano")
        self.assertFalse(df_volcano.empty)
        self.assertIn("log2FC", df_volcano.columns)

    def test_survival_math(self):
        df_surv = generate_synthetic_survival_data()
        self.assertFalse(df_surv.empty)
        times = df_surv["Time"].values
        events = df_surv["Status"].values
        ut, sp, ci_l, ci_u = compute_km_survival(times, events)
        self.assertEqual(sp[0], 1.0)
        self.assertTrue(all(0.0 <= p <= 1.0 for p in sp))

    def test_forest_data_generation(self):
        df_meta = generate_synthetic_meta_data()
        self.assertFalse(df_meta.empty)
        self.assertIn("HR", df_meta.columns)

    def test_benchmark_data_generation(self):
        df_pareto = generate_benchmark_data("pareto")
        self.assertFalse(df_pareto.empty)

    def test_paired_data_generation(self):
        df_paired = generate_synthetic_data("paired")
        self.assertFalse(df_paired.empty)
        self.assertIn("Subject", df_paired.columns)
        self.assertIn("Before", df_paired.columns)
        self.assertIn("After", df_paired.columns)
        self.assertEqual(len(df_paired), 12)

    def test_direct_labeling_and_paired_plots(self):
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        # 测试直接标注
        lines = ax.plot([1, 2, 3], [10, 20, 15], label="Model-A")
        direct_label_lines(ax, lines, ["Model-A"])
        # 测试配对连线
        plot_paired_comparison(ax, [10, 12, 14], [18, 20, 22])
        plt.close(fig)


class TestComposeAndVerify(unittest.TestCase):
    """测试多子图拼版与视觉质检"""

    def test_composer_and_qc(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_out = os.path.join(tmpdir, "test_fig.png")
            build_demo_figure(journal="nature-double", output_path=test_out)
            self.assertTrue(os.path.exists(test_out))

            qc_report = audit_rendered_image(test_out, journal_key="nature-double")
            self.assertIn(qc_report["status"], ["PASS", "WARN"])

    def test_caption_generation(self):
        composer = FigureComposer(journal="nature-double")
        caption = composer.generate_caption_draft(
            headline="Model achieves state-of-the-art sample efficiency",
            context="Evaluated on 10 benchmark datasets.",
            stats_def="Data represent mean +/- s.d. from n=6 runs; ***P < 0.001.",
            encodings="Solid lines indicate proposed model; dashed lines indicate baseline."
        )
        self.assertIn("**Fig. 1 | Model achieves", caption)
        self.assertIn("Data represent mean", caption)

    def test_composer_to_latex_snippet(self):
        composer = FigureComposer(journal="nature-double")
        snip = composer.to_latex_snippet(
            "figures/Fig1_hero.pdf",
            headline="Breakthrough scaling",
            context="Evaluated on 10 datasets.",
            stats_def="n=5 seeds.",
            encodings="Solid markers indicate ours.",
            label="fig:hero"
        )
        self.assertIn(r"\begin{figure*}[t]", snip)
        self.assertIn(r"\includegraphics[width=\textwidth]{figures/Fig1_hero.pdf}", snip)

    def test_hero_figure_construction(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_hero = os.path.join(tmpdir, "Fig1_hero.pdf")
            res = build_hero_figure(journal="nature-double", output_path=test_hero)
            self.assertTrue(os.path.exists(test_hero))
            self.assertIn("latex_snippet", res)
            self.assertIn(r"\begin{figure*}", res["latex_snippet"])


class TestUniversalPrimitivesAndSafety(unittest.TestCase):
    """测试 AI、AI4Science 与工程通用原语、统计诚实性与真·视觉闭环"""

    def test_journal_style_context_does_not_leak(self):
        import matplotlib as mpl
        mpl.rcParams["axes.spines.top"] = True
        with journal_style("neurips-single"):
            self.assertFalse(mpl.rcParams["axes.spines.top"])
            self.assertEqual(mpl.rcParams["mathtext.fontset"], "stix")
        self.assertTrue(mpl.rcParams["axes.spines.top"])

        fig, ax = setup_figure("icml-single", aspect_ratio=0.75)
        self.assertIsNotNone(ax)
        import matplotlib.pyplot as plt
        plt.close(fig)

    def test_load_tabular_data_strict_and_formats(self):
        import json as _json
        with self.assertRaises(FileNotFoundError):
            load_tabular_data("/nonexistent/path/missing.csv", lambda: generate_synthetic_data("bar"))

        with tempfile.TemporaryDirectory() as tmpdir:
            jsonl_path = os.path.join(tmpdir, "train.jsonl")
            with open(jsonl_path, "w", encoding="utf-8") as f:
                f.write(_json.dumps({"Step": 0, "Loss": 1.5, "Model": "Ours"}) + "\n")
                f.write(_json.dumps({"Step": 10, "Loss": 0.6, "Model": "Ours"}) + "\n")
            df = load_tabular_data(jsonl_path, lambda: generate_synthetic_data("bar"))
            self.assertEqual(len(df), 2)
            self.assertIn("Loss", df.columns)

    def test_verify_render_pdf_preview_and_warn(self):
        import matplotlib.pyplot as plt
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = os.path.join(tmpdir, "fig_no_preview.pdf")
            fig, ax = setup_figure("neurips-single")
            ax.plot([0, 1, 2], [1, 3, 2], color="#174EA6")
            save_figure(fig, pdf_path, preview_png=False)
            plt.close(fig)

            with mock.patch("verify_render.shutil.which", return_value=None):
                warn_report = audit_rendered_image(pdf_path, journal_key="neurips-single")
                self.assertEqual(warn_report["status"], "WARN")

            pdf_prev_path = os.path.join(tmpdir, "fig_with_preview.pdf")
            fig2, ax2 = setup_figure("neurips-single")
            ax2.plot([0, 1, 2], [1, 3, 2], color="#174EA6")
            prev_png = save_figure(fig2, pdf_prev_path, preview_png=True)
            plt.close(fig2)
            self.assertIsNotNone(prev_png)
            self.assertTrue(os.path.exists(prev_png))

            pass_report = audit_rendered_image(pdf_prev_path, journal_key="neurips-single")
            self.assertEqual(pass_report["status"], "PASS")
            self.assertEqual(pass_report["audited_preview"], prev_png)

    def test_plot_stats_small_n_guard_real_stats_and_roc(self):
        import matplotlib.pyplot as plt
        import pandas as pd

        df_small = pd.DataFrame({
            "Group": ["A", "A", "A", "B", "B", "B"],
            "Score": [1.0, 1.2, 1.1, 2.5, 2.7, 2.6],
        })
        fig, ax = setup_figure("nature-single")
        # Should degrade gracefully to dot plot without raising
        plot_stats.plot_box(df_small, get_palette("nature_main_5"), ax, "Score", "Group", run_stats=False)
        # No hardcoded significance brackets when run_stats=False
        self.assertEqual(len(ax.texts), 0)
        plt.close(fig)

        fig_stats, ax_stats = setup_figure("nature-single")
        plot_stats.plot_bar(df_small, get_palette("nature_main_5"), ax_stats, "Score", "Group", run_stats=True)
        self.assertGreaterEqual(len(ax_stats.texts), 1)
        plt.close(fig_stats)

        df_roc = generate_synthetic_data("roc")
        fig_roc, ax_roc = setup_figure("nature-single")
        plot_stats.plot_roc(df_roc, get_palette("nature_main_5"), ax_roc)
        self.assertIn("AUC", ax_roc.get_legend().get_texts()[0].get_text())
        plt.close(fig_roc)

    def test_plot_benchmark_real_r2_training_and_matrix(self):
        import matplotlib.pyplot as plt
        import pandas as pd

        # Non-ideal power-law data must NOT output hardcoded 0.994
        df_noisy = pd.DataFrame({"X": [1.0, 2.0, 4.0, 8.0, 16.0], "Y": [10.0, 9.5, 3.0, 6.0, 1.2]})
        fig_sc, ax_sc = setup_figure("icml-single")
        plot_benchmark.plot_scaling_laws(df_noisy, get_palette("nature_main_5"), ax_sc, slope_triangle=True)
        annotation_text = " ".join(t.get_text() for t in ax_sc.texts)
        self.assertNotIn("0.994", annotation_text)
        self.assertIn("slope =", annotation_text)
        plt.close(fig_sc)

        df_train = generate_benchmark_data("training")
        fig_tr, ax_tr = setup_figure("neurips-single")
        plot_benchmark.plot_training_curves(df_train, get_palette("nature_main_5"), ax_tr)
        self.assertGreaterEqual(len(ax_tr.collections), 3)
        plt.close(fig_tr)

        df_mat = generate_benchmark_data("matrix")
        fig_mat, ax_mat = setup_figure("icml-single")
        plot_benchmark.plot_matrix(df_mat, ax_mat, fig_mat)
        self.assertEqual(len(ax_mat.texts), 16)
        plt.close(fig_mat)

    def test_grouped_bar_err_modes_and_wandb_cols(self):
        import matplotlib.pyplot as plt
        import pandas as pd

        df_grouped = pd.DataFrame({
            "Benchmark": ["MMLU", "MMLU", "MMLU", "GSM8K", "GSM8K", "GSM8K"] * 2,
            "Score": [61.0, 62.0, 63.0, 52.0, 54.0, 53.0, 74.0, 75.0, 76.0, 71.0, 72.0, 73.0],
            "Model": ["Base"] * 6 + ["Ours"] * 6,
        })
        fig, ax = setup_figure("neurips-single")
        plot_stats.plot_bar(df_grouped, get_palette("nature_main_5"), ax, "Score", "Benchmark", err_type="ci95", hue_col="Model")
        self.assertIsNotNone(ax.get_legend())
        plt.close(fig)

        # W&B-style multi-column DataFrame with explicit col mapping + EMA smooth
        df_wb = pd.DataFrame({
            "wall_time": [1, 2, 3, 4, 1, 2, 3, 4],
            "step": [0, 100, 200, 300, 0, 100, 200, 300],
            "eval_loss": [2.4, 1.8, 1.4, 1.1, 2.4, 1.5, 0.9, 0.6],
            "run": ["base"] * 4 + ["ours"] * 4,
        })
        fig2, ax2 = setup_figure("neurips-single")
        plot_benchmark.plot_training_curves(df_wb, get_palette("nature_main_5"), ax2, smooth=0.8, x_col="step", y_col="eval_loss", group_col="run")
        self.assertGreaterEqual(len(ax2.lines), 4)
        plt.close(fig2)

        # Pareto with lower-is-better y_goal="min"
        df_p = pd.DataFrame({"Model": ["A", "B", "C"], "FLOPs": [10.0, 20.0, 30.0], "Loss": [2.5, 2.8, 1.9]})
        fig3, ax3 = setup_figure("icml-single")
        plot_benchmark.plot_pareto(df_p, get_palette("nature_main_5"), ax3, y_goal="min")
        step_lines = [ln for ln in ax3.lines if ln.get_linestyle() == "--"]
        self.assertEqual(len(step_lines[0].get_xdata()), 2)  # A (2.5) and C (1.9); B (2.8) dominated
        plt.close(fig3)

    def test_compose_panels_from_existing_files(self):
        import matplotlib.pyplot as plt

        with tempfile.TemporaryDirectory() as tmpdir:
            p1 = os.path.join(tmpdir, "p1.png")
            p2 = os.path.join(tmpdir, "p2.png")
            for idx, p in enumerate((p1, p2)):
                fig, ax = setup_figure("nature-single")
                ax.plot([0, 1, 2], [idx + 1, idx + 2, idx + 1.5], color="#174EA6")
                save_figure(fig, p)
                plt.close(fig)

            out_pdf = os.path.join(tmpdir, "master.pdf")
            res = build_panels_figure([p1, p2], journal="nature-double", output_path=out_pdf, layout="1x2", preview_png=True)
            self.assertTrue(os.path.exists(res["output"]))
            qc = audit_rendered_image(out_pdf, journal_key="nature-double")
            self.assertEqual(qc["status"], "PASS")

    def test_log_repel_and_math_safe_latex_snippet(self):
        import matplotlib.pyplot as plt

        fig, ax = setup_figure("icml-single")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(1e18, 1e24)
        ax.set_ylim(0.5, 5.0)
        texts = auto_repel_labels(ax, [1e19, 1.1e19, 1e22], [2.5, 2.52, 1.4], ["M1", "M2", "M3"])
        self.assertEqual(len(texts), 3)
        for t in texts:
            tx, ty = t.get_position()
            self.assertGreater(tx, 0.0)
            self.assertGreater(ty, 0.0)
        plt.close(fig)

        snip = generate_latex_snippet(
            "fig_1.pdf",
            r"**Headline_v1** with $\mathcal{L}_{\text{train}} = 0.5$ and 95% CI.",
            label="fig:math",
        )
        self.assertIn(r"Headline\_v1", snip)
        self.assertIn(r"95\%", snip)
        self.assertIn(r"$\mathcal{L}_{\text{train}} = 0.5$", snip)
        self.assertNotIn(r"\_{\text{train}}", snip)

    def test_radar_adaptive_scale_log_pareto_and_bootstrap_ci(self):
        import matplotlib.pyplot as plt
        import pandas as pd

        df_unit = pd.DataFrame({"Metric": ["A", "B", "C", "D"], "M1": [0.72, 0.81, 0.65, 0.78]})
        fig_u = plt.figure(figsize=(3.5, 3.5))
        plot_benchmark.plot_radar(df_unit, get_palette("nature_main_5"), fig_u, (3.5, 3.5))
        self.assertLessEqual(fig_u.axes[0].get_ylim()[1], 1.01)
        plt.close(fig_u)

        df_elo = pd.DataFrame({"Metric": ["A", "B", "C", "D"], "M1": [1120.0, 1340.0, 1280.0, 1450.0]})
        fig_e = plt.figure(figsize=(3.5, 3.5))
        plot_benchmark.plot_radar(df_elo, get_palette("nature_main_5"), fig_e, (3.5, 3.5))
        self.assertGreaterEqual(fig_e.axes[0].get_ylim()[1], 1450.0)
        plt.close(fig_e)

        df_p = generate_benchmark_data("pareto")
        fig_p, ax_p = setup_figure("neurips-single")
        plot_benchmark.plot_pareto(df_p, get_palette("nature_main_5"), ax_p, log_x=True)
        self.assertEqual(ax_p.get_xscale(), "log")
        plt.close(fig_p)

        df_tr = generate_benchmark_data("training")
        fig_t, ax_t = setup_figure("neurips-single")
        plot_benchmark.plot_training_curves(df_tr, get_palette("nature_main_5"), ax_t, smooth=0.8, err_type="bootstrap")
        self.assertGreaterEqual(len(ax_t.collections), 3)
        plt.close(fig_t)

        df_bar = generate_synthetic_data("bar")
        fig_b, ax_b = setup_figure("nature-single")
        plot_stats.plot_bar(df_bar, get_palette("nature_main_5"), ax_b, "Value", "Group", err_type="bootstrap")
        self.assertGreaterEqual(len(ax_b.patches), 4)
        plt.close(fig_b)

    def test_verify_render_effective_tight_patch_and_composer_label_alignment(self):
        import numpy as np
        from PIL import Image

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_png = os.path.join(tmpdir, "clipped.png")
            arr = np.full((600, 1000, 3), 255, dtype=np.uint8)
            arr[:, :8, :] = 10  # heavy dark strip on left border
            Image.fromarray(arr).save(bad_png)
            rep = audit_rendered_image(bad_png, journal_key="nature-single")
            self.assertEqual(rep["status"], "WARN")
            self.assertTrue(any("pad_inches" in c for c in rep["self_healing_code"]))

        composer = FigureComposer(journal="nature-double", nrows=2, ncols=2, aspect_ratio=0.72)
        composer.add_subplot(0, slice(0, 2), plot_func=lambda ax: ax.plot([0, 1], [0, 1]))
        composer.add_subplot(1, 0, plot_func=lambda ax: ax.plot([0, 1], [0, 1]))
        composer.add_subplot(1, 1, plot_func=lambda ax: ax.plot([0, 1], [0, 1]))
        composer.align_panel_labels()
        p0, p1 = composer.panels[0], composer.panels[1]
        pos0, pos1 = p0["ax"].get_position(), p1["ax"].get_position()
        x_fig0 = pos0.x0 + p0["text_obj"].get_position()[0] * pos0.width
        x_fig1 = pos1.x0 + p1["text_obj"].get_position()[0] * pos1.width
        self.assertAlmostEqual(x_fig0, x_fig1, places=5)
        import matplotlib.pyplot as plt
        plt.close(composer.fig)


if __name__ == "__main__":
    unittest.main()
