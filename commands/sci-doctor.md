---
description: Run read-only environment diagnostics for sciplotting (Track A academic plotting + Track B architecture SVG)
argument-hint: "[--json]"
allowed-tools:
  - Read
  - Bash
---

Run read-only environment diagnostics by executing `python scripts/python/doctor.py $ARGUMENTS`.

## Behavior
1. Execute `python scripts/python/doctor.py` (pass `--json` if requested).
2. Do not install packages or modify files automatically.
3. Summarize Track A (Matplotlib/SciPy/PDF-preview/LaTeX/Fonts) and Track B (HTML+SVG Architecture Engine) readiness clearly.
