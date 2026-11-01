#!/usr/bin/env python3
"""Evaluation helper and param-sweep infrastructure for Bichromatic_Core_Compressor."""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

# Add eat and repo to sys.path
eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
if str(eat_dir) not in sys.path:
    sys.path.insert(0, str(eat_dir))
if str(repo_dir) not in sys.path:
    sys.path.insert(0, str(repo_dir))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_bichromatic_cavity(
    # Inner localized core parameters
    A_in: float = 0.0,
    sigmax_in: float = 300.0,
    sigmay_in: float = 275.0,
    p_in: float = 2.0,
    # Outer adiabatic core parameters
    A_out_core: float = 168.50,
    sigmax_out: float = 538.20,
    sigmay_out: float = 493.40,
    p_out_core: float = 2.20,
    # Intermediate dipole sink parameters (locked per charter)
    rs_in: float = 705.0,
    ss_in: float = 130.0,
    alpha_in: float = -0.228,
    # Decoupled 4th-order outer conduit parameters (locked per charter)
    A_conduit: float = -96.00,
    r_out_conduit: float = 1450.0,
    s_out_conduit: float = 230.0,
    p_out_conduit: float = 1.92,
    p_theta: float = 4.0,
    # Global lattice and slab parameters (locked per charter)
    a_nm: float = 195.340,
    r0_nm: float = 39.28,
    t_nm: float = 150.5,
    max_radius_nm: float = 2000.0,
    name: str = "bichromatic_test",
) -> dict[str, Any]:
    holes: list[tuple[float, float]] = []
    n_rings = 12

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                # 1. Bichromatic two-tier core envelope
                # Inner steep localized well
                if A_in != 0.0:
                    s_in = math.hypot(x0 / sigmax_in, y0 / sigmay_in)
                    u_in = A_in * s_in * math.exp(-(s_in ** p_in))
                else:
                    u_in = 0.0

                # Outer gentle adiabatic Gaussian Fourier decay
                s_out = math.hypot(x0 / sigmax_out, y0 / sigmay_out)
                u_out_core = A_out_core * s_out * math.exp(-(s_out ** p_out_core))

                u_core = u_in + u_out_core

                # 2. Intermediate dipole mode sink (cos^2 theta)
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Decoupled outer directional conduit with cos^4(theta) angular selectivity
                cos4_theta = (cos2_theta) ** (p_theta / 2.0)
                s_o = (r0 - r_out_conduit) / s_out_conduit
                u_conduit = A_conduit * cos4_theta * math.exp(-(abs(s_o) ** p_out_conduit))

                # Total radial displacement (pure radial, zero azimuthal shear)
                u_total = u1 + u_conduit
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "A_in": A_in,
            "sigmax_in": sigmax_in,
            "sigmay_in": sigmay_in,
            "p_in": p_in,
            "A_out_core": A_out_core,
            "sigmax_out": sigmax_out,
            "sigmay_out": sigmay_out,
            "p_out_core": p_out_core,
            "rs_in": rs_in,
            "ss_in": ss_in,
            "alpha_in": alpha_in,
            "A_conduit": A_conduit,
            "r_out_conduit": r_out_conduit,
            "s_out_conduit": s_out_conduit,
            "p_out_conduit": p_out_conduit,
            "p_theta": p_theta,
        },
    }


def evaluate_candidate(cand: dict[str, Any]) -> tuple[bool, str, float, dict[str, Any]]:
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return False, msg, 0.0, {}
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_dir, official_eval_fn=official_eval.evaluate_surrogate
    )
    return True, "OK", score, metrics


if __name__ == "__main__":
    t0 = time.time()
    # Baseline check: A_in = 0.0 should exactly match 0.713227
    cand = make_bichromatic_cavity(A_in=0.0, name="baseline_check")
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    print(f"ok={ok}, msg={msg}, score={score:.6f}, time={dt:.2f}s")
    print(f"Vm={metrics.get('Vm_lambda_n3')}, Q_ideal={metrics.get('Q_ideal')}, Q0/Q1={metrics.get('Q0_over_Q1')}, w_min={metrics.get('w_min_nm')}, r_cm/a={metrics.get('cm_drift_over_a')}")
