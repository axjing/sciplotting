# Archetype: Production Inference & Serving (`inference-serving`)

## When to Use
Designing LLM serving systems: Prefill-Decode (PD) disaggregation, vLLM PagedAttention KV-cache block tables, continuous batching schedulers, speculative decoding (Draft + Target verification), or quantization pipelines.

## Layout Grammar
- **Left-to-Right Pipeline**:
  1. `Ingress / Tokenizer` (Request Queue, SLA badge).
  2. `Scheduler & Batcher` (Continuous Batching state).
  3. **Disaggregated Pools** (Focal Zone): `Prefill Pool (Compute-bound)` $\xrightarrow{\text{KV Transfer (RDMA)}}$ `Decode Pool (Memory-bound)`.
  4. `Paged KV Cache` (Memory block table visualization: physical blocks vs logical slots).
- **Latency Annotations**: Annotate TTFT (Time To First Token) and TPOT (Time Per Output Token) on respective stages.
