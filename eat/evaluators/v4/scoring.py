"""C1-Smooth Staged Objective & Composite Scoring Function (`FR-SCORE-01`..`FR-SCORE-05`)."""
from __future__ import annotations

import math
from typing import Any

TARGET_LAMBDA_NM = 440.0


def _f_wavelength_staged(lambda0_nm: float) -> float:
    """3-zone C1-smooth staged wavelength detuning multiplier around 440.0 nm."""
    delta = abs(float(lambda0_nm) - TARGET_LAMBDA_NM)
    if delta <= 5.0:
        return 1.0
    if delta <= 15.0:
        return 0.875 + 0.125 * math.cos(math.pi * (delta - 5.0) / 10.0)
    return 0.05 + 0.70 * math.exp(-(((delta - 15.0) / 22.0) ** 2))


def _f_mode_volume(vm: float) -> float:
    """Globally C1-smooth single-peaked Vm reward (optimal core inside [1.5, 5.0], peak ~2.6)."""
    v = max(float(vm), 0.0)
    if v < 1.5:
        t = v / 1.5
        return 0.20 + 0.80 * (3.0 * t * t - 2.0 * t * t * t)
    if v <= 5.0:
        u = (v - 1.5) / 3.5
        # C^infty polynomial u^2*(1-u)^3 normalized to peak 1.0 at u=0.4 (Vm=2.90), exact g'(0)=g'(1)=0
        g = (u * u * ((1.0 - u) ** 3)) / 0.03456
        return 1.00 + 0.14 * g
    w = (v - 5.0) / 8.0
    return 0.20 + 0.80 / (1.0 + w * w)


def compute_v4_score(metrics: dict[str, Any]) -> tuple[float, dict[str, Any]]:
    """Compute v4 composite SCORE cleanly & monotonically from physical observables."""
    q_ideal = max(float(metrics.get("Q_ideal", 0.0)), 0.0)
    q_robust = max(float(metrics.get("Q_robust_sigma3", 0.0)), 0.0)
    q_ret = min(max(float(metrics.get("Q_retention", 0.0)), 0.0), 1.0)
    vm = max(float(metrics.get("Vm_over_lambda_n_cubed", 0.0)), 0.0)
    dvm = max(float(metrics.get("dVm_rel_sigma3nm", 1.0)), 0.0)
    drift = max(float(metrics.get("cm_drift_over_a", 1.0)), 0.0)
    q_ratio = max(float(metrics.get("Q0_over_Q1", 1.0)), 1.0)
    dlam = max(float(metrics.get("delta_lambda_nm", 0.0)), 0.0)
    gamma = min(max(float(metrics.get("Gamma_GaN", 0.0)), 0.0), 1.0)
    lambda0_nm = float(metrics.get("lambda0_nm", TARGET_LAMBDA_NM))
    detuning_nm = abs(lambda0_nm - TARGET_LAMBDA_NM)

    # Strictly positive gradient at ALL Q > 0 (eliminates v3.1 flat floor for Q <= 120)
    f_q_ideal = math.log10(1.0 + q_ideal / 50.0)
    f_q_robust = math.log10(1.0 + q_robust / 50.0)
    f_retention = 0.50 + 0.70 * (1.0 - math.exp(-q_ret / 0.25))
    f_q_block = (0.35 * f_q_ideal + 0.65 * f_q_robust) * f_retention

    f_vm = _f_mode_volume(vm)

    # Smooth monotonic perturbation stability & single-mode & confinement terms
    f_dvm = 1.0 if dvm <= 0.20 else (0.15 + 0.85 * math.exp(-((dvm - 0.20) / 0.25) ** 2))
    f_drift = 1.0 if drift <= 0.50 else (0.15 + 0.85 * math.exp(-((drift - 0.50) / 0.40) ** 2))
    f_stability = f_dvm * f_drift

    f_ratio = 0.20 + 0.90 * (1.0 - math.exp(-max(q_ratio - 1.0, 0.0) / 3.5))
    f_dlam = 0.25 + 0.80 * (1.0 - math.exp(-dlam / 3.0))
    f_single_mode = f_ratio * f_dlam

    if gamma >= 0.80:
        f_gamma = 1.0 + 0.15 * ((gamma - 0.80) / 0.20)
    else:
        f_gamma = 0.20 + 0.80 * ((gamma / 0.80) ** 2)

    f_lambda = _f_wavelength_staged(lambda0_nm)

    all_6_targets_met = bool(
        q_ideal >= 5.0e4
        and q_robust >= 1.5e4
        and q_ret >= 0.30
        and (1.5 <= vm <= 5.0)
        and dvm <= 0.20
        and drift <= 0.50
        and q_ratio >= 5.0
        and dlam >= 3.0
        and gamma >= 0.80
        and detuning_nm <= 5.0
    )
    milestone = 1.25 if all_6_targets_met else 1.0

    score = 0.60 * f_q_block * f_vm * f_stability * f_single_mode * f_gamma * f_lambda * milestone
    breakdown = {
        "all_6_targets_met": all_6_targets_met,
        "f_q_block": round(f_q_block, 4),
        "f_vm": round(f_vm, 4),
        "f_stability": round(f_stability, 4),
        "f_single_mode": round(f_single_mode, 4),
        "f_gamma": round(f_gamma, 4),
        "f_lambda": round(f_lambda, 4),
    }
    return float(score), breakdown
