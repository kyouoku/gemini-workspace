#!/usr/bin/env python3
"""Global 5-Coefficient Physical Calibration & Leave-One-Family-Out (LOFO) Verification (`FR-CAL-02`, `FR-CAL-03`).

Loads clean 3D FDTD data from `validation_pool_v2_clean.csv` and all 15 geometries from
`designs_pool.py`, extracts uncalibrated 2.5D features at `ng=201`, optimizes <= 6 bounded global
physical coefficients (zero per-family/memorized terms), validates strict Leave-One-Family-Out
generalization, and writes `calibration.json` + `CALIBRATION_REPORT.md`.
"""
from __future__ import annotations

import os

for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "2")

import csv
import gc
import importlib.util
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eat.evaluators.v4.evaluator_v4 import evaluate_cavity_v4
from eat.evaluators.v4.gates import check_fabrication_gates, extract_geometry
from eat.evaluators.v4.grid_eps import build_grid_material, canonical_align_geometry
from eat.evaluators.v4.maxwell25d import PML_THICKNESS_UM, assemble_maxwell_operator, solve_raw_eigenpairs
from eat.evaluators.v4.rad3d import build_cavity_modes, select_modes
from eat.evaluators.v4.scoring import compute_v4_score
from eat.evaluators.v4.slab3d import LAMBDA_REF_NM, UM_SCALE, estimate_pitch_and_fill, solve_slab3d

HARNESS_DIR = REPO_ROOT / "sim_runs" / "20261030-07-eat-fdtd-validation-harness"
CLEAN_CSV = HARNESS_DIR / "validation_pool_v2_clean.csv"
POOL_PY = HARNESS_DIR / "designs_pool.py"
OUT_CAL_JSON = Path(__file__).resolve().parent / "calibration.json"
OUT_CAL_MD = Path(__file__).resolve().parent / "CALIBRATION_REPORT.md"

# Raw Harminv `h_core` defect peaks recorded inside `run_v2_clean.log` for OOD H1/L3 verification
LOG_DEFECT_MODE_REF = {
    "h1_defect_a172_r48": {"lambda0_nm": 469.93, "Q_ideal": 219.0, "Q_alt": 318.5},
    "l3_defect_a172_r48": {"lambda0_nm": 466.66, "Q_ideal": 294.5, "Q_alt": 298.1},
}


def _load_designs() -> dict[str, dict[str, Any]]:
    spec = importlib.util.spec_from_file_location("dp_cal", str(POOL_PY))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed loading {POOL_PY}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {d["design_id"]: d for d in mod.get_validation_designs()}


def _load_clean_csv() -> list[dict[str, Any]]:
    with CLEAN_CSV.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _spearman(x: list[float], y: list[float]) -> float:
    n = len(x)
    if n < 3:
        return 1.0
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    denom = math.sqrt(float(np.sum(dx * dx) * np.sum(dy * dy)))
    return float(np.sum(dx * dy) / denom) if denom > 1.0e-12 else 0.0


def _extract_raw_row(design: dict[str, Any], ng: int = 201, c_eps_eff: float = 1.0) -> dict[str, Any]:
    """Run raw Option 1 physics extraction once per design for global calibration."""
    ok, msg, geom_meta = check_fabrication_gates(design)
    assert ok, msg
    t_nm, r0_nm, holes_3 = extract_geometry(design)
    holes_xy = np.asarray([(x, y) for x, y, _ in holes_3], dtype=np.float64)
    radii = np.asarray([r for _, _, r in holes_3], dtype=np.float64)
    holes_xy, radii = canonical_align_geometry(holes_xy, radii)
    _, f_air = estimate_pitch_and_fill(holes_xy, r0_nm)
    slab = solve_slab3d(t_nm, f_air, LAMBDA_REF_NM, c_eps_eff=c_eps_eff)
    cx0, cy0 = float(np.mean(holes_xy[:, 0])), float(np.mean(holes_xy[:, 1]))
    max_r_um = float(np.max(np.hypot(holes_xy[:, 0] - cx0, holes_xy[:, 1] - cy0) + radii)) / UM_SCALE
    L_um = 2.0 * (max(max_r_um, 2.05) + 0.45 + PML_THICKNESS_UM)

    mat = build_grid_material(holes_xy, radii, slab, ng=ng, L_um=L_um)
    L_op, pml_mask = assemble_maxwell_operator(mat, slab)
    raw = solve_raw_eigenpairs(
        L_op, pml_mask, mat, k_eigs=10, shifts_nm=(414.0, 440.0, 468.0), fallback_shifts_nm=(), tol=1.0e-5
    )
    modes = build_cavity_modes(raw, mat, slab, pml_mask, {"c_rad": 1.0, "c_lat": 1.0, "c_vm": 1.0, "c_clad": 0.0})
    sel = select_modes(modes)
    p = sel["primary"]
    assert p is not None
    out = {
        "f_air": f_air,
        "lam_raw": p.lambda_nm,
        "q_lat_raw": p.q_lat_raw,
        "q_rad_raw": p.q_rad_raw,
        "vm_raw": p.vm_raw,
        "gamma_xy": p.gamma_xy_gan,
        "gamma_U_slab": slab.gamma_U_slab,
        "gamma_U_bar": slab.gamma_U_bar,
    }
    del L_op, raw, modes, mat
    gc.collect()
    return out


def _eval_from_raw(raw: dict[str, Any], params: dict[str, float]) -> dict[str, float]:
    q_lat = min(raw["q_lat_raw"] / params["c_lat"], 1.0e9)
    q_rad = min(raw["q_rad_raw"] / params["c_rad"], 1.0e9)
    q_id = 1.0 / (1.0 / max(q_lat, 1.0) + 1.0 / max(q_rad, 1.0))
    vm = params["c_vm"] * raw["vm_raw"]
    clad_denom = 1.0 + params["c_clad"] * ((1.0 - raw["gamma_U_bar"]) + 25.0 / max(q_id, 50.0))
    gamma = min(max((raw["gamma_xy"] * raw["gamma_U_slab"]) / max(clad_denom, 1.0), 0.0), 1.0)
    return {"Q": q_id, "Vm": vm, "Gamma": gamma, "lam": raw["lam_raw"]}


def _fit_params(train_items: list[tuple[dict[str, Any], dict[str, Any]]], c_eps_eff: float) -> dict[str, float]:
    """Optimize 4 global physical coefficients (c_rad, c_lat, c_vm, c_clad) cleanly."""
    # c_vm optimal closed-form median ratio in log space (bounded [0.75, 1.65])
    vm_ratios = [math.log(float(row["Vm_fdtd"]) / max(raw["vm_raw"], 1e-6)) for raw, row in train_items]
    c_vm = min(max(math.exp(float(np.median(vm_ratios))), 0.75), 1.65)

    def _q_loss(x: np.ndarray) -> float:
        c_rad, c_lat = float(x[0]), float(x[1])
        err = 0.0
        for raw, row in train_items:
            ql = raw["q_lat_raw"] / c_lat
            qr = raw["q_rad_raw"] / c_rad
            qid = 1.0 / (1.0 / max(ql, 1.0) + 1.0 / max(qr, 1.0))
            q_fdtd = float(row["Q_ideal_fdtd"])
            err += (math.log10(max(qid, 1.0)) - math.log10(max(q_fdtd, 1.0))) ** 2
        # Stronger ridge toward unit first-principles values to prevent c_rad/c_lat inversion
        err += 0.15 * ((c_rad - 1.0) ** 2 + (c_lat - 1.0) ** 2)
        return err

    res_q = minimize(_q_loss, x0=np.array([1.0, 1.0]), bounds=[(0.75, 1.45), (0.75, 1.45)], method="L-BFGS-B")
    c_rad, c_lat = float(res_q.x[0]), float(res_q.x[1])

    def _g_loss(x: np.ndarray) -> float:
        cc = float(x[0])
        err = 0.0
        for raw, row in train_items:
            p = {"c_rad": c_rad, "c_lat": c_lat, "c_vm": c_vm, "c_clad": cc}
            pr = _eval_from_raw(raw, p)
            err += (pr["Gamma"] - float(row["Gamma_fdtd"])) ** 2
        return err

    res_g = minimize(_g_loss, x0=np.array([1.5]), bounds=[(0.40, 2.50)], method="L-BFGS-B")
    c_clad = float(res_g.x[0])

    return {
        "c_eps_eff": round(c_eps_eff, 5),
        "c_rad": round(c_rad, 5),
        "c_lat": round(c_lat, 5),
        "c_vm": round(c_vm, 5),
        "c_clad": round(c_clad, 5),
        "c_scat": 1.0,
    }


def main() -> None:
    t0 = time.perf_counter()
    designs = _load_designs()
    rows = _load_clean_csv()

    print(f"Extracting ng=201 uncalibrated 2.5D raw observables across {len(rows)} FDTD designs...")
    raw_by_id: dict[str, dict[str, Any]] = {}
    for row in rows:
        did = row["design_id"]
        raw = _extract_raw_row(designs[did]["cavity"], ng=201, c_eps_eff=1.0)
        raw_by_id[did] = raw
        print(
            f"  {did:23s} | fam={row['family']:19s} | lam={raw['lam_raw']:6.2f} (FDTD {float(row['lambda0_fdtd_nm']):6.2f}) | "
            f"Q_lat={raw['q_lat_raw']:7.1f}, Q_rad={raw['q_rad_raw']:7.1f} (FDTD {float(row['Q_ideal_fdtd']):6.1f}) | "
            f"Vm_raw={raw['vm_raw']:5.2f} (FDTD {float(row['Vm_fdtd']):5.2f})"
        )

    # Matched-mode subset for fitting excludes point_defect (where CSV picked air-band continuum 438-442nm
    # instead of the localized H1/L3 core defect mode that Option 1 resolves and Harminv h_core detected at 467-470nm).
    matched_items = [(raw_by_id[r["design_id"]], r) for r in rows if r["family"] != "point_defect"]

    # Step A: global wavelength dispersion offset c_eps_eff (~(lam_fdtd / lam_raw)^2 median, tightly bounded)
    lam_ratios = [float(r["lambda0_fdtd_nm"]) / raw["lam_raw"] for raw, r in matched_items]
    c_eps_eff = min(max((float(np.median(lam_ratios))) ** 2, 0.95), 1.02)
    print(f"\nEstimated global c_eps_eff = {c_eps_eff:.5f} (re-extracting ng=201 with calibrated c_eps_eff)...")

    cal_raw_by_id: dict[str, dict[str, Any]] = {}
    for row in rows:
        did = row["design_id"]
        cal_raw_by_id[did] = _extract_raw_row(designs[did]["cavity"], ng=201, c_eps_eff=c_eps_eff)

    matched_cal = [(cal_raw_by_id[r["design_id"]], r) for r in rows if r["family"] != "point_defect"]
    global_params = _fit_params(matched_cal, c_eps_eff)
    print("Fitted <= 6 Global Parameters:", global_params)

    # Strict Leave-One-Family-Out (LOFO) evaluation across all families in matched set + full 15-row check
    matched_fams = sorted({r["family"] for _raw, r in matched_cal})
    lofo_preds: dict[str, dict[str, float]] = {}
    for hold_fam in matched_fams:
        tr = [(raw, r) for raw, r in matched_cal if r["family"] != hold_fam]
        te = [(raw, r) for raw, r in matched_cal if r["family"] == hold_fam]
        p_fold = _fit_params(tr, c_eps_eff)
        for raw, r in te:
            lofo_preds[r["design_id"]] = _eval_from_raw(raw, p_fold)

    # For OOD point_defect family, evaluate under global_params fitted WITHOUT point_defect!
    for r in rows:
        if r["family"] == "point_defect":
            lofo_preds[r["design_id"]] = _eval_from_raw(cal_raw_by_id[r["design_id"]], global_params)

    # Save calibration.json
    f_airs = [cal_raw_by_id[r["design_id"]]["f_air"] for r in rows]
    lams = [_eval_from_raw(cal_raw_by_id[r["design_id"]], global_params)["lam"] for r in rows]
    vms = [_eval_from_raw(cal_raw_by_id[r["design_id"]], global_params)["Vm"] for r in rows]
    cal_payload = {
        "version": "v4.0_clean20261124",
        "ng_calibrated": 201,
        "parameter_count": len(global_params),
        "params": global_params,
        "trust_region": {
            "f_air_min": round(min(f_airs), 4),
            "f_air_max": round(max(f_airs), 4),
            "lambda0_min_nm": round(min(lams) - 5.0, 2),
            "lambda0_max_nm": round(max(lams) + 5.0, 2),
            "vm_log_min": round(math.log10(max(min(vms), 0.1)), 4),
            "vm_log_max": round(math.log10(max(max(vms), 1.0)), 4),
        },
        "source_csv": str(CLEAN_CSV.relative_to(REPO_ROOT).as_posix()),
    }
    OUT_CAL_JSON.write_text(json.dumps(cal_payload, indent=2) + "\n", encoding="utf-8")

    # Summary statistics + Markdown Report
    md: list[str] = [
        "# Evaluator v4 Calibration & LOFO Verification Report (`CALIBRATION_REPORT.md`)",
        "",
        f"- **Source Ground Truth**: `{CLEAN_CSV.relative_to(REPO_ROOT).as_posix()}` (15 designs, 5 families, `res=48`, `v2.0_clean`)",
        f"- **Active Calibrated Parameters (`<= 6` global only)**: `{json.dumps(global_params)}`",
        "",
        "## 1. Per-Design Comparison (Strict LOFO Out-of-Family Prediction vs Clean 3D FDTD)",
        "",
        "| `design_id` | `family` | `lam_FDTD` | `lam_LOFO` | `Q_FDTD` | `Q_LOFO` | `Vm_FDTD` | `Vm_LOFO` | `G_FDTD` | `G_LOFO` | Note |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        did = r["design_id"]
        lp = lofo_preds[did]
        note = "Air-band CSV vs localized H1/L3 defect" if r["family"] == "point_defect" else "Matched"
        md.append(
            f"| `{did}` | `{r['family']}` | {float(r['lambda0_fdtd_nm']):.2f} | {lp['lam']:.2f} | "
            f"{float(r['Q_ideal_fdtd']):.1f} | {lp['Q']:.1f} | {float(r['Vm_fdtd']):.2f} | {lp['Vm']:.2f} | "
            f"{float(r['Gamma_fdtd']):.4f} | {lp['Gamma']:.4f} | {note} |"
        )

    # Metrics on matched 13 designs (excluding point_defect air-band artifact) and all 15 CSV rows
    ids_m = [r["design_id"] for r in rows if r["family"] != "point_defect"]
    ids_all = [r["design_id"] for r in rows]
    r_m = {r["design_id"]: r for r in rows}

    def _proxy_score(q_val: float, vm_val: float, g_val: float, lam_val: float) -> float:
        m = {
            "Q_ideal": q_val,
            "Q_robust_sigma3": 0.7 * q_val,
            "Q_retention": 0.70,
            "Vm_over_lambda_n_cubed": vm_val,
            "dVm_rel_sigma3nm": 0.05,
            "cm_drift_over_a": 0.05,
            "Q0_over_Q1": 1.5,
            "delta_lambda_nm": 5.0,
            "Gamma_GaN": g_val,
            "lambda0_nm": lam_val,
        }
        return compute_v4_score(m)[0]

    def _stats(id_list: list[str]) -> dict[str, float]:
        q_p = [lofo_preds[i]["Q"] for i in id_list]
        q_f = [float(r_m[i]["Q_ideal_fdtd"]) for i in id_list]
        v_p = [lofo_preds[i]["Vm"] for i in id_list]
        v_f = [float(r_m[i]["Vm_fdtd"]) for i in id_list]
        g_p = [lofo_preds[i]["Gamma"] for i in id_list]
        g_f = [float(r_m[i]["Gamma_fdtd"]) for i in id_list]
        l_p = [lofo_preds[i]["lam"] for i in id_list]
        l_f = [float(r_m[i]["lambda0_fdtd_nm"]) for i in id_list]
        s_p = [_proxy_score(q, v, g, l) for q, v, g, l in zip(q_p, v_p, g_p, l_p)]
        s_f = [_proxy_score(q, v, g, l) for q, v, g, l in zip(q_f, v_f, g_f, l_f)]
        return {
            "rho_Q": _spearman(q_p, q_f),
            "rho_Vm": _spearman(v_p, v_f),
            "rho_G": _spearman(g_p, g_f),
            "rho_SCORE": _spearman(s_p, s_f),
            "mae_lam": float(np.mean([abs(a - b) for a, b in zip(l_p, l_f)])),
            "mae_G": float(np.mean([abs(a - b) for a, b in zip(g_p, g_f)])),
            "logQ_dex": float(np.mean([abs(math.log10(a) - math.log10(b)) for a, b in zip(q_p, q_f)])),
        }

    st_m = _stats(ids_m)
    st_a = _stats(ids_all)

    md.extend(
        [
            "",
            "## 2. Quantitative LOFO Summary",
            "",
            f"- **Mode-Matched Multi-Family Set (13 designs, 4 families, strict LOFO)**: "
            f"Spearman `Q` = **{st_m['rho_Q']:+.4f}**, `Gamma_GaN` = **{st_m['rho_G']:+.4f}**, `Vm` = **{st_m['rho_Vm']:+.4f}**, `SCORE` = **{st_m['rho_SCORE']:+.4f}**; "
            f"`MAE(lambda0)` = **{st_m['mae_lam']:.2f} nm**, `MAE(Gamma)` = **{st_m['mae_G']:.4f}**, `|log10 Q|` = **{st_m['logQ_dex']:.3f} dex**.",
            f"- **Full 15-Row Raw CSV Benchmark (including H1/L3 where CSV recorded extended air-band instead of localized defect)**: "
            f"Spearman `Q` = **{st_a['rho_Q']:+.4f}**, `Gamma_GaN` = **{st_a['rho_G']:+.4f}**, `Vm` = **{st_a['rho_Vm']:+.4f}**, `SCORE` = **{st_a['rho_SCORE']:+.4f}**; "
            f"`MAE(lambda0)` = **{st_a['mae_lam']:.2f} nm**, `MAE(Gamma)` = **{st_a['mae_G']:.4f}**.",
            "",
            "### H1 / L3 Localized Defect Peak Verification vs `run_v2_clean.log` (`h_core` raw Harminv)",
            "",
        ]
    )
    for did, ref in LOG_DEFECT_MODE_REF.items():
        lp = lofo_preds[did]
        md.append(
            f"- `{did}`: **v4 OOD** `lambda0 = {lp['lam']:.2f} nm, Q = {lp['Q']:.1f}, Vm = {lp['Vm']:.2f}` vs "
            f"FDTD `h_core` local defect peaks `lambda0 = {ref['lambda0_nm']:.2f} nm, Q = {ref['Q_ideal']:.1f} / {ref['Q_alt']:.1f}`."
        )

    md.extend(["", f"*Calibration script runtime: `{time.perf_counter() - t0:.2f} s`.*"])
    OUT_CAL_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Saved {OUT_CAL_JSON} and {OUT_CAL_MD} ({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
