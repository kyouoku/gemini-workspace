#!/usr/bin/env python3
"""Peak Explorer for Confinement Slab Specialist.
Explores the neighborhood of A=182.0, p=1.521, sigma_d=502-506, r0=39.10-39.25, t=150.0-150.5.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import predict

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cand(a_nm=197.0, r0_nm=39.20, t_nm=150.0, p=1.521, sigma_d=502.0, A=182.0, R_max_nm=1650.0):
    n_rings = 12
    holes = []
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
        "name": f"peak_cand_A{A:.1f}_p{p:.3f}_s{sigma_d:.0f}_r{r0_nm:.2f}_t{t_nm:.1f}",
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


def main():
    print("=" * 80)
    print("Peak Explorer: Neighborhood of A=182.0, p in [1.519, 1.523], s in [502, 506], r0 in [39.15, 39.25]")
    print("=" * 80)
    best_cand = None
    best_score = -1.0
    best_metrics = None

    for s in [501.0, 502.0, 503.0, 504.0, 505.0]:
        for p in [1.519, 1.521, 1.523]:
            for r0 in [39.15, 39.20, 39.25]:
                for t in [150.0, 150.3]:
                    cand = make_cand(A=182.0, p=p, sigma_d=s, r0_nm=r0, t_nm=t)
                    res = predict(cand, n_mc=8)
                    sc = res["SCORE"]
                    drift = res["cm_drift_over_a"]
                    q_ret = res["Q_retention"]
                    w_min = res["diagnostics"]["w_min_nm"]
                    if drift <= 0.40 and q_ret >= 0.30 and w_min >= 50.0 and sc > best_score:
                        best_score = sc
                        best_cand = cand
                        best_metrics = res
                    if sc >= 0.1730:
                        print(f"s={s:.0f}, p={p:.3f}, r0={r0:.2f}, t={t:.1f} | SCORE={sc:8.6f} | Q_id={res['Q_ideal']:7.1f} | Q_rob={res['Q_robust_sigma3']:7.1f} | Q_ret={q_ret:6.4f} | drift={drift:6.4f} | w_min={w_min:5.2f}")

    print("\n" + "=" * 80)
    print(f"TOP CANDIDATE: SCORE = {best_score:.6f}")
    print(f"Params: {best_cand['params']}")
    print(f"Metrics: Q_id={best_metrics['Q_ideal']}, Q_rob={best_metrics['Q_robust_sigma3']}, Q_ret={best_metrics['Q_retention']}, drift={best_metrics['cm_drift_over_a']}, Gamma={best_metrics['Gamma_GaN']}, Vm={best_metrics['Vm_over_lambda_n_cubed']}")
    print("=" * 80)


if __name__ == "__main__":
    main()
