# Archetype: Model Tensor Flow (`model-tensorflow`)

## When to Use
Illustrating neural network architectures, forward/backward tensor pathways, Mixture-of-Experts (MoE) routing, Multi-Head Latent Attention (MLA), residual connections, or multi-modal fusion blocks.

## Layout Grammar
- **Direction**: Bottom-to-Top (classic DeepMind / Transformer paper style) or Left-to-Right (wide system flow).
- **Skip / Residual Connections**: Orthogonal routed paths along the left or right gutter with clean `⊕` (`Add & Norm`) junction nodes.
- **Tensor Shapes**: Annotate edges with exact tensor dimensions in monospace (`[B, S, D]`, `[B, H, S, d_k]`).
- **Focal Accent**: Highlight only the novel architectural contribution (e.g., `Top-k Router` or `MLA Compression`) in `accent` (`#174EA6`), keeping standard `LayerNorm` / `Linear` / `MLP` blocks in neutral `paper`.

## Essential Primitives
1. **Input / Embedding Strip**: `[B, S]` token IDs $\to$ `[B, S, D]`.
2. **Core Block Container**: Dashed `border-strong` frame labeled `Nx Layers` or `Decoder Block`.
3. **Parallel Branches**: e.g. `Expert 1..N` cards arranged horizontally with weighted routing lines.
4. **Junction Circles**: Small `r=10` circle with `+` (residual add) or `×` (Hadamard/gating).
