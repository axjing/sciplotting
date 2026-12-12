# Systems & AI Architecture Specifications (Track B)

**Editorial-grade, self-contained HTML + inline SVG design system for R&D engineers and AI researchers.**

While Track A (`journal_specs.md`) governs 1:1 millimeter-exact scientific plotting for LaTeX/PDF publication, Track B governs daily engineering workflows: **Technical Design Docs (TDDs / RFCs), model tensor pipelines, distributed training clusters, inference serving architectures, and autonomous agent loops**.

---

## 1. Core Design Philosophy (The DeepMind Clean Aesthetic)

1. **The Deletion Principle**: Every box, arrow, and label must justify its existence. Two components that always execute together in one unit are one node. If spatial alignment or containment already communicates relationship, remove the redundant arrow.
2. **Target Visual Density: 4/10**: Leave generous whitespace (`padding >= 24px`, `gap >= 28px`). Never crowd more than 9–12 top-level nodes into a single viewport. If a system exceeds 12 nodes, split it into a high-level overview + zoomed subsystem diagrams.
3. **1-Accent Rule (Strict Focal Discipline)**:
   - Default nodes use neutral paper (`#FFFFFF` / `#F9FAFB`) and hairline borders (`#E5E7EB`, 1px).
   - Reserve the primary accent (`#174EA6` DeepMind Blue, or `#B3261E` Alert/Bottleneck Red) strictly for **1–2 focal elements** (e.g., the novel component in an RFC, the routing bottleneck, or the primary tensor path).
   - No drop shadows on individual nodes, no neon gradients, no rounded-pill "AI slop".
4. **Precision Engineering Metadata**:
   - Use monospace micro-typography (`JetBrains Mono` / `SFMono-Regular` / `Consolas`, `9–10px`) for tensor shapes (`[B, S, H, D]`), communication primitives (`AllReduce`, `AllToAll`), protocols (`gRPC`, `RDMA`), and latency/memory budgets (`< 15 ms`, `80 GB HBM3`).
5. **Zero-Dependency Self-Contained Delivery**:
   - Output is a single `.html` file containing inline `<svg>` + embedded `<style>` + lightweight clipboard JS (`Copy SVG` / `Download SVG`). Double-click to open in any browser; paste directly into Google Docs, Notion, Slides, Figma, or GitHub PRs.

---

## 2. Semantic Design Tokens

### Light Mode (Default — Docs, RFCs, Papers)
| Token | Hex / Value | Semantic Role |
| :--- | :--- | :--- |
| `paper` | `#FFFFFF` | Primary diagram canvas & card fill |
| `paper-subtle` | `#F8F9FA` | Page background, nested zone / cluster fill |
| `ink` | `#111827` | Primary node titles, headings |
| `ink-muted` | `#374151` | Secondary labels, arrow strokes, connector lines |
| `ink-soft` | `#525C6A` | Sublabels, tensor shapes, metadata tags |
| `border` | `#E5E7EB` | Hairline node borders (`1px`), grid dividers |
| `border-strong` | `#CBD5E1` | Container boundaries, dashed zone frames |
| `accent` | `#174EA6` | Primary focal component / critical dataflow (`DeepMind Blue`, WCAG AA >= 4.5:1) |
| `accent-tint` | `rgba(23, 78, 166, 0.06)` | Subtle fill for focal nodes |
| `success` | `#137333` | Verified / healthy / added state (in Delta diagrams) |
| `warning` | `#92400E` | Bottleneck / queue / cache pressure |
| `danger` | `#B3261E` | Removed / deprecated / failure boundary |

### Dark Mode (Optional — Terminal / Engineering Dashboards)
- `paper`: `#0F172A`, `paper-subtle`: `#1E293B`, `ink`: `#F8FAFC`, `ink-muted`: `#94A3B8`, `border`: `#334155`, `accent`: `#60A5FA`.

---

## 3. WCAG 2.x Contrast Contract

All text and essential marks must maintain legibility:
- **Node titles & body text**: $\ge 4.5:1$ contrast against their actual container surface (`paper` or `accent-tint`).
- **Arrows, borders & tensor badges**: $\ge 3.0:1$ contrast against adjacent background.
- `generate_arch_svg.py` and `verify_render.py` enforce these bounds automatically.

---

## 4. Typography Hierarchy

| Role | Font Family | Size | Weight | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `diagram-title` | Sans (`Inter`, `Segoe UI`, `system-ui`) | `18px` | `600` | Top-left diagram header |
| `diagram-subtitle` | Sans | `12px` | `400` | Scope, takeaway, or date/RFC tag |
| `zone-label` | Mono (`JetBrains Mono`, `Consolas`) | `10px` | `600` | Uppercase tracked (`0.08em`) cluster/scope header |
| `node-title` | Sans | `13px` | `600` | Component / module name |
| `node-meta` | Mono | `10px` | `400` | Tensor shape, port, protocol, QPS, memory |
| `edge-label` | Mono | `9.5px` | `500` | Dataflow payload, collective op, guard condition |

---

## 5. Archetype Selection Matrix

| R&D Scenario | Recommended Archetype | Reference |
| :--- | :--- | :--- |
| Transformer, MoE, Attention, Diffusion, Multi-Modal | **Model Tensor Flow** | `references/arch_types/type_model_tensorflow.md` |
| DP/TP/PP/EP 3D Parallelism, TPU Pod, NVLink, ZeRO | **Distributed Cluster** | `references/arch_types/type_distributed_cluster.md` |
| vLLM PagedAttention, Continuous Batching, Speculative Decoding | **Inference & Serving** | `references/arch_types/type_inference_serving.md` |
| ReAct Loop, Tool Sandbox, Multi-Agent Swarm, RAG | **Agent Orchestration** | `references/arch_types/type_agent_orchestration.md` |
| Synthetic Data, Dedup, Reward Filtering, RLHF Flywheel | **Data Curation Flywheel** | `references/arch_types/type_data_curation_flywheel.md` |
| System RFC Before/After Migration, C4 Container, State Machine | **System RFC & Delta** | `references/arch_types/type_system_rfc_delta.md` |
