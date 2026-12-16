#!/usr/bin/env python3
"""Stage-2 Fast Maxwell + Vector-FFT Screening Evaluator (`FR-EAT-01`, `FR-EAT-04`, `NFR-02`).

Uses Option A probe resolution (`ng=161`, `n_mc=8` boundary-perturbation trials, `n_direct_mc=0`)
with 2-thread BLAS pinning so candidate tournaments screen in ~0.8–2.5 s and <= 160 MB RAM.
Fail-Closed (`SCORE: 0`, non-zero exit) on unexpected errors with zero legacy fallback.
"""
from __future__ import annotations

import os

for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "2")

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

METRICS_JSON_KEYS = (
    "SCORE",
    "Q_ideal",
    "Q_rad",
    "Q_lat",
    "Q_sub",
    "Q_robust_sigma3",
    "Q_sys_min",
    "Q_worst",
    "Q_retention",
    "Vm_over_lambda_n_cubed",
    "dVm_rel_sigma3nm",
    "dVm_sys_max",
    "cm_drift_over_a",
    "Q0_over_Q1",
    "Q0_over_Q1_sys_min",
    "delta_lambda_nm",
    "delta_lambda_sys_min",
    "lambda0_nm",
    "detuning_nm",
    "Gamma_GaN",
    "S_wall",
    "w_min_nm",
    "aspect_ratio",
    "slab_shape",
    "regime",
    "all_6_targets_met",
    "trust_region_status",
    "ood_distance",
    "solver_converged",
    "elapsed_sec",
    "peak_ram_mb",
)


def _load_candidate(repo: Path) -> dict[str, Any]:
    cand_path = repo / "eat" / "candidate" / "cavity_design.py"
    if not cand_path.is_file():
        raise FileNotFoundError(f"Missing candidate file: {cand_path}")
    spec = importlib.util.spec_from_file_location("cavity_design_probe", str(cand_path))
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


def _compact_metrics(res: dict[str, Any]) -> dict[str, Any]:
    return {k: res[k] for k in METRICS_JSON_KEYS if k in res}


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))

    try:
        from eat.evaluators.v4 import evaluate_cavity_v4

        design = _load_candidate(repo)
        seed_offset = int(os.environ.get("EAT_EVAL_SEED_OFFSET", "0"))
        regime = os.environ.get("EAT_REGIME", "A_airbridge")
        run_sys = os.environ.get("EAT_PROBE_RUN_SYSTEMATIC", "0").strip().lower() in ("1", "true", "yes")
        res = evaluate_cavity_v4(
            design,
            ng=161,
            n_mc=8,
            n_direct_mc=0,
            run_systematic=run_sys,
            k_eigs=12,
            tol=3.0e-4,
            max_eval_modes=8,
            seed_offset=seed_offset,
            regime=regime,
        )
        compact = _compact_metrics(res)
        score = float(res.get("SCORE", 0.0))
        if not res.get("gate_ok", True):
            print(f"[probe_eval] FABRICATION GATE VIOLATION: {res.get('gate_reason', 'invalid')}")
            print("METRICS_JSON: " + json.dumps(compact, separators=(",", ":")))
            print("SCORE: 0")
            return 0
        if res.get("trust_region_status") == "ood":
            print(
                f"[probe_eval] WARN: OOD region (ood_distance={res.get('ood_distance')}); "
                "HP Z840 3D FDTD checkpoint validation recommended.",
                file=sys.stderr,
            )
        print("=== GaN 440nm Uniform-Hole Micro-Oscillator Probe Eval (backend=v4_ng161) ===")
        print("METRICS_JSON: " + json.dumps(compact, separators=(",", ":")))
        print(f"SCORE: {score:.6f}")
        return 0
    except Exception as exc:
        print(f"[probe_eval] FAIL-CLOSED ERROR: {exc}", file=sys.stderr)
        print("SCORE: 0")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
