#!/usr/bin/env python3
"""Detailed Model Inspection & Outlier Trace (`inspect_models.py`).

Investigates:
1. Exact outlier rejection behavior across candidate points (A=170 vs A=200, sig=520 vs sig=655).
2. Deep dive into E2 (coupled-mode) and E3 (perturbation) mode volume calculation.
3. Monte Carlo disorder stability check across the candidate sweet spots.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent.parent
EAT_DIR = REPO_ROOT / "gemini-workspace" / "eat" if (REPO_ROOT / "gemini-workspace" / "eat").is_dir() else REPO_ROOT / "eat"

if str(EAT_DIR) not in sys.path:
    sys.path.insert(0, str(EAT_DIR))

import eval as official_eval
from evaluators import ensemble as ens_mod

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity_design(
    a_nm: float = 197.0,
    r0_nm: float = 38.70,
    t_nm: float = 150.0,
    A_nm: float = 200.0,
    sigma_d_nm: float = 655.0,
    p_power: float = 2.30,
    max_radius_nm: float = 2000.0,
    n_rings: int = 12,
) -> dict[str, Any]:
    holes: list[tuple[float, float]] = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** p_power))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {
        "name": f"test_a{a_nm:.1f}_r{r0_nm:.1f}_A{A_nm:.1f}_sig{sigma_d_nm:.1f}_p{p_power:.2f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def analyze_design(design: dict[str, Any], tag: str):
    print(f"\n================================================================================")
    print(f"DETAILED ANALYSIS FOR: {tag}")
    print(f"================================================================================")
    ok, msg, geom_meta = official_eval.check_fabrication_gates(design)
    if not ok:
        print(f"Gate failure: {msg}")
        return

    score, metrics = ens_mod.evaluate_ensemble(
        design, geom_meta, EAT_DIR.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    print(f"SCORE: {score:.6f}")
    print(f"Key Ensemble Metrics:")
    for k in ("Vm_lambda_n3", "Q_ideal", "Q0_over_Q1", "Gamma_GaN", "delta_lambda_nm", "w_min_nm", "a_eff_nm", "all_6_targets_met"):
        print(f"  {k:20s}: {metrics.get(k)}")

    # Check stability metrics
    off_m = metrics.get("raw_predictions", {}).get("eat_eval_official", {})
    print(f"Disorder Stability Metrics (from official surrogate MC):")
    print(f"  Q_retention         : {metrics.get('Q_retention')} (gate >= 0.30)")
    print(f"  dVm_rel_sigma3nm    : {metrics.get('dVm_rel_sigma3nm')} (gate <= 0.20)")
    print(f"  cm_drift_over_a     : {metrics.get('cm_drift_over_a')} (gate <= 0.50)")

    print(f"\nOutliers Rejected Log:")
    print(f"  {metrics.get('outliers_rejected')}")

    # Trace each metric's ensemble weighting & outlier calculations
    weights_map = ens_mod.load_weights(EAT_DIR.parent)
    raw_preds = metrics.get("raw_predictions", {})

    for metric in ("Vm", "Q_ideal", "Q0_over_Q1", "Gamma", "delta_lambda"):
        w_map = weights_map.get(metric, {})
        active = [(ev, w_map[ev], raw_preds[ev].get(metric)) for ev in w_map if w_map[ev] > 0 and metric in raw_preds.get(ev, {})]
        print(f"\n--- Metric: {metric} (Ensemble Value = {metrics.get(metric) or metrics.get('Vm_lambda_n3' if metric=='Vm' else ('Gamma_GaN' if metric=='Gamma' else metric))}) ---")
        filtered_pairs, rejected = ens_mod.filter_outliers_and_reweight(metric, active)
        print(f"  Active evaluators:")
        for ev, w, val in active:
            rej_mark = " [REJECTED]" if ev in rejected else ""
            print(f"    {ev:28s}: raw_w={w:6.4f}, val={val:10.4f}{rej_mark}")
        print(f"  Normalized weights among kept evaluators:")
        for ev, nw, val in filtered_pairs:
            print(f"    {ev:28s}: norm_w={nw:6.4f}, contrib={nw*val:10.4f}")


def main():
    # 1. Baseline candidate: A=200, sig=655, p=2.30
    d_v2 = make_cavity_design(A_nm=200.0, sigma_d_nm=655.0, p_power=2.30)
    analyze_design(d_v2, "Current Candidate: A=200, sig=655, p=2.30")

    # 2. A=170 sweet spot: A=170, sig=655, p=2.30
    d_a170 = make_cavity_design(A_nm=170.0, sigma_d_nm=655.0, p_power=2.30)
    analyze_design(d_a170, "High-Score Sweet Spot 1: A=170, sig=655, p=2.30")

    # 3. Compact sweet spot: A=170, sig=520, p=2.20
    d_compact = make_cavity_design(A_nm=170.0, sigma_d_nm=520.0, p_power=2.20)
    analyze_design(d_compact, "High-Score Sweet Spot 2: A=170, sig=520, p=2.20")

    # 4. Moderate chirp sweet spot: A=140, sig=655, p=2.30
    d_a140 = make_cavity_design(A_nm=140.0, sigma_d_nm=655.0, p_power=2.30)
    analyze_design(d_a140, "High-Score Sweet Spot 3: A=140, sig=655, p=2.30")

    # 5. Let's fine-sweep around A in [150, 180] at sig=655
    print("\n================================================================================")
    print("FINE SWEEP: A in [150, 190] nm at sig=655 nm, p=2.30")
    print("================================================================================")
    for a_amp in [150.0, 160.0, 165.0, 170.0, 175.0, 180.0, 185.0]:
        d = make_cavity_design(A_nm=a_amp, sigma_d_nm=655.0, p_power=2.30)
        ok, msg, sc, m = official_eval.check_fabrication_gates(d)
        if ok:
            score, metrics = ens_mod.evaluate_ensemble(
                d, m, EAT_DIR.parent, official_eval_fn=official_eval.evaluate_surrogate
            )
            raw = metrics.get("raw_predictions", {})
            print(f"A={a_amp:5.1f} | SCORE={score:8.6f} | Ens Vm={metrics.get('Vm_lambda_n3'):6.2f} (Off:{raw.get('eat_eval_official',{}).get('Vm'):5.2f}, E1:{raw.get('evaluator_e1_fdfd',{}).get('Vm'):5.2f}, E2:{raw.get('evaluator_e2_coupled_mode',{}).get('Vm'):5.2f}, E3:{raw.get('evaluator_e3_perturbation',{}).get('Vm'):5.2f}) | Q_id={metrics.get('Q_ideal'):7.1f} | Rej={metrics.get('outliers_rejected')}")


if __name__ == "__main__":
    main()
