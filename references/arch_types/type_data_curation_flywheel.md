# Archetype: Data Curation & RLHF Flywheel (`data-flywheel`)

## When to Use
Illustrating pretraining data pipelines (crawl $\to$ dedup $\to$ quality filter $\to$ tokenization), synthetic data generation, verifier/reward-model filtering, or continuous post-training RL alignment loops.

## Layout Grammar
- **Stage Funnel + Feedback Loop**:
  - Horizontal pipeline with explicit volume/retention annotations on edges (`10T tokens` $\to$ `MinHash Dedup (-40%)` $\to$ `Model-based Filter` $\to$ `2.5T Curated`).
  - Closed-loop feedback path from `Evaluation / Hard Failures` back into `Synthetic Data Generator` highlighted in `accent`.
- **Semantic Slots per Stage**: Keep each stage card uniform: `[Stage Name]` + `[Filter/Transform Op]` + `[Throughput / Yield Badge]`.
