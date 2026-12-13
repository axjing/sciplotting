# Archetype: System RFC & Architecture Delta (`system-rfc-delta`)

## When to Use
Technical Design Docs (TDDs), Engineering RFCs, Architecture Decision Records (ADRs), and migration proposals comparing **Before (Current State)** vs **After (Proposed State)** with explicit change deltas.

## Layout Grammar
- **Synchronized Split Layout**:
  - Left or Top Zone: `BEFORE (Legacy / Current)` in muted/soft tones.
  - Right or Bottom Zone: `AFTER (Proposed RFC)` with identical spatial anchors so reviewers can diff topologies at a glance.
- **Delta Badges**:
  - `[+ NEW]` in `success` (`#1E8E3E`).
  - `[~ MOD]` in `accent` (`#174EA6`).
  - `[- DEL]` in `danger` (`#D93025`) with dashed/faded border.
- **Changes Ledger**: Optional compact 3-line summary strip at bottom listing key architectural wins (e.g., `Latency: 120ms -> 18ms`, `SPOF eliminated`).
