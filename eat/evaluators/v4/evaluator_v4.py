"""Unified Entry Point & Trust-Region Monitor for Next-Gen Evaluator v4 (`FR-EAT-01`..`04`, `FR-CAL-04`, `NFR-06`)."""
from __future__ import annotations

import ctypes
import gc
import json
import math
import platform
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

from .gates import check_fabrication_gates, extract_geometry
from .grid_eps import build_grid_material, canonical_align_geometry
from .maxwell25d import PML_THICKNESS_UM, assemble_maxwell_operator, solve_raw_eigenpairs
from .perturb_mc import run_hybrid_mc
from .rad3d import build_cavity_modes, select_modes
from .scoring import TARGET_LAMBDA_NM, compute_v4_score
from .slab3d import LAMBDA_REF_NM, N_AIR, UM_SCALE, estimate_pitch_and_fill, solve_slab3d

CALIBRATION_PATH = Path(__file__).resolve().parent / "calibration.json"
XY_PAD_UM = 0.45

DEFAULT_CALIBRATION: dict[str, Any] = {
    "version": "v4.0_uncalibrated",
    "params": {
        "c_eps_eff": 1.0,
        "c_rad": 1.0,
        "c_lat": 1.0,
        "c_vm": 1.0,
        "c_clad": 1.5,
        "c_scat": 1.0,
    },
    "trust_region": {
        "f_air_min": 0.08,
        "f_air_max": 0.32,
        "lambda0_min_nm": 395.0,
        "lambda0_max_nm": 495.0,
        "vm_log_min": -0.35,
        "vm_log_max": 1.95,
    },
}


class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("PageFaultCount", ctypes.c_ulong),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def get_peak_ram_mb() -> float:
    """Measure process peak RSS in MB cleanly across Windows 64-bit & Linux."""
    if platform.system() == "Windows":
        try:
            k32 = ctypes.windll.kernel32
            k32.GetCurrentProcess.restype = ctypes.c_void_p
            k32.K32GetProcessMemoryInfo.argtypes = [
                ctypes.c_void_p,
                ctypes.POINTER(_PROCESS_MEMORY_COUNTERS),
                ctypes.c_ulong,
            ]
            k32.K32GetProcessMemoryInfo.restype = ctypes.c_int
            pmc = _PROCESS_MEMORY_COUNTERS()
            pmc.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS)
            if k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
                return float(pmc.PeakWorkingSetSize) / (1024.0 ** 2)
        except Exception:
            pass
    try:
        import resource

        return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) / 1024.0
    except Exception:
        return 0.0


def load_calibration(path: Path | None = None) -> dict[str, Any]:
    target = path or CALIBRATION_PATH
    if target.is_file():
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("params"), dict):
                return data
        except Exception as exc:
            print(f"[v4] WARN: Could not parse calibration {target}: {exc}", file=sys.stderr)
    return DEFAULT_CALIBRATION


def compute_trust_region(f_air: float, lambda0_nm: float, vm: float, tr_cfg: dict[str, float]) -> tuple[str, float]:
    """Compute normalized range distance outside the calibrated domain (`FR-CAL-04`)."""
    def _range_dist(val: float, lo: float, hi: float) -> float:
        span = max(hi - lo, 1.0e-6)
        if val < lo:
            return (lo - val) / span
        if val > hi:
            return (val - hi) / span
        return 0.0

    d_f = _range_dist(f_air, float(tr_cfg.get("f_air_min", 0.08)), float(tr_cfg.get("f_air_max", 0.32)))
    d_l = _range_dist(lambda0_nm, float(tr_cfg.get("lambda0_min_nm", 395.0)), float(tr_cfg.get("lambda0_max_nm", 495.0)))
    d_v = _range_dist(math.log10(max(vm, 0.05)), float(tr_cfg.get("vm_log_min", -0.35)), float(tr_cfg.get("vm_log_max", 1.95)))
    dist = math.sqrt(d_f * d_f + d_l * d_l + d_v * d_v)

    if dist <= 0.0:
        # Check if near margin (<10% of span from any wall -> boundary)
        near = (
            min(abs(f_air - tr_cfg.get("f_air_min", 0.08)), abs(tr_cfg.get("f_air_max", 0.32) - f_air))
            / max(tr_cfg.get("f_air_max", 0.32) - tr_cfg.get("f_air_min", 0.08), 1e-6)
            < 0.08
        )
        return ("boundary" if near else "in_domain"), 0.0
    if dist < 0.25:
        return "boundary", dist
    return "ood", dist


def evaluate_cavity_v4(
    design: dict[str, Any],
    *,
    ng: int = 201,
    n_mc: int = 16,
    n_direct_mc: int = 2,
    sigma_pos_nm: float = 3.0,
    sigma_r_nm: float = 3.0,
    seed_offset: int = 0,
    n_clad_top: float = N_AIR,
    n_clad_bot: float = N_AIR,
    calibration: dict[str, Any] | None = None,
    shifts_nm: tuple[float, ...] = (440.0,),
    fallback_shifts_nm: tuple[float, ...] = (414.0, 470.0),
    k_eigs: int = 12,
    tol: float = 2.0e-4,
    max_eval_modes: int = 10,
) -> dict[str, Any]:
    """Full first-principles v4 evaluation returning standardized METRICS_JSON + SCORE (Fail-Closed)."""
    t0 = time.perf_counter()

    ok, gate_msg, geom_meta = check_fabrication_gates(design)
    if not ok:
        return {
            "SCORE": 0.0,
            "Q_ideal": 0.0,
            "Q_rad": 0.0,
            "Q_lat": 0.0,
            "Q_robust_sigma3": 0.0,
            "Q_retention": 0.0,
            "Vm_over_lambda_n_cubed": 0.0,
            "dVm_rel_sigma3nm": 1.0,
            "cm_drift_over_a": 1.0,
            "Q0_over_Q1": 1.0,
            "delta_lambda_nm": 0.0,
            "lambda0_nm": 0.0,
            "detuning_nm": 999.0,
            "Gamma_GaN": 0.0,
            "w_min_nm": 0.0,
            "all_6_targets_met": False,
            "trust_region_status": "ood",
            "ood_distance": 99.0,
            "solver_converged": False,
            "elapsed_sec": round(time.perf_counter() - t0, 4),
            "peak_ram_mb": round(get_peak_ram_mb(), 2),
            "gate_ok": False,
            "gate_reason": gate_msg,
        }

    cal_full = calibration or load_calibration()
    cal_params = cal_full.get("params", DEFAULT_CALIBRATION["params"])
    tr_cfg = cal_full.get("trust_region", DEFAULT_CALIBRATION["trust_region"])

    t_nm, r0_nm, holes_3 = extract_geometry(design)
    holes_xy_nm = np.asarray([(x, y) for x, y, _ in holes_3], dtype=np.float64)
    radii_nm = np.asarray([r for _, _, r in holes_3], dtype=np.float64)
    holes_xy_nm, radii_nm = canonical_align_geometry(holes_xy_nm, radii_nm)

    _, f_air = estimate_pitch_and_fill(holes_xy_nm, r0_nm)
    c_eps_eff = float(cal_params.get("c_eps_eff", 1.0))
    slab = solve_slab3d(
        t_nm,
        f_air,
        LAMBDA_REF_NM,
        n_clad_top=n_clad_top,
        n_clad_bot=n_clad_bot,
        c_eps_eff=c_eps_eff,
    )

    cx0 = float(np.mean(holes_xy_nm[:, 0]))
    cy0 = float(np.mean(holes_xy_nm[:, 1]))
    max_r_um = float(np.max(np.hypot(holes_xy_nm[:, 0] - cx0, holes_xy_nm[:, 1] - cy0) + radii_nm)) / UM_SCALE
    L_um = 2.0 * (max(max_r_um, 2.05) + XY_PAD_UM + PML_THICKNESS_UM)

    mat = build_grid_material(holes_xy_nm, radii_nm, slab, ng=ng, L_um=L_um)
    L_op, pml_mask = assemble_maxwell_operator(mat, slab)
    raw_modes = solve_raw_eigenpairs(
        L_op,
        pml_mask,
        mat,
        k_eigs=k_eigs,
        shifts_nm=shifts_nm,
        fallback_shifts_nm=fallback_shifts_nm,
        tol=tol,
    )
    del L_op

    modes = build_cavity_modes(raw_modes, mat, slab, pml_mask, cal_params, max_eval_modes=max_eval_modes)
    sel = select_modes(modes)
    primary = sel["primary"]

    if primary is None or not (math.isfinite(primary.Q_ideal) and math.isfinite(primary.Vm) and math.isfinite(primary.lambda_nm)):
        return {
            "SCORE": 0.0,
            "Q_ideal": 0.0,
            "Q_rad": 0.0,
            "Q_lat": 0.0,
            "Q_robust_sigma3": 0.0,
            "Q_retention": 0.0,
            "Vm_over_lambda_n_cubed": 0.0,
            "dVm_rel_sigma3nm": 1.0,
            "cm_drift_over_a": 1.0,
            "Q0_over_Q1": 1.0,
            "delta_lambda_nm": 0.0,
            "lambda0_nm": 0.0,
            "detuning_nm": 999.0,
            "Gamma_GaN": 0.0,
            "w_min_nm": round(geom_meta["w_min_nm"], 3),
            "all_6_targets_met": False,
            "trust_region_status": "ood",
            "ood_distance": 99.0,
            "solver_converged": False,
            "elapsed_sec": round(time.perf_counter() - t0, 4),
            "peak_ram_mb": round(get_peak_ram_mb(), 2),
            "gate_ok": True,
            "error": "No valid physical mode found inside [380, 520] nm with pml_frac <= 0.50 (FR-GATE-05).",
        }

    mc = run_hybrid_mc(
        primary,
        sel["neighbors"],
        holes_xy_nm,
        radii_nm,
        geom_meta["a_eff_nm"],
        mat,
        slab,
        pml_mask,
        cal_params,
        n_mc=n_mc,
        n_direct_mc=n_direct_mc,
        sigma_pos_nm=sigma_pos_nm,
        sigma_r_nm=sigma_r_nm,
        seed_offset=seed_offset,
        ng=ng,
    )

    tr_status, ood_dist = compute_trust_region(f_air, primary.lambda_nm, primary.Vm, tr_cfg)
    detuning_nm = abs(primary.lambda_nm - TARGET_LAMBDA_NM)

    metrics: dict[str, Any] = {
        "Q_ideal": round(primary.Q_ideal, 3),
        "Q_rad": round(primary.Q_rad, 3),
        "Q_lat": round(primary.Q_lat, 3),
        "Q_robust_sigma3": round(mc["Q_robust_sigma3"], 3),
        "Q_retention": round(mc["Q_retention"], 4),
        "Vm_over_lambda_n_cubed": round(primary.Vm, 4),
        "dVm_rel_sigma3nm": round(mc["dVm_rel_sigma3nm"], 4),
        "cm_drift_over_a": round(mc["cm_drift_over_a"], 4),
        "Q0_over_Q1": round(sel["Q0_over_Q1"], 3),
        "delta_lambda_nm": round(sel["delta_lambda_nm"], 3),
        "lambda0_nm": round(primary.lambda_nm, 3),
        "detuning_nm": round(detuning_nm, 3),
        "Gamma_GaN": round(primary.Gamma_GaN, 4),
        "w_min_nm": round(geom_meta["w_min_nm"], 3),
        "trust_region_status": tr_status,
        "ood_distance": round(ood_dist, 4),
        "solver_converged": True,
    }
    score, breakdown = compute_v4_score(metrics)
    elapsed = time.perf_counter() - t0
    peak_ram = get_peak_ram_mb()

    metrics["all_6_targets_met"] = bool(breakdown["all_6_targets_met"])
    metrics["elapsed_sec"] = round(elapsed, 4)
    metrics["peak_ram_mb"] = round(peak_ram, 2)
    metrics["SCORE"] = round(score, 6)
    metrics["gate_ok"] = True
    metrics["diagnostics"] = {
        "ng": int(ng),
        "n_mc": int(n_mc),
        "n_direct_mc": int(n_direct_mc),
        "degeneracy_dim": int(sel["degeneracy_dim"]),
        "pair_split_nm": round(sel["pair_split_nm"], 3),
        "Q0_over_Q1_distinct_multiplet": round(sel["Q0_over_Q1_distinct_multiplet"], 3),
        "core650_frac": round(primary.core_frac, 4),
        "pml_frac": round(primary.pml_frac, 5),
        "w_margin_nm": round(geom_meta["w_margin_nm"], 3),
        "yield_margin_3sigma_nm": round(geom_meta["yield_margin_3sigma_nm"], 3),
        "anderson_collapse_flag": bool(mc["anderson_collapse_flag"]),
        "dVm_rel_mean": round(mc["dVm_rel_mean"], 4),
        "cm_drift_max": round(mc["cm_drift_max"], 4),
        "raw_Q_rad": round(primary.q_rad_raw, 2),
        "raw_Q_lat": round(primary.q_lat_raw, 2),
        "raw_Vm": round(primary.vm_raw, 4),
        "gamma_xy_gan": round(primary.gamma_xy_gan, 4),
        "score_breakdown": breakdown,
        "calibration_version": cal_full.get("version", "v4.0_uncalibrated"),
    }

    del raw_modes, modes, mat
    gc.collect()
    return metrics
