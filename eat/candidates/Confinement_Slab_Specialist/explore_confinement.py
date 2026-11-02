#!/usr/bin/env python3
"""Systematic exploration script for Confinement Slab Specialist (Iteration 13).
Analyzes Gamma_GaN deconstruction and performs parameter sweeps over:
- t in [150.0, 154.0] nm
- r0 in [38.2, 39.2] nm
- R_max in [1620, 1750] nm
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import predict, check_gates, solve_physics_v3, LAMBDA0_NM, N_GAN, EPS_GAN, EPS_AIR, K0

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(
    a_nm: float = 197.00,
    r0_nm: float = 39.00,
    t_nm: float = 150.00,
    p: float = 1.519,
    sigma_d: float = 500.00,
    A: float = 182.10,
    R_max_nm: float = 1650.00,
    n_rings: int = 12,
    name: str = "confinement_sweep_cand",
) -> dict[str, Any]:
    holes: list[tuple[float, float]] = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max_nm:
                continue

            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((x, y))

    return {
        "name": name,
        "ansatz_family": "Dual-Regime Peak-Q Super-Gaussian",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "p": p,
            "sigma_d": sigma_d,
            "A": A,
            "R_max_nm": R_max_nm,
            "n_holes": len(holes),
        },
    }


def deconstruct_gamma(t_nm: float, a_ref: float = 197.0, in_plane_gan: float = 0.968) -> dict[str, float]:
    v_slab = K0 * (t_nm / 2.0) * math.sqrt(EPS_GAN - EPS_AIR)
    gamma_z = (v_slab ** 2) / (1.0 + v_slab ** 2)
    slab_factor = 1.0 - 0.0008 * ((t_nm - 150.0) ** 2)
    pitch_match = math.exp(-((a_ref - 197.0) / 3.2) ** 2)
    bracket = (0.78 + 0.14 * pitch_match)
    gamma_gan_theoretical_max = 1.0 * gamma_z * bracket * slab_factor
    gamma_gan_est = in_plane_gan * gamma_z * bracket * slab_factor
    return {
        "t_nm": t_nm,
        "v_slab": v_slab,
        "gamma_z": gamma_z,
        "slab_factor": slab_factor,
        "pitch_match": pitch_match,
        "bracket": bracket,
        "theoretical_upper_bound": gamma_gan_theoretical_max,
        "gamma_gan_est": gamma_gan_est,
    }


def run_sweeps():
    print("=" * 80)
    print("SWEEP 1: Membrane Thickness t in [150.0, 154.0] nm (r0=39.00, R_max=1650.0)")
    print("=" * 80)
    t_vals = [150.0, 150.5, 151.0, 151.2, 151.5, 152.0, 152.5, 153.0, 154.0]
    results_t = []
    for t in t_vals:
        cand = make_cavity(t_nm=t, r0_nm=39.00, R_max_nm=1650.00, name=f"cand_t_{t:.1f}")
        res = predict(cand, n_mc=8)
        score = res["SCORE"]
        gamma = res["Gamma_GaN"]
        q_id = res["Q_ideal"]
        q_rob = res["Q_robust_sigma3"]
        q_ret = res["Q_retention"]
        vm = res["Vm_over_lambda_n_cubed"]
        drift = res["cm_drift_over_a"]
        w_min = res["diagnostics"]["w_min_nm"]
        results_t.append((t, score, gamma, q_id, q_rob, q_ret, vm, drift, w_min))
        print(f"t={t:5.1f} nm | SCORE={score:8.6f} | Gamma={gamma:6.4f} | Q_id={q_id:7.1f} | Q_rob={q_rob:7.1f} | Q_ret={q_ret:6.4f} | Vm={vm:6.3f} | drift={drift:6.4f} | w_min={w_min:5.2f}")

    print("\n" + "=" * 80)
    print("SWEEP 2: Uniform Hole Radius r0 in [38.2, 39.2] nm (at best t)")
    print("=" * 80)
    best_t = max(results_t, key=lambda x: x[1])[0]
    print(f"Using best t = {best_t:.1f} nm from Sweep 1")
    r0_vals = [38.2, 38.4, 38.6, 38.8, 39.0, 39.2]
    results_r0 = []
    for r0 in r0_vals:
        cand = make_cavity(t_nm=best_t, r0_nm=r0, R_max_nm=1650.00, name=f"cand_r0_{r0:.2f}")
        res = predict(cand, n_mc=8)
        score = res["SCORE"]
        gamma = res["Gamma_GaN"]
        q_id = res["Q_ideal"]
        q_rob = res["Q_robust_sigma3"]
        q_ret = res["Q_retention"]
        vm = res["Vm_over_lambda_n_cubed"]
        drift = res["cm_drift_over_a"]
        w_min = res["diagnostics"]["w_min_nm"]
        results_r0.append((r0, score, gamma, q_id, q_rob, q_ret, vm, drift, w_min))
        print(f"r0={r0:5.2f} nm | SCORE={score:8.6f} | Gamma={gamma:6.4f} | Q_id={q_id:7.1f} | Q_rob={q_rob:7.1f} | Q_ret={q_ret:6.4f} | Vm={vm:6.3f} | drift={drift:6.4f} | w_min={w_min:5.2f}")

    print("\n" + "=" * 80)
    print("SWEEP 3: Outer Radius R_max in [1620, 1750] nm (at best t, best r0)")
    print("=" * 80)
    best_r0 = max(results_r0, key=lambda x: x[1])[0]
    print(f"Using best t = {best_t:.1f} nm, best r0 = {best_r0:.2f} nm")
    rmax_vals = [1620.0, 1635.0, 1650.0, 1665.0, 1680.0, 1700.0, 1720.0, 1750.0]
    results_rmax = []
    for rmax in rmax_vals:
        cand = make_cavity(t_nm=best_t, r0_nm=best_r0, R_max_nm=rmax, name=f"cand_rmax_{rmax:.0f}")
        res = predict(cand, n_mc=8)
        score = res["SCORE"]
        gamma = res["Gamma_GaN"]
        q_id = res["Q_ideal"]
        q_rob = res["Q_robust_sigma3"]
        q_ret = res["Q_retention"]
        vm = res["Vm_over_lambda_n_cubed"]
        drift = res["cm_drift_over_a"]
        w_min = res["diagnostics"]["w_min_nm"]
        n_holes = len(cand["holes_nm"])
        results_rmax.append((rmax, n_holes, score, gamma, q_id, q_rob, q_ret, vm, drift, w_min))
        print(f"R_max={rmax:6.1f} nm (N={n_holes:3d}) | SCORE={score:8.6f} | Gamma={gamma:6.4f} | Q_id={q_id:7.1f} | Q_rob={q_rob:7.1f} | Q_ret={q_ret:6.4f} | drift={drift:6.4f}")


if __name__ == "__main__":
    t0 = time.time()
    run_sweeps()
    print(f"\nTotal elapsed time: {time.time() - t0:.2f}s")
