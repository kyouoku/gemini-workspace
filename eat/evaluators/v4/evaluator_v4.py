"""Unified Entry Point & Trust-Region Monitor for Next-Gen Evaluator v4.2 (`FR-EAT-01`..`04`, rev4)."""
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

from .gates import check_fabrication_gates, extract_geometry, extract_outer_boundary
from .grid_eps import build_grid_material, canonical_align_geometry
from .maxwell25d import PML_THICKNESS_UM, assemble_maxwell_operator, solve_raw_eigenpairs
from .perturb_mc import run_hybrid_mc, run_systematic_corners
from .rad3d import build_cavity_modes, compute_sidewall_participation, select_modes
from .scoring import TARGET_LAMBDA_NM, compute_v4_score
from .slab3d import LAMBDA_REF_NM, UM_SCALE, estimate_pitch_and_fill, resolve_regime, solve_slab3d

CALIBRATION_PATH = Path(__file__).resolve().parent / "calibration.json"
XY_PAD_UM = 0.45

DEFAULT_CALIBRATION: dict[str, Any] = {
    "version": "v4.2_uncalibrated",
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
    run_systematic: bool = True,
    sigma_pos_nm: float = 3.0,
    sigma_r_nm: float = 3.0,
    delta_r_sys_nm: float = 3.0,
    delta_t_sys_nm: float = 5.0,
    seed_offset: int = 0,
    regime: str | None = None,
    n_clad_top: float | None = None,
    n_clad_bot: float | None = None,
    sac_t_nm: float | None = None,
    ban_l3_core: bool | None = None,
    calibration: dict[str, Any] | None = None,
    shifts_nm: tuple[float, ...] = (440.0,),
    fallback_shifts_nm: tuple[float, ...] = (414.0, 470.0),
    k_eigs: int = 12,
    tol: float = 2.0e-4,
    max_eval_modes: int = 10,
) -> dict[str, Any]:
    """Full first-principles v4.2 evaluation returning standardized METRICS_JSON + SCORE (Fail-Closed)."""
    t0 = time.perf_counter()

    reg_name, nt, nb, st_nm = resolve_regime(regime, n_clad_top=n_clad_top, n_clad_bot=n_clad_bot, sac_t_nm=sac_t_nm)
    ok, gate_msg, geom_meta = check_fabrication_gates(design, regime=reg_name, ban_l3_core=ban_l3_core)
    if not ok:
        return {
            "SCORE": 0.0,
            "Q_ideal": 0.0,
            "Q_rad": 0.0,
            "Q_lat": 0.0,
            "Q_sub": 0.0,
            "Q_robust_sigma3": 0.0,
            "Q_sys_min": 0.0,
            "Q_worst": 0.0,
            "Q_retention": 0.0,
            "Vm_over_lambda_n_cubed": 0.0,
            "dVm_rel_sigma3nm": 1.0,
            "dVm_sys_max": 1.0,
            "cm_drift_over_a": 1.0,
            "Q0_over_Q1": 1.0,
            "Q0_over_Q1_sys_min": 1.0,
            "delta_lambda_nm": 0.0,
            "delta_lambda_sys_min": 0.0,
            "lambda0_nm": 0.0,
            "detuning_nm": 999.0,
            "Gamma_GaN": 0.0,
            "S_wall": 0.0,
            "w_min_nm": 0.0,
            "aspect_ratio": 0.0,
            "slab_shape": "invalid",
            "regime": reg_name,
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
    outer_boundary = extract_outer_boundary(design)
    holes_xy_nm = np.asarray([(x, y) for x, y, _ in holes_3], dtype=np.float64)
    radii_nm = np.asarray([r for _, _, r in holes_3], dtype=np.float64)
    holes_xy_nm, radii_nm = canonical_align_geometry(holes_xy_nm, radii_nm, outer_boundary=outer_boundary)

    # Normalize centered outer boundary after canonical_align_geometry
    aligned_ob = dict(outer_boundary)
    if aligned_ob["slab_shape"] == "disk":
        aligned_ob["center_nm"] = (0.0, 0.0)
    elif aligned_ob["slab_shape"] == "nanobeam":
        aligned_ob["center_nm"] = (0.0, 0.0)
        aligned_ob["angle_rad"] = 0.0

    _, f_air = estimate_pitch_and_fill(holes_xy_nm, r0_nm, outer_boundary=aligned_ob)
    c_eps_eff = float(cal_params.get("c_eps_eff", 1.0))
    slab = solve_slab3d(
        t_nm,
        f_air,
        LAMBDA_REF_NM,
        n_clad_top=nt,
        n_clad_bot=nb,
        c_eps_eff=c_eps_eff,
        sac_t_nm=st_nm,
    )

    shape = aligned_ob["slab_shape"]
    if shape == "nanobeam":
        L_x_um = float(aligned_ob["beam_length_nm"]) / UM_SCALE + 2.0 * (XY_PAD_UM + PML_THICKNESS_UM)
        L_y_um = float(aligned_ob["beam_width_nm"]) / UM_SCALE + 2.0 * (0.65 + PML_THICKNESS_UM)
        # Keep cell count comparable to square ng*ng while preserving <= 30 nm grid step
        target_h = 0.028 if ng >= 201 else 0.036
        ngx_use = min(381, max(ng, int(round(L_x_um / target_h))))
        if ngx_use % 2 == 0:
            ngx_use += 1
        h_use = L_x_um / float(ngx_use)
        ngy_use = max(55, int(round(L_y_um / h_use)))
        if ngy_use % 2 == 0:
            ngy_use += 1
        L_y_use = ngy_use * h_use
        mat = build_grid_material(
            holes_xy_nm,
            radii_nm,
            slab,
            ng=ngx_use,
            L_um=L_x_um,
            outer_boundary=aligned_ob,
            L_y_um=L_y_use,
            ngy=ngy_use,
        )
    else:
        if shape == "disk":
            max_r_um = float(aligned_ob["outer_radius_nm"]) / UM_SCALE
            L_um = 2.0 * (max(max_r_um, 1.85) + XY_PAD_UM + PML_THICKNESS_UM)
        else:
            cx0 = float(np.mean(holes_xy_nm[:, 0]))
            cy0 = float(np.mean(holes_xy_nm[:, 1]))
            max_r_um = float(np.max(np.hypot(holes_xy_nm[:, 0] - cx0, holes_xy_nm[:, 1] - cy0) + radii_nm)) / UM_SCALE
            L_um = 2.0 * (max(max_r_um, 2.05) + XY_PAD_UM + PML_THICKNESS_UM)
        mat = build_grid_material(holes_xy_nm, radii_nm, slab, ng=ng, L_um=L_um, outer_boundary=aligned_ob)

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

    modes = build_cavity_modes(
        raw_modes,
        mat,
        slab,
        pml_mask,
        cal_params,
        max_eval_modes=max_eval_modes,
        holes_xy_nm=holes_xy_nm,
        radii_nm=radii_nm,
    )
    sel = select_modes(modes, slab_shape=shape)
    primary = sel["primary"]

    if primary is None or not (math.isfinite(primary.Q_ideal) and math.isfinite(primary.Vm) and math.isfinite(primary.lambda_nm)):
        return {
            "SCORE": 0.0,
            "Q_ideal": 0.0,
            "Q_rad": 0.0,
            "Q_lat": 0.0,
            "Q_sub": 0.0,
            "Q_robust_sigma3": 0.0,
            "Q_sys_min": 0.0,
            "Q_worst": 0.0,
            "Q_retention": 0.0,
            "Vm_over_lambda_n_cubed": 0.0,
            "dVm_rel_sigma3nm": 1.0,
            "dVm_sys_max": 1.0,
            "cm_drift_over_a": 1.0,
            "Q0_over_Q1": 1.0,
            "Q0_over_Q1_sys_min": 1.0,
            "delta_lambda_nm": 0.0,
            "delta_lambda_sys_min": 0.0,
            "lambda0_nm": 0.0,
            "detuning_nm": 999.0,
            "Gamma_GaN": 0.0,
            "S_wall": 0.0,
            "w_min_nm": round(float(geom_meta["w_min_nm"]), 3),
            "aspect_ratio": round(float(geom_meta["aspect_ratio"]), 4),
            "slab_shape": shape,
            "regime": reg_name,
            "all_6_targets_met": False,
            "trust_region_status": "ood",
            "ood_distance": 99.0,
            "solver_converged": False,
            "elapsed_sec": round(time.perf_counter() - t0, 4),
            "peak_ram_mb": round(get_peak_ram_mb(), 2),
            "gate_ok": True,
            "error": "No valid physical mode found inside [380, 520] nm with pml_frac <= 0.50 (FR-GATE-05).",
        }

    # Compute S_wall once on the selected primary mode (saves 9/10 rim-interpolation overhead)
    primary.S_wall = compute_sidewall_participation(
        primary.ex_2d,
        primary.ey_2d,
        primary.dx_2d,
        primary.dy_2d,
        primary.u_2d * (~pml_mask),
        mat,
        holes_xy_nm=holes_xy_nm,
        radii_nm=radii_nm,
    )

    mc = run_hybrid_mc(
        primary,
        sel["neighbors"],
        holes_xy_nm,
        radii_nm,
        float(geom_meta["a_eff_nm"]),
        mat,
        slab,
        pml_mask,
        cal_params,
        n_mc=n_mc,
        n_direct_mc=n_direct_mc,
        sigma_pos_nm=sigma_pos_nm,
        sigma_r_nm=sigma_r_nm,
        seed_offset=seed_offset,
        ng=mat.ngx,
    )

    if run_systematic:
        sys_c = run_systematic_corners(
            primary,
            sel["secondary"],
            holes_xy_nm,
            radii_nm,
            t_nm,
            float(geom_meta["a_eff_nm"]),
            mat,
            slab,
            cal_params,
            delta_r_nm=delta_r_sys_nm,
            delta_t_nm=delta_t_sys_nm,
            nominal_q0_q1=float(sel["Q0_over_Q1"]),
            nominal_dlam_nm=float(sel["delta_lambda_nm"]),
        )
    else:
        sys_c = {
            "Q_sys_min": float(mc["Q_robust_sigma3"]),
            "dVm_sys_max": 0.0,
            "cm_drift_sys_max": 0.0,
            "Q0_over_Q1_sys_min": float(sel["Q0_over_Q1"]),
            "delta_lambda_sys_min": float(sel["delta_lambda_nm"]),
            "corners": {},
        }

    tr_status, ood_dist = compute_trust_region(f_air, primary.lambda_nm, primary.Vm, tr_cfg)
    detuning_nm = abs(primary.lambda_nm - TARGET_LAMBDA_NM)
    q_worst = min(float(mc["Q_robust_sigma3"]), float(sys_c["Q_sys_min"]))

    metrics: dict[str, Any] = {
        "Q_ideal": round(primary.Q_ideal, 3),
        "Q_rad": round(primary.Q_rad, 3),
        "Q_lat": round(primary.Q_lat, 3),
        "Q_sub": round(primary.Q_sub, 3),
        "Q_robust_sigma3": round(float(mc["Q_robust_sigma3"]), 3),
        "Q_sys_min": round(float(sys_c["Q_sys_min"]), 3),
        "Q_worst": round(q_worst, 3),
        "Q_retention": round(float(mc["Q_retention"]), 4),
        "Vm_over_lambda_n_cubed": round(primary.Vm, 4),
        "dVm_rel_sigma3nm": round(float(mc["dVm_rel_sigma3nm"]), 4),
        "dVm_sys_max": round(float(sys_c["dVm_sys_max"]), 4),
        "cm_drift_over_a": round(float(mc["cm_drift_over_a"]), 4),
        "cm_drift_sys_max": round(float(sys_c["cm_drift_sys_max"]), 4),
        "Q0_over_Q1": round(float(sel["Q0_over_Q1"]), 3),
        "Q0_over_Q1_sys_min": round(float(sys_c["Q0_over_Q1_sys_min"]), 3),
        "delta_lambda_nm": round(float(sel["delta_lambda_nm"]), 3),
        "delta_lambda_sys_min": round(float(sys_c["delta_lambda_sys_min"]), 3),
        "lambda0_nm": round(primary.lambda_nm, 3),
        "detuning_nm": round(detuning_nm, 3),
        "Gamma_GaN": round(primary.Gamma_GaN, 4),
        "S_wall": round(primary.S_wall, 4),
        "w_min_nm": round(float(geom_meta["w_min_nm"]), 3),
        "aspect_ratio": round(float(geom_meta["aspect_ratio"]), 4),
        "slab_shape": shape,
        "regime": reg_name,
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
        "ngx": int(mat.ngx),
        "ngy": int(mat.ngy),
        "n_mc": int(n_mc),
        "n_direct_mc": int(n_direct_mc),
        "run_systematic": bool(run_systematic),
        "systematic_corners": sys_c.get("corners", {}),
        "degeneracy_dim": int(sel["degeneracy_dim"]),
        "pair_split_nm": round(float(sel["pair_split_nm"]), 3),
        "Q0_over_Q1_distinct_multiplet": round(float(sel["Q0_over_Q1_distinct_multiplet"]), 3),
        "core650_frac": round(primary.core_frac, 4),
        "in_body_frac": round(primary.in_body_frac, 4),
        "pml_frac": round(primary.pml_frac, 5),
        "w_margin_nm": round(float(geom_meta["w_margin_nm"]), 3),
        "w_edge_min_nm": round(float(geom_meta["w_edge_min_nm"]), 3),
        "yield_margin_3sigma_nm": round(float(geom_meta["yield_margin_3sigma_nm"]), 3),
        "anderson_collapse_flag": bool(mc["anderson_collapse_flag"]),
        "dVm_rel_mean": round(float(mc["dVm_rel_mean"]), 4),
        "cm_drift_max": round(float(mc["cm_drift_max"]), 4),
        "raw_Q_rad": round(primary.q_rad_raw, 2),
        "raw_Q_lat": round(primary.q_lat_raw, 2),
        "raw_Vm": round(primary.vm_raw, 4),
        "gamma_xy_gan": round(primary.gamma_xy_gan, 4),
        "score_breakdown": breakdown,
        "calibration_version": cal_full.get("version", "v4.2_uncalibrated"),
    }

    del raw_modes, modes, mat
    gc.collect()
    return metrics
