#!/usr/bin/env python3
"""Evaluation helper and param-sweep infrastructure for Core_Volume_Compressor."""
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


def make_cavity(
    sigmay: float = 493.40,
    rs_in: float = 725.0,
    alpha_in: float = -0.220,
    r0_nm: float = 39.20,
    sigmax: float = 538.20,
    A_core: float = 168.50,
    p_core: float = 2.20,
    ss_in: float = 130.0,
    A_out: float = -94.85,
    r_out: float = 1450.0,
    s_out: float = 230.0,
    p_out: float = 1.92,
    a_nm: float = 195.340,
    t_nm: float = 150.5,
    max_radius_nm: float = 2000.0,
    name: str = "core_test",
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
                # 1. Core anisotropic envelope
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))

                # 2. Intermediate dipole mode sink (cos^2 theta)
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Decoupled outer directional conduit with cos^4(theta) angular selectivity
                cos4_theta = cos2_theta * cos2_theta
                s_o = (r0 - r_out) / s_out
                u_out = A_out * cos4_theta * math.exp(-(abs(s_o) ** p_out))

                # Total radial displacement (pure radial, zero azimuthal shear)
                u_total = u1 + u_out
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
    cand = make_cavity(name="baseline_reproduce")
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    print(f"ok={ok}, msg={msg}, score={score:.6f}, time={dt:.2f}s")
    print(f"Vm={metrics.get('Vm_lambda_n3')}, Q_ideal={metrics.get('Q_ideal')}, Q0/Q1={metrics.get('Q0_over_Q1')}, w_min={metrics.get('w_min_nm')}, r_cm/a={metrics.get('cm_drift_over_a')}")
