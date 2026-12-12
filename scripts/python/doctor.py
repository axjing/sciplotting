"""
sciplotting - Read-only environment diagnostics (Track A + Track B readiness).

Checks Python scientific dependencies, Track B HTML+SVG architecture engine,
optional PDF rasterization / vector conversion / LaTeX toolchains, and fonts.
"""

import argparse
import importlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List


def _check_python_pkg(pkg_name: str) -> Dict[str, Any]:
    try:
        mod = importlib.import_module(pkg_name)
        ver = getattr(mod, "__version__", "installed")
        return {"name": pkg_name, "status": "ok", "version": str(ver)}
    except ImportError:
        return {"name": pkg_name, "status": "missing", "version": None}


def _check_binary(cmd: str) -> Dict[str, Any]:
    path = shutil.which(cmd)
    return {
        "name": cmd,
        "status": "ok" if path else "missing",
        "path": path,
    }


def _check_fonts() -> Dict[str, Any]:
    target_fonts = ["Arial", "Times New Roman", "Helvetica", "Inter", "JetBrains Mono", "DejaVu Sans"]
    try:
        from matplotlib import font_manager

        available = {f.name for f in font_manager.fontManager.ttflist}
        found = [f for f in target_fonts if f in available]
        return {"status": "ok" if found else "warn", "found": found}
    except Exception as exc:
        return {"status": "warn", "found": [], "detail": str(exc)}


def run_diagnostics() -> Dict[str, Any]:
    repo_root = Path(__file__).resolve().parents[2]
    arch_engine = repo_root / "scripts" / "python" / "generate_arch_svg.py"

    core_pkgs = [_check_python_pkg(p) for p in ["matplotlib", "numpy", "pandas", "scipy", "PIL"]]
    optional_bins = [_check_binary(b) for b in ["pdftoppm", "rsvg-convert", "pdflatex", "xelatex"]]
    fonts = _check_fonts()

    track_a_ready = all(p["status"] == "ok" for p in core_pkgs)
    track_b_ready = arch_engine.exists()

    summary_status = "PASS" if (track_a_ready and track_b_ready) else "WARN"
    next_actions: List[str] = []
    missing_pkgs = [p["name"] for p in core_pkgs if p["status"] != "ok"]
    if missing_pkgs:
        next_actions.append(f"Install missing Python packages: pip install {' '.join(missing_pkgs)}")
    if not track_b_ready:
        next_actions.append("Ensure scripts/python/generate_arch_svg.py is present.")

    return {
        "status": summary_status,
        "python_version": sys.version.split()[0],
        "track_a_scientific_plotting": "ready" if track_a_ready else "degraded",
        "track_b_arch_svg": "ready" if track_b_ready else "missing",
        "python_packages": core_pkgs,
        "optional_toolchains": optional_bins,
        "fonts": fonts,
        "next_actions": next_actions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="sciplotting environment diagnostics.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    report = run_diagnostics()
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"sciplotting Doctor: [{report['status']}] (Python {report['python_version']})")
        print(f"  Track A (Academic Plotting): {report['track_a_scientific_plotting']}")
        print(f"  Track B (Arch HTML+SVG):     {report['track_b_arch_svg']}")
        pkgs = ", ".join(f"{p['name']}={p['version'] or 'MISSING'}" for p in report["python_packages"])
        print(f"  Python Packages: {pkgs}")
        bins = ", ".join(f"{b['name']}={'OK' if b['status']=='ok' else 'N/A'}" for b in report["optional_toolchains"])
        print(f"  Optional Tools:  {bins}")
        print(f"  Detected Fonts:  {', '.join(report['fonts'].get('found', [])) or 'None'}")
        if report["next_actions"]:
            print("  Next Actions:")
            for act in report["next_actions"]:
                print(f"    - {act}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
