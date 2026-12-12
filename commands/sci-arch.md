---
description: Generate a DeepMind-clean, zero-dependency HTML+SVG diagram for AI, AI4Science & Engineering methods or systems
argument-hint: "<description | --type moe-serving|transformer-block|3d-parallel|agent-loop|data-flywheel|rfc-delta | --spec arch.json | --mermaid flow.mmd>"
allowed-tools:
  - Read
  - Write
  - Bash
---

Generate a self-contained HTML + inline SVG architecture diagram adhering to `references/architecture_specs.md`.

## Steps
1. Read `references/architecture_specs.md` and (when applicable) the matching archetype under `references/arch_types/`.
2. Choose the simplest execution path:
   - Built-in preset: `python scripts/python/generate_arch_svg.py --type <preset> --output <out.html>`
   - Declarative JSON spec (recommended for custom method/system diagrams): `python scripts/python/generate_arch_svg.py --spec <spec.json> --output <out.html>`
   - Redraw rough Mermaid flowchart: `python scripts/python/generate_arch_svg.py --mermaid <flow.mmd> --output <out.html>`
3. Enforce DeepMind Clean tokens:
   - 4/10 visual density, no drop shadows, no AI slop;
   - 1-Accent rule (`#174EA6` focal highlight only on key nodes/paths);
   - Monospace tensor/protocol metadata (`[B, S, D]`, `RDMA`, `AllReduce`).
4. Run `python scripts/python/verify_arch_svg.py <output_path>` to verify zero overlap, zero title-badge collision, zero text overflow, and WCAG 2.x contrast compliance, then report the generated file path.
