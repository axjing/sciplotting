---
description: Generate a DeepMind-clean, zero-dependency HTML+SVG system or AI architecture diagram
argument-hint: "<system description or --type moe-serving|transformer-block|3d-parallel|agent-loop|data-flywheel|rfc-delta>"
allowed-tools:
  - Read
  - Write
  - Bash
---

Generate a self-contained HTML + inline SVG architecture diagram adhering to `references/architecture_specs.md`.

## Steps
1. Read `references/architecture_specs.md` and the matching archetype under `references/arch_types/`.
2. If the user requests a preset (`--type ...`), run `python scripts/python/generate_arch_svg.py` with the requested `--type` and `--output`.
3. For custom systems, compose the diagram using `ArchCanvas` from `scripts/python/generate_arch_svg.py` (or clean inline SVG following the DeepMind Clean tokens), enforcing:
   - 4/10 visual density, no shadows, no AI slop;
   - 1-Accent rule (`#1A73E8` focal highlight only on key nodes/paths);
   - Monospace tensor/protocol metadata (`[B, S, D]`, `RDMA`, `AllReduce`).
4. Run `canvas.check_geometry()` and `python scripts/python/verify_arch_svg.py <output_path>` to verify zero overlap, zero text overflow, and WCAG 2.x contrast compliance, then report the generated `.html` file path.
