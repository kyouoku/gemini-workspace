#!/usr/bin/env python3
"""Black-Box Adjoint Coordinate Gradient Probe (`eat/grad_probe.py`, rev4).

Allows worker agents to query exact local-stencil coordinate gradients (`d_lambda_dxy`,
`d_log_qlat_dxy`) for ALL holes of a candidate file cleanly via CLI without ever inspecting
evaluator internals.
"""
from __future__ import annotations

import os

for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "2")

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


def _load_candidate_file(cand_path: Path) -> dict[str, Any]:
    if not cand_path.is_file():
        raise FileNotFoundError(f"Missing candidate file: {cand_path}")
    spec = importlib.util.spec_from_file_location("cavity_design_grad_probe", str(cand_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module spec from {cand_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "build_cavity"):
        raise AttributeError(f"{cand_path} must define `build_cavity() -> dict`.")
    design = mod.build_cavity()
    if not isinstance(design, dict):
        raise TypeError("`build_cavity()` must return a dict.")
    return design


def main() -> int:
    parser = argparse.ArgumentParser(description="Black-box adjoint coordinate gradient probe (Evaluator v4.2)")
    parser.add_argument("--candidate", default="eat/candidate/cavity_design.py", help="Path to candidate Python module")
    parser.add_argument("--ng", type=int, default=161, help="Grid resolution (default: 161)")
    parser.add_argument("--step-nm", type=float, default=0.5, help="Local stencil step in nm (default: 0.5)")
    parser.add_argument("--regime", default=None, help="Physical cladding regime (default: $EAT_REGIME or A_airbridge)")
    parser.add_argument("--out-json", default=None, help="Optional output JSON file path")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parent.parent
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))

    cand_path = Path(args.candidate)
    if not cand_path.is_absolute():
        cand_path = repo / cand_path

    try:
        from eat.evaluators.v4 import compute_hole_gradients_v4

        design = _load_candidate_file(cand_path)
        res = compute_hole_gradients_v4(design, ng=args.ng, regime=args.regime, step_nm=args.step_nm)
        payload = json.dumps(res, separators=(",", ":"))
        if args.out_json:
            out_p = Path(args.out_json)
            if not out_p.is_absolute():
                out_p = repo / out_p
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(payload, encoding="utf-8")
            summary = {k: v for k, v in res.items() if k not in ("d_lambda_dxy", "d_log_qlat_dxy")}
            summary["n_holes"] = len(res.get("d_lambda_dxy", []))
            summary["out_json"] = str(out_p)
            print("GRAD_SUMMARY: " + json.dumps(summary, separators=(",", ":")))
        else:
            print(payload)
        return 0 if res.get("ok") else 1
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
