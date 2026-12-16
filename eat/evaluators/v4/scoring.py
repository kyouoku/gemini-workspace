"""C1-Smooth Staged Minimax Objective & Composite Scoring Function (`FR-SCORE-01`..`06`, rev4 / v4.2).

rev4 Key Fixes:
- Eliminates the `f_retention` multiplicative penalty that caused higher `Q_ideal` to lower SCORE.
- Optimizes worst-case `Q_worst = min(Q_robust_sigma3, Q_sys_min)` across random disorder (P20)
  and systematic process-bias corners (`dr_global = +-3 nm`, `dt = +-5 nm`).
- Relaxed high-Q compression (`log10 + sqrt` hybrid) so large Q breakthroughs dominate decimal tweaks.
- Enforces single-mode & stability minimax across both nominal and systematic corners.
- Uses rev4 `Gamma_GaN` tiered reward (0.75 gate / 0.80 full) + soft `S_wall` sidewall regularization.
"""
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
    """Globally C1-smooth Vm reward (broad plateau inside [1.5, 5.0] to discourage micro-tuning Vm)."""
    v = max(float(vm), 0.0)
    if v < 1.5:
        t = v / 1.5
        return 0.20 + 0.80 * (3.0 * t * t - 2.0 * t * t * t)
    if v <= 5.0:
        u = (v - 1.5) / 3.5
        # C^infty polynomial u^2*(1-u)^3 normalized to peak 1.0 at u=0.4 (Vm=2.90), exact g'(0)=g'(1)=0
        g = (u * u * ((1.0 - u) ** 3)) / 0.03456
        return 1.00 + 0.08 * g
    w = (v - 5.0) / 8.0
    return 0.20 + 0.80 / (1.0 + w * w)


def compute_v4_score(metrics: dict[str, Any]) -> tuple[float, dict[str, Any]]:
    """Compute v4.2 Minimax composite SCORE cleanly & monotonically from physical observables."""
    q_ideal = max(float(metrics.get("Q_ideal", 0.0)), 0.0)
    q_robust = max(float(metrics.get("Q_robust_sigma3", 0.0)), 0.0)
    q_sys_min = max(float(metrics.get("Q_sys_min", q_robust)), 0.0)
    q_worst = min(q_robust, q_sys_min)

    vm = max(float(metrics.get("Vm_over_lambda_n_cubed", 0.0)), 0.0)
    dvm = max(float(metrics.get("dVm_rel_sigma3nm", 1.0)), 0.0)
    dvm_sys = max(float(metrics.get("dVm_sys_max", 0.0)), 0.0)
    dvm_worst = max(dvm, dvm_sys)

    drift = max(float(metrics.get("cm_drift_over_a", 1.0)), 0.0)
    drift_sys = max(float(metrics.get("cm_drift_sys_max", 0.0)), 0.0)
    drift_worst = max(drift, drift_sys)

    q_ratio = max(float(metrics.get("Q0_over_Q1", 1.0)), 1.0)
    q_ratio_sys = max(float(metrics.get("Q0_over_Q1_sys_min", q_ratio)), 1.0)
    q_ratio_worst = min(q_ratio, q_ratio_sys)

    dlam = max(float(metrics.get("delta_lambda_nm", 0.0)), 0.0)
    dlam_sys = max(float(metrics.get("delta_lambda_sys_min", dlam)), 0.0)
    dlam_worst = min(dlam, dlam_sys)

    gamma = min(max(float(metrics.get("Gamma_GaN", 0.0)), 0.0), 1.0)
    lambda0_nm = float(metrics.get("lambda0_nm", TARGET_LAMBDA_NM))
    detuning_nm = abs(lambda0_nm - TARGET_LAMBDA_NM)
    s_wall = max(float(metrics.get("S_wall", 0.0)), 0.0)

    # 1. Monotonic Q block (ZERO retention-inversion penalty; strong reward for true Q_worst breakthroughs)
    f_q_ideal = math.log10(1.0 + q_ideal / 50.0)
    f_q_worst = math.log10(1.0 + q_worst / 50.0) + 0.35 * math.sqrt(q_worst / 15000.0)
    f_q_block = 0.25 * f_q_ideal + 0.75 * f_q_worst

    # 2. Mode volume sweet-spot reward
    f_vm = _f_mode_volume(vm)

    # 3. Random + systematic perturbation stability
    f_dvm = 1.0 if dvm_worst <= 0.20 else (0.15 + 0.85 * math.exp(-((dvm_worst - 0.20) / 0.22) ** 2))
    f_drift = 1.0 if drift_worst <= 0.50 else (0.15 + 0.85 * math.exp(-((drift_worst - 0.50) / 0.35) ** 2))
    f_stability = f_dvm * f_drift

    # 4. Single-mode suppression (nominal + systematic corners -> eliminates knife-edge cliffs)
    f_ratio = 0.20 + 0.85 * (1.0 - math.exp(-max(q_ratio_worst - 1.0, 0.0) / 3.0))
    f_dlam = 0.20 + 0.85 * (1.0 - math.exp(-dlam_worst / 2.5))
    f_single_mode = f_ratio * f_dlam

    # 5. Tiered dielectric confinement (0.75 mandatory gate, >= 0.80 full reward)
    if gamma >= 0.80:
        f_gamma = 1.0 + 0.12 * ((gamma - 0.80) / 0.20)
    elif gamma >= 0.75:
        f_gamma = 0.90 + 0.10 * ((gamma - 0.75) / 0.05)
    else:
        f_gamma = 0.20 + 0.70 * ((gamma / 0.75) ** 2)

    # 6. Wavelength detuning & etched-sidewall field participation soft regularization
    f_lambda = _f_wavelength_staged(lambda0_nm)
    f_swall = 1.0 / (1.0 + 0.12 * max(s_wall - 1.5, 0.0))

    # Tier-2 stretch milestone (all rev4 targets met across random & systematic corners)
    all_6_targets_met = bool(
        q_ideal >= 5.0e4
        and q_worst >= 1.5e4
        and (1.5 <= vm <= 5.0)
        and dvm_worst <= 0.20
        and drift_worst <= 0.50
        and q_ratio_worst >= 5.0
        and dlam_worst >= 3.0
        and gamma >= 0.80
        and detuning_nm <= 5.0
    )
    milestone = 1.25 if all_6_targets_met else 1.0

    score = 0.60 * f_q_block * f_vm * f_stability * f_single_mode * f_gamma * f_lambda * f_swall * milestone
    breakdown = {
        "all_6_targets_met": all_6_targets_met,
        "Q_worst": round(q_worst, 3),
        "f_q_block": round(f_q_block, 4),
        "f_vm": round(f_vm, 4),
        "f_stability": round(f_stability, 4),
        "f_single_mode": round(f_single_mode, 4),
        "f_gamma": round(f_gamma, 4),
        "f_lambda": round(f_lambda, 4),
        "f_swall": round(f_swall, 4),
    }
    return float(score), breakdown
