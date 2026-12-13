# sciplotting: Publication-Ready Plotting & Architecture Agent Skill for AI, AI4Science & Engineering (v3.1.0)

[English](README.md) | [中文说明](README_zh.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Open_Standard-8A2BE2)](https://agentskills.io/home)
[![Python](https://img.shields.io/badge/Python-3.9+-informational)](https://www.python.org/)

A domain-agnostic scientific plotting and editorial architecture diagram toolkit built for **AI, AI4Science & Engineering** (NeurIPS, ICML, ICLR, CVPR, IEEE TPAMI, Nature, Science, Cell, PNAS, The Lancet, NEJM). Strictly adheres to the [Agent Skills Open Standard](https://agentskills.io/home) and works seamlessly across Claude Code, OpenAI Codex, Cursor, Goose, VS Code, Antigravity, and 70+ AI coding assistants.

---

## ✨ Key Features (v3.1 AI, AI4Science & Engineering Upgrade)

- 📐 **1:1 Physical Sizing & The No-Scaling Principle**: Millimeter/inch-accurate layouts matching NeurIPS (`5.5 in`), ICML (`3.25 in` / `6.75 in`), CVPR (`3.25 in` / `6.875 in`), Nature (`89 mm` / `180 mm`), Science, and Cell. Importing in LaTeX via `\includegraphics[width=\linewidth]` preserves exact 1:1 golden-ratio font metrics.
- 🧠 **3 Universal $O(1)$ Primitives Instead of Industry Bloat**:
  - **Quantitative & ML Evaluation**: Multi-seed `training` curves, `pareto` frontiers (with auto-repel labels), universal log-log `scaling` power laws & numerical convergence orders (`--slope-triangle`), confusion/ablation `matrix`, `radar`, `roc` discrimination curves, and statistical comparisons (`bar`, `box`, `violin`, `paired`, `line`, `scatter`).
  - **Method & System Architecture (Track B)**: Zero-dependency self-contained **HTML + Inline SVG** engine with declarative `--spec arch.json` auto-layout (8px grid), `--mermaid` flowchart redrawing, and 6 built-in AI/systems presets.
  - **Multi-Panel Composition & Self-Healing QC**: Unified `GridSpec` composer (`compose_figure.py`), 4-part self-contained captions + LaTeX snippets, and closed-loop visual auditing (`verify_render.py`, `verify_arch_svg.py`, `check_palette.py`).
- 📊 **Zero-Fake-Stats Guarantee**: All hypothesis tests (`--stats`), Pearson $P$-values, and log-log $R^2$ values are computed strictly from real data; missing `--data` paths raise `FileNotFoundError` rather than silently falling back to synthetic demo data; $n < 5$ box/violin calls automatically downgrade to dot plots with mean bars.
- 👁️ **Zero-Blindspot Visual QC (`--preview` + `verify_render.py`)**: Export companion `_preview.png` alongside vector `.pdf` outputs so `verify_render.py` performs real pixel-level clipping, blank-canvas, and contrast inspection (or auto-rasterizes via `pdftoppm` when available).
- 🖋️ **Dual-Track Typography & Simple Python API**: `with journal_style("neurips-single"):` and `setup_figure(...)` provide non-polluting 1-line styling supporting both Serif + STIX (AI conferences) and Sans-Serif Arial/Helvetica (biomedical/general journals) with TrueType embedding (`pdf.fonttype = 42`).
- 🎨 **Colorblind & Grayscale Auditing (`check_palette.py`)**: Brettel-Vienot LMS cone-space simulations (Deuteranopia, Protanopia, Tritanopia) and CIE $\Delta E$ conflict checks.

---

## 📦 One-Click Installation

### Prerequisites
- **Node.js ≥ 22.20** (for running the `skills` CLI)
- **Python ≥ 3.9** (with `pip install matplotlib numpy pandas scipy pillow` for running plotting scripts)

### Install via `skills` CLI
```bash
# Global install across detected Coding Agents
npx skills add axjing/sciplotting -g --all

# Windows (if symlinks are restricted)
npx skills add axjing/sciplotting -g --all --copy

# Install to specific agents
npx skills add axjing/sciplotting -g -a claude-code codex cursor

# Local install from source
git clone https://github.com/axjing/sciplotting.git
cd sciplotting
npx skills add . -g --all
```

---

## 🚀 Quickstart & Examples

### 1. Multi-Seed AI Training Curves & Confusion/Ablation Matrix
```bash
# Multi-seed mean +/- SD curves with EMA smoothing + Tufte direct labeling + preview + LaTeX snippet
python scripts/python/plot_benchmark.py \
  --type training --smooth 0.85 --journal neurips-single --preview --latex --output Fig_train.pdf

# Confusion / similarity / ablation heatmap with contrast-aware cell annotations
python scripts/python/plot_benchmark.py \
  --type matrix --journal icml-single --preview --output Fig_matrix.pdf
```

### 2. Universal Log-Log Power Laws (AI Scaling Laws & Numerical Convergence Orders)
```bash
# Compute real R^2, minor log ticks (10^k), and optional slope triangle O(h^p)
python scripts/python/plot_benchmark.py \
  --type scaling --slope-triangle \
  --xlabel "Mesh Size h" --ylabel "L2 Error" \
  --journal icml-single --preview --output Fig_scaling.pdf
```

### 3. Pareto Frontier & Universal Statistical Comparisons
```bash
# Pareto frontier with automatic label repulsion
python scripts/python/plot_benchmark.py --type pareto --journal neurips-single --preview --output Fig_pareto.pdf

# Quantitative comparison (supports --err sd/sem/ci95, --hue-col grouped bars, and --stats)
python scripts/python/plot_stats.py --type bar --err sd --stats --journal nature-single --preview --output Fig_bar.pdf

# Multi-model ROC / AUC discrimination curves
python scripts/python/plot_stats.py --type roc --journal nature-single --preview --output Fig_roc.pdf
```

### 4. Multi-Panel Master Figure Composition (Existing Panels, Demo & Hero Teaser)
```bash
python scripts/python/compose_figure.py --panels Fig_a.png Fig_b.png --layout 1x2 --journal nature-double --preview --output Fig1_master.pdf
python scripts/python/compose_figure.py --journal nature-double --preview --output Fig1_master_composite.pdf
python scripts/python/compose_figure.py --hero --journal nature-double --preview --output Fig1_hero.pdf
```

### 5. Declarative Method & System Architecture Diagrams (Track B: HTML + Inline SVG)
```bash
# Declarative JSON spec (8px grid auto-layout + auto_fit, zero manual coordinates)
python scripts/python/generate_arch_svg.py --spec arch.json --output arch_custom.html

# Redraw a Mermaid flowchart into DeepMind-clean HTML + SVG
python scripts/python/generate_arch_svg.py --mermaid flow.mmd --output arch_redraw.html

# Built-in presets: moe-serving, transformer-block, 3d-parallel, agent-loop, data-flywheel, rfc-delta
python scripts/python/generate_arch_svg.py --type moe-serving --output arch_moe.html
```

### 6. Visual QC, Colorblind Auditing & Diagnostics
```bash
# Pixel-level clipping & contrast audit (uses companion _preview.png or pdftoppm for PDFs)
python scripts/python/verify_render.py Fig_train.pdf --journal neurips-single

# Track B SVG geometry, title-badge collision, and WCAG contrast audit
python scripts/python/verify_arch_svg.py arch_moe.html

# CVD simulation & Delta E audit
python scripts/python/check_palette.py --palette nature_main_5 --format markdown

# Read-only environment readiness check
python scripts/python/doctor.py
```

### 7. Optional Domain Add-ons (Clinical & Omics)
```bash
python scripts/python/plot_survival.py --journal nature-single --preview --output Fig_survival.pdf
python scripts/python/plot_forest.py --journal nature-single --preview --output Fig_forest.pdf
python scripts/python/plot_omics.py --type volcano --journal nature-single --preview --output Fig_volcano.pdf
```

---

## 📁 Repository Structure

```
sciplotting/
├── SKILL.md                    # [Main Entry] 3-primitive routing & 4-phase workflow for AI, AI4Science & Engineering
├── README.md                   # [English] Documentation & quickstart
├── README_zh.md                # [Chinese] Documentation & quickstart
├── .claude-plugin/             # Claude Code marketplace & plugin manifests
├── .codex-plugin/              # OpenAI Codex plugin manifest
├── commands/                   # Slash commands (/sci-arch, /sci-doctor)
├── assets/
│   └── palettes.json           # Structured palettes: categorical / sequential / diverging / fluorescence
├── references/
│   ├── journal_specs.md        # Publisher physical specs (mm/in, DPI, font hierarchies)
│   ├── figure_types.md         # Statistical decision tree & figure best practices
│   ├── diagram_specs.md        # 3-layer visual hierarchy & schematic grammar
│   ├── architecture_specs.md   # Track B: DeepMind-clean HTML+SVG design tokens (#174EA6 accent)
│   ├── arch_types/             # 6 AI & systems architecture archetypes
│   ├── compliance_checklist.md # Pre-submission compliance checklist
│   └── palette_guide.md        # Palette selection & CVD formulas
├── scripts/
│   ├── python/
│   │   ├── global_style.py     # Global style engine, journal_style() context, safe load_tabular_data()
│   │   ├── compose_figure.py   # Multi-panel GridSpec composer + 4-part caption + LaTeX handoff
│   │   ├── plot_benchmark.py   # AI/ML & scaling primitives (training, pareto, scaling, matrix, radar)
│   │   ├── plot_stats.py       # Universal stats & ROC (bar, box, violin, paired, line, scatter, roc)
│   │   ├── plot_survival.py    # [Domain Add-on] Kaplan-Meier survival + Number at Risk table
│   │   ├── plot_forest.py      # [Domain Add-on] Meta-analysis & Hazard Ratio forest plots
│   │   ├── plot_omics.py       # [Domain Add-on] Omics heatmap / volcano / PCA / enrichment bubble
│   │   ├── draw_diagram.py     # Pure Python schematic primitives
│   │   ├── generate_arch_svg.py# Track B: Declarative JSON/Mermaid & preset HTML+SVG engine
│   │   ├── verify_arch_svg.py  # Track B: SVG geometry, title-badge collision & WCAG auditor
│   │   ├── doctor.py           # Read-only environment diagnostics (Track A + Track B)
│   │   ├── check_palette.py    # Colorblind simulation & Delta E matrix auditor
│   │   └── verify_render.py    # Visual QC auditor (raster + PDF preview + Track B SVG delegation)
│   ├── tikz/                   # Verified standalone LaTeX/TikZ templates
│   └── mermaid/                # Lightweight Mermaid diagram templates
├── tests/
│   ├── test_sciplotting.py     # Track A regression test suite
│   └── test_arch_svg.py        # Track B architecture SVG, QC & doctor test suite
└── .github/
    └── workflows/
        └── ci.yml              # GitHub Actions CI matrix (Ubuntu / Windows, Python 3.10-3.12)
```

---

## 🛠️ Quick Parameter Cheatsheet

### Journal & Conference Presets (`--journal`)
| Preset | Applicable Venues | Single Column | Double Column |
| :--- | :--- | :--- | :--- |
| `neurips-single` / `iclr-single` | NeurIPS, ICLR | 139.7 mm (5.50 in) | – |
| `icml-single` / `icml-double` | ICML | 82.55 mm (3.25 in) | 171.45 mm (6.75 in) |
| `cvpr-single` / `cvpr-double` | CVPR, ICCV | 82.55 mm (3.25 in) | 174.6 mm (6.875 in) |
| `tpami-single` / `tpami-double` | IEEE TPAMI / Transactions | 88.9 mm (3.50 in) | 181.8 mm (7.16 in) |
| `nature-single` / `nature-double` | Nature, Nat. Mach. Intell., Nat. Methods | 89 mm (3.50 in) | 180 mm (7.08 in) |
| `science-single` / `science-double` | Science, Science Advances | 55 mm (2.17 in) | 178 mm (7.00 in) |
| `cell-single` / `cell-double` | Cell, Patterns, Immunity | 85 mm (3.35 in) | 174 mm (6.85 in) |
| `pnas-single` / `lancet-single` / `nejm-single` | PNAS, Lancet, NEJM | 85–86 mm | 175–178 mm |

---

## 📄 License
Released under the [MIT License](LICENSE) and compliant with the [Agent Skills Open Standard](https://agentskills.io/home).
