#!/usr/bin/env python3
"""Stage-1 Hardware-Friendly Fabrication & Schema Prefilter (`FR-EAT-01`, `FR-GATE-*`).

Pure Python stdlib (zero NumPy/SciPy overhead) so execution finishes in <= 0.05 s
and <= 40 MB Peak RSS before any candidate enters Maxwell eigensolving.
"""
from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path
from typing import Any


def _load_candidate(repo: Path) -> dict[str, Any]:
    cand_path = repo / "eat" / "candidate" / "cavity_design.py"
    if not cand_path.is_file():
        raise FileNotFoundError(f"Missing candidate file: {cand_path}")
    spec = importlib.util.spec_from_file_location("cavity_design_prefilter", str(cand_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module spec from {cand_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "build_cavity"):
        raise AttributeError("`eat/candidate/cavity_design.py` must define `build_cavity() -> dict`.")
    design = mod.build_cavity()
    if not isinstance(design, dict):
        raise TypeError("`build_cavity()` must return a dict.")
    return design


def main() -> int:
    t0 = time.perf_counter()
    repo = Path(__file__).resolve().parent.parent
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))

    try:
        from eat.evaluators.v4.gates import check_fabrication_gates

        design = _load_candidate(repo)
        ok, msg, meta = check_fabrication_gates(design)
        dt = time.perf_counter() - t0
        if not ok:
            print(f"PREFILTER: FAIL: {msg} (elapsed={dt:.4f}s)")
            return 1
        print(
            f"PREFILTER: PASS (shape={meta['slab_shape']}, holes={int(meta['n_holes'])}, "
            f"w_min={meta['w_min_nm']:.2f}nm, AR={meta['aspect_ratio']:.2f}, "
            f"margin_3sig={meta['yield_margin_3sigma_nm']:.2f}nm, elapsed={dt:.4f}s)"
        )
        return 0
    except Exception as exc:
        dt = time.perf_counter() - t0
        print(f"PREFILTER: FAIL: {exc} (elapsed={dt:.4f}s)", file=sys.stderr)
        print(f"PREFILTER: FAIL: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
