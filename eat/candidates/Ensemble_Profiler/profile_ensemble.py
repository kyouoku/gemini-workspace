#!/usr/bin/env python3
"""Ensemble Profiler Benchmark Suite (`profile_ensemble.py`).

Performs in-depth sensitivity profiling of the official ensemble evaluator (E1~E6)
and investigates parameter trajectories across (a, r0, sigma_d, A, p) to understand:
  1. The exact mathematical and physical reasons for the V_m = 11.07 vs 2.56 divergence.
  2. The behavior of outlier rejection (Z-scores and thresholds).
  3. The parameter regimes where ensemble V_m is compressed into [1.5, 5.0] (especially 2.0 ~ 3.0).
  4. The multi-objective trade-offs between Q_ideal, Q0/Q1, Gamma_GaN, and w_min.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

# Add eat root to sys.path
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
        "name": f"sweep_a{a_nm:.1f}_r{r0_nm:.1f}_A{A_nm:.1f}_sig{sigma_d_nm:.1f}_p{p_power:.2f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def evaluate_design_ensemble(design: dict[str, Any]) -> tuple[bool, str, float, dict[str, Any]]:
    ok, msg, geom_meta = official_eval.check_fabrication_gates(design)
    if not ok:
        return False, msg, 0.0, {}
    score, metrics = ens_mod.evaluate_ensemble(
        design, geom_meta, EAT_DIR.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    return True, "OK", score, metrics


def main():
    print("================================================================================")
    print("ENSEMBLE PROFILER BENCHMARK & SENSITIVITY ANALYSIS")
    print("================================================================================")

    # 1. Profile current candidate: super_gaussian_chirp_ansatz_v2_tuned
    print("\n--- 1. Current Candidate Detailed Ensemble Profiling ---")
    current_design = make_cavity_design()
    ok, msg, score, metrics = evaluate_design_ensemble(current_design)
    print(f"Gates: ok={ok}, msg={msg}")
    print(f"Ensemble SCORE: {score:.6f}")
    print("Ensemble Metrics:")
    for k in ("Q_ideal", "Vm_lambda_n3", "Q0_over_Q1", "Gamma_GaN", "delta_lambda_nm", "w_min_nm", "a_eff_nm"):
        print(f"  {k}: {metrics.get(k)}")
    print("Raw Predictions:")
    for ev, preds in metrics.get("raw_predictions", {}).items():
        print(f"  {ev:30s}: Vm={preds.get('Vm', 'N/A')}, Q_ideal={preds.get('Q_ideal', 'N/A')}, Q0/Q1={preds.get('Q0_over_Q1', 'N/A')}, Gamma={preds.get('Gamma', 'N/A')}")

    # Check Z-score computation for Vm
    weights_map = ens_mod.load_weights(EAT_DIR.parent)
    vm_weights = weights_map.get("Vm", {})
    raw_preds = metrics.get("raw_predictions", {})
    active_pairs = [(ev, vm_weights[ev], raw_preds[ev]["Vm"]) for ev in vm_weights if vm_weights[ev] > 0 and "Vm" in raw_preds.get(ev, {})]
    print("\nActive Vm evaluators & weights:")
    for ev, w, val in active_pairs:
        print(f"  {ev:30s}: weight={w:.4f}, Vm={val:.4f}")

    y_vals = [val for _, _, val in active_pairs]
    sorted_y = sorted(y_vals)
    n = len(sorted_y)
    mid = n // 2
    median_y = sorted_y[mid]
    devs = [abs(y - median_y) for y in y_vals]
    sorted_dev = sorted(devs)
    mad = sorted_dev[mid]
    min_spread = max(abs(median_y) * 0.30, 2.0)
    scale = max(mad * 1.4826, min_spread)
    print(f"\nMedian Vm = {median_y:.4f}, MAD = {mad:.4f}, scale = {scale:.4f}")
    for (ev, w, val), dev in zip(active_pairs, devs):
        z = dev / scale
        print(f"  {ev:30s}: val={val:7.4f}, dev={dev:7.4f}, Z={z:6.3f} (Reject? {z > 2.50})")

    # 2. Parameter Sweeps
    print("\n================================================================================")
    print("--- 2. Parameter Sweep: sigma_d (envelope decay length) Sweep ---")
    print("(Fixed: a=197, r0=38.7, A=200, p=2.30)")
    sigma_sweep = [350.0, 420.0, 480.0, 520.0, 560.0, 600.0, 655.0, 700.0]
    results_sigma = []
    for sig in sigma_sweep:
        t0 = time.time()
        d = make_cavity_design(sigma_d_nm=sig)
        ok, msg, sc, m = evaluate_design_ensemble(d)
        dt = time.time() - t0
        res = {
            "sigma_d": sig,
            "score": sc,
            "Vm_ensemble": m.get("Vm_lambda_n3"),
            "Vm_official": m.get("raw_predictions", {}).get("eat_eval_official", {}).get("Vm"),
            "Vm_e1": m.get("raw_predictions", {}).get("evaluator_e1_fdfd", {}).get("Vm"),
            "Vm_e2": m.get("raw_predictions", {}).get("evaluator_e2_coupled_mode", {}).get("Vm"),
            "Vm_e3": m.get("raw_predictions", {}).get("evaluator_e3_perturbation", {}).get("Vm"),
            "Vm_e4": m.get("raw_predictions", {}).get("evaluator_e4_gauss_bragg", {}).get("Vm"),
            "Q_ideal": m.get("Q_ideal"),
            "Q0_Q1": m.get("Q0_over_Q1"),
            "Gamma": m.get("Gamma_GaN"),
            "w_min": m.get("w_min_nm"),
            "dt": dt,
        }
        results_sigma.append(res)
        print(f"sigma_d={sig:5.1f} | SCORE={sc:8.6f} | Ens Vm={res['Vm_ensemble']:6.2f} (Off:{res['Vm_official']:5.2f}, E1:{res['Vm_e1']:5.2f}, E2:{res['Vm_e2']:5.2f}, E3:{res['Vm_e3']:5.2f}, E4:{res['Vm_e4']:5.2f}) | Q_id={res['Q_ideal']:7.1f} | Q0/Q1={res['Q0_Q1']:5.2f} | w_min={res['w_min']:5.2f} [{dt:.1f}s]")

    print("\n================================================================================")
    print("--- 3. Parameter Sweep: Displacement Amplitude A Sweep ---")
    print("(Fixed: a=197, r0=38.7, sigma_d=655, p=2.30)")
    A_sweep = [60.0, 100.0, 140.0, 170.0, 200.0, 230.0, 260.0]
    for a_amp in A_sweep:
        d = make_cavity_design(A_nm=a_amp)
        ok, msg, sc, m = evaluate_design_ensemble(d)
        raw = m.get("raw_predictions", {})
        print(f"A={a_amp:5.1f} | SCORE={sc:8.6f} | Ens Vm={m.get('Vm_lambda_n3'):6.2f} (Off:{raw.get('eat_eval_official',{}).get('Vm'):5.2f}, E1:{raw.get('evaluator_e1_fdfd',{}).get('Vm'):5.2f}, E2:{raw.get('evaluator_e2_coupled_mode',{}).get('Vm'):5.2f}, E3:{raw.get('evaluator_e3_perturbation',{}).get('Vm'):5.2f}) | Q_id={m.get('Q_ideal'):7.1f} | w_min={m.get('w_min_nm'):5.2f}")

    print("\n================================================================================")
    print("--- 4. Joint Sweep: Compact Mode Regimes (sigma_d in [400, 520], A in [100, 180]) ---")
    compact_configs = [
        (400.0, 120.0, 2.0),
        (420.0, 140.0, 2.0),
        (450.0, 150.0, 2.0),
        (480.0, 160.0, 2.1),
        (500.0, 160.0, 2.2),
        (520.0, 170.0, 2.2),
        (520.0, 145.0, 2.0),  # iter1_gaussian_v1 config
    ]
    for sig, a_amp, p_val in compact_configs:
        d = make_cavity_design(sigma_d_nm=sig, A_nm=a_amp, p_power=p_val)
        ok, msg, sc, m = evaluate_design_ensemble(d)
        raw = m.get("raw_predictions", {})
        print(f"sig={sig:5.1f}, A={a_amp:5.1f}, p={p_val:4.2f} | SCORE={sc:8.6f} | Ens Vm={m.get('Vm_lambda_n3'):6.2f} (Off:{raw.get('eat_eval_official',{}).get('Vm'):5.2f}, E1:{raw.get('evaluator_e1_fdfd',{}).get('Vm'):5.2f}, E2:{raw.get('evaluator_e2_coupled_mode',{}).get('Vm'):5.2f}, E3:{raw.get('evaluator_e3_perturbation',{}).get('Vm'):5.2f}) | Q_id={m.get('Q_ideal'):7.1f} | Q0/Q1={m.get('Q0_over_Q1'):5.2f} | w_min={m.get('w_min_nm'):5.2f}")

    print("\n================================================================================")
    print("--- 5. Hole Radius r0 & Lattice a Sweeps ---")
    r0_sweep = [35.0, 38.7, 42.0, 46.0, 50.0, 53.0]
    for r0_val in r0_sweep:
        d = make_cavity_design(r0_nm=r0_val)
        ok, msg, sc, m = evaluate_design_ensemble(d)
        raw = m.get("raw_predictions", {})
        print(f"r0={r0_val:4.1f} (w_min={m.get('w_min_nm', 0):5.2f}) | SCORE={sc:8.6f} | Ens Vm={m.get('Vm_lambda_n3'):6.2f} | Q_id={m.get('Q_ideal'):7.1f} | Q0/Q1={m.get('Q0_over_Q1'):5.2f} | Gamma={m.get('Gamma_GaN'):5.3f}")

    a_sweep = [186.0, 189.0, 192.0, 195.0, 197.0, 199.0]
    for a_val in a_sweep:
        d = make_cavity_design(a_nm=a_val)
        ok, msg, sc, m = evaluate_design_ensemble(d)
        raw = m.get("raw_predictions", {})
        print(f"a={a_val:5.1f} (a_eff={m.get('a_eff_nm', 0):5.2f}) | SCORE={sc:8.6f} | Ens Vm={m.get('Vm_lambda_n3'):6.2f} | Q_id={m.get('Q_ideal'):7.1f} | Q0/Q1={m.get('Q0_over_Q1'):5.2f} | Gamma={m.get('Gamma_GaN'):5.3f}")


if __name__ == "__main__":
    main()
