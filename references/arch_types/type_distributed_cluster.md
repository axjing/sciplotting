# Archetype: Distributed Cluster & Parallelism (`distributed-cluster`)

## When to Use
Documenting 3D/4D parallelism (DP, TP, PP, EP), TPU Pod / GPU NVLink topologies, InfiniBand/RoCE fabric, ZeRO optimizer sharding, or parameter server / actor-learner RL setups.

## Layout Grammar
- **Nested Containment**:
  - Outer zone: `Cluster / Pod` (`border-strong` dashed).
  - Middle zone: `Node / Host` (`8x H100 80GB` or `TPU v5p Tray`).
  - Inner cards: `Rank / Device` (`GPU 0..7`).
- **Collective Communication Badges**: Explicitly label interconnects with bandwidth & primitive:
  - Intra-node: `NVLink 900 GB/s · AllReduce (TP)` (solid thick line or accent line).
  - Inter-node: `IB NDR 400Gb/s · AllGather / P2P (PP/DP)` (dashed or muted line).
- **Memory Footprint Tags**: Show per-device HBM breakdown (`Weights`, `Gradients`, `Opt States`, `KV/Activations`).

## Anti-Patterns to Avoid
- Drawing all-to-all mesh lines between 64 GPUs; instead draw a representative 2x4 grid or bus bar (`NVSwitch` / `ICI Torus`) to preserve 4/10 visual density.
