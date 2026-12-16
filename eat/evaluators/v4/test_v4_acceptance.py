#!/usr/bin/env python3
"""Comprehensive Acceptance Verification Suite for Next-Generation Evaluator v4 (`AC-01`, `AC-02`, `AC-03`, `AC-05`)."""
from __future__ import annotations

import os

for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "2")

import copy
import importlib.util
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eat.evaluators.v4 import check_fabrication_gates, compute_v4_score, evaluate_cavity_v4, load_calibration

V4_DIR = REPO_ROOT / "eat" / "evaluators" / "v4"
EAT_DIR = REPO_ROOT / "eat"
POOL_PY = REPO_ROOT / "sim_runs" / "20261030-07-eat-fdtd-validation-harness" / "designs_pool.py"


def _load_designs() -> dict[str, dict[str, Any]]:
    spec = importlib.util.spec_from_file_location("dp_acc", str(POOL_PY))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed loading {POOL_PY}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {d["design_id"]: d for d in mod.get_validation_designs()}


def _spearman(x: list[float], y: list[float]) -> float:
    n = len(x)
    if n < 3:
        return 1.0
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    dx, dy = rx - rx.mean(), ry - ry.mean()
    denom = math.sqrt(float(np.sum(dx * dx) * np.sum(dy * dy)))
    return float(np.sum(dx * dy) / denom) if denom > 1.0e-12 else 0.0


def _make_w1_row1(a_nm: float, r_nm: float, dy1: float, t_nm: float = 160.0, max_r: float = 2450.0) -> dict[str, Any]:
    holes = []
    dy_row = math.sqrt(3.0) * 0.5 * a_nm
    for row in range(-12, 13):
        if row == 0:
            continue
        y = row * dy_row
        ys = 1.0 if row > 0 else -1.0
        row_off = dy1 * a_nm if abs(row) == 1 else (0.04 * a_nm if abs(row) == 2 else 0.0)
        for col in range(-16, 17):
            x = (col + (0.5 if row % 2 else 0.0)) * a_nm
            yy = y + ys * (row_off + 0.12 * a_nm * math.exp(-((x / 400.0) ** 2)))
            if math.hypot(x, yy) + r_nm <= max_r:
                holes.append([x, yy, r_nm])
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r_nm, "holes_nm": holes}


def _make_plain_w1(
    a_nm: float,
    r_nm: float,
    t_nm: float = 150.0,
    w_amp: float = 0.08,
    max_r: float = 2150.0,
) -> dict[str, Any]:
    holes = []
    dy_row = math.sqrt(3.0) * 0.5 * a_nm
    for row in range(-11, 12):
        if row == 0:
            continue
        y = row * dy_row
        ys = 1.0 if row > 0 else -1.0
        for col in range(-15, 16):
            x = (col + (0.5 if row % 2 else 0.0)) * a_nm
            yy = y + ys * (w_amp * a_nm * math.exp(-((x / 400.0) ** 2)))
            if math.hypot(x, yy) + r_nm <= max_r:
                holes.append([x, yy, r_nm])
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r_nm, "holes_nm": holes}


def _parse_metrics_json(stdout: str) -> dict[str, Any]:
    m = re.search(r"^METRICS_JSON:\s*(\{.*\})\s*$", stdout, re.M)
    assert m, f"Missing METRICS_JSON in output:\n{stdout}"
    return json.loads(m.group(1))


def _stage_temp_repo(tmp_dir: Path, cavity_dict: dict[str, Any] | None = None, raw_code: str | None = None) -> Path:
    eat_dst = tmp_dir / "eat"
    shutil.copytree(
        EAT_DIR,
        eat_dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "archive", "log", ".work", "knowledge", "backups"),
    )
    cand_py = eat_dst / "candidate" / "cavity_design.py"
    if raw_code is not None:
        cand_py.write_text(raw_code, encoding="utf-8")
    elif cavity_dict is not None:
        payload = json.dumps(cavity_dict)
        cand_py.write_text(
            f"import json\n_DESIGN = json.loads({payload!r})\ndef build_cavity():\n    return _DESIGN\n",
            encoding="utf-8",
        )
    return tmp_dir


def test_ac01_performance_ram_concurrency(failures: list[str]) -> None:
    print("\n=== [AC-01] IdeaPad S540 Speed, Peak RAM, & 3-Process Concurrency ===", flush=True)
    py = sys.executable

    # 1. prefilter.py warm gate speed & clean subprocess Peak RAM (pure stdlib check)
    from eat.eval import load_candidate

    live_design = load_candidate(REPO_ROOT)
    t_gate0 = time.perf_counter()
    ok, _msg, _meta = check_fabrication_gates(live_design)
    gate_dt = time.perf_counter() - t_gate0
    assert ok, "Live candidate must pass fabrication gates"

    pf_helper = (
        "import ctypes, platform, runpy, sys, time\n"
        "t0=time.perf_counter()\n"
        "try:\n"
        " runpy.run_path(sys.argv[1], run_name='__main__')\n"
        "except SystemExit as e:\n"
        " rc=int(e.code or 0)\n"
        "else:\n"
        " rc=0\n"
        "dt=time.perf_counter()-t0\n"
        "class PMC(ctypes.Structure):\n"
        " _fields_=[('cb',ctypes.c_ulong),('pf',ctypes.c_ulong),('peak',ctypes.c_size_t),('ws',ctypes.c_size_t),('qp',ctypes.c_size_t),('qpu',ctypes.c_size_t),('qn',ctypes.c_size_t),('qnu',ctypes.c_size_t),('p',ctypes.c_size_t),('pp',ctypes.c_size_t)]\n"
        "pmc=PMC(); pmc.cb=ctypes.sizeof(PMC); k32=ctypes.windll.kernel32; k32.GetCurrentProcess.restype=ctypes.c_void_p\n"
        "k32.K32GetProcessMemoryInfo.argtypes=[ctypes.c_void_p,ctypes.POINTER(PMC),ctypes.c_ulong]\n"
        "k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(),ctypes.byref(pmc),pmc.cb)\n"
        "print(f'PREFILTER_SUB_METRICS rc={rc} dt={dt:.4f} peak_mb={pmc.peak/(1024**2):.2f}')\n"
    )
    pf_proc = subprocess.run(
        [py, "-u", "-c", pf_helper, str(EAT_DIR / "prefilter.py")],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert pf_proc.returncode == 0, f"prefilter helper failed: {pf_proc.stdout}\n{pf_proc.stderr}"
    m_pf = re.search(r"PREFILTER_SUB_METRICS rc=(\d+) dt=([0-9.]+) peak_mb=([0-9.]+)", pf_proc.stdout)
    assert m_pf, f"Unexpected prefilter check stdout:\n{pf_proc.stdout}"
    pf_rc, pf_dt, pf_ram = int(m_pf.group(1)), float(m_pf.group(2)), float(m_pf.group(3))
    print(f"  prefilter: rc={pf_rc}, warm_gate={gate_dt:.5f}s, sub_wall={pf_dt:.4f}s, peak_ram={pf_ram:.2f} MB", flush=True)
    if pf_rc != 0 or gate_dt > 0.05 or pf_ram > 40.0:
        failures.append(f"AC-01 prefilter failed: rc={pf_rc}, warm_gate={gate_dt:.5f}s, peak_ram={pf_ram:.2f}MB")

    # 2. probe_eval.py on 440nm resonant cavity (<= 1.5s, <= 160MB) AND live candidate (<= 160MB)
    w1_440 = _make_w1_row1(134.0, 32.0, 0.15, t_nm=160.0, max_r=2100.0)
    with tempfile.TemporaryDirectory() as td:
        tmp_repo = _stage_temp_repo(Path(td), cavity_dict=w1_440)
        p_440 = subprocess.run(
            [py, "-u", str(tmp_repo / "eat" / "probe_eval.py")],
            cwd=str(tmp_repo),
            capture_output=True,
            text=True,
            check=True,
        )
    mj_440 = _parse_metrics_json(p_440.stdout)
    print(
        f"  probe_eval (440nm W1): SCORE={mj_440['SCORE']:.6f}, lam={mj_440['lambda0_nm']:.2f}nm, "
        f"elapsed={mj_440['elapsed_sec']:.3f}s, peak_ram={mj_440['peak_ram_mb']:.2f} MB",
        flush=True,
    )
    if mj_440["elapsed_sec"] > 1.5 or mj_440["peak_ram_mb"] > 160.0:
        failures.append(f"AC-01 probe_eval 440nm exceeded budget: {mj_440['elapsed_sec']:.3f}s / {mj_440['peak_ram_mb']:.2f}MB")

    p_live = subprocess.run(
        [py, "-u", str(EAT_DIR / "probe_eval.py")],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    mj_plive = _parse_metrics_json(p_live.stdout)
    print(
        f"  probe_eval (live candidate): SCORE={mj_plive['SCORE']:.6f}, elapsed={mj_plive['elapsed_sec']:.3f}s, "
        f"peak_ram={mj_plive['peak_ram_mb']:.2f} MB",
        flush=True,
    )
    if mj_plive["peak_ram_mb"] > 160.0:
        failures.append(f"AC-01 probe_eval live Peak RAM exceeded 160MB: {mj_plive['peak_ram_mb']:.2f}MB")

    # 3. eval.py on live candidate (<= 10.0s, <= 260MB)
    p_eval = subprocess.run(
        [py, "-u", str(EAT_DIR / "eval.py")],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    mj_eval = _parse_metrics_json(p_eval.stdout)
    print(
        f"  eval.py (live candidate): SCORE={mj_eval['SCORE']:.6f}, elapsed={mj_eval['elapsed_sec']:.3f}s, "
        f"peak_ram={mj_eval['peak_ram_mb']:.2f} MB",
        flush=True,
    )
    if mj_eval["elapsed_sec"] > 10.0 or mj_eval["peak_ram_mb"] > 260.0:
        failures.append(f"AC-01 eval.py exceeded budget: {mj_eval['elapsed_sec']:.3f}s / {mj_eval['peak_ram_mb']:.2f}MB")

    # 4. 3 concurrent probe_eval.py subprocesses
    t_conc = time.perf_counter()
    procs = [
        subprocess.Popen(
            [py, "-u", str(EAT_DIR / "probe_eval.py")],
            cwd=str(REPO_ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for _ in range(3)
    ]
    conc_rcs = []
    conc_rams = []
    for idx, pr in enumerate(procs):
        out, err = pr.communicate(timeout=60)
        conc_rcs.append(pr.returncode)
        if pr.returncode == 0:
            conc_rams.append(_parse_metrics_json(out)["peak_ram_mb"])
        else:
            failures.append(f"AC-01 concurrent probe_eval #{idx} rc={pr.returncode}: {err}")
    dt_conc = time.perf_counter() - t_conc
    print(f"  3 concurrent probe_eval.py: rcs={conc_rcs}, wall={dt_conc:.2f}s, peak_rams={conc_rams} MB", flush=True)
    if any(rc != 0 for rc in conc_rcs):
        failures.append(f"AC-01 3-process concurrency non-zero exit: {conc_rcs}")


def test_ac02_physics_symmetry_sanity(designs: dict[str, dict[str, Any]], failures: list[str]) -> None:
    print("\n=== [AC-02] Euclidean Symmetry & First-Principles Physics Sanity ===", flush=True)

    # 1. Euclidean symmetry on BOTH l3_defect_a172_r48 and cand_v2_best
    for did, sh in [("l3_defect_a172_r48", (440.0,)), ("cand_v2_best", (440.0,))]:
        base = designs[did]["cavity"]
        r_base = evaluate_cavity_v4(base, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, k_eigs=8, tol=3e-4, shifts_nm=sh)
        transforms = [
            ("rot5", 5.0, (0.0, 0.0), False, 0.05),
            ("rot15", 15.0, (0.0, 0.0), False, 0.05),
            ("rot30", 30.0, (0.0, 0.0), False, 0.05),
            ("rot60", 60.0, (0.0, 0.0), False, 0.01),
            ("shift30", 0.0, (30.0, -30.0), False, 0.03),
            ("mirrorY", 0.0, (0.0, 0.0), True, 0.005),
        ]
        for label, deg, (dx, dy), mir_y, tol_rel in transforms:
            d = copy.deepcopy(base)
            th = math.radians(deg)
            c, s = math.cos(th), math.sin(th)
            new_h = []
            for h in base["holes_nm"]:
                hx, hy = float(h[0]), float(h[1])
                nx = hx * c - hy * s + dx
                ny = (hx * s + hy * c) * (-1.0 if mir_y else 1.0) + dy
                new_h.append([nx, ny, h[2]] if len(h) >= 3 else [nx, ny])
            d["holes_nm"] = new_h
            r_tr = evaluate_cavity_v4(d, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, k_eigs=8, tol=3e-4, shifts_nm=sh)
            errs = {
                k: abs(r_tr[k] - r_base[k]) / max(abs(r_base[k]), 1e-6)
                for k in ("SCORE", "Q_ideal", "Vm_over_lambda_n_cubed", "lambda0_nm", "Gamma_GaN")
            }
            max_e = max(errs.values())
            print(f"  Symmetry {did:18s} [{label:7s}]: max_rel_err={max_e:.2e} (tol={tol_rel:.3f})", flush=True)
            if max_e > tol_rel:
                failures.append(f"AC-02 symmetry {did} {label} exceeded {tol_rel}: {errs}")

    # 2. r0 blueshift sweep (30, 38, 46, 55 nm on fixed plain W1 a=154 nm, t=150 nm cavity)
    lams_r0 = []
    gammas_r0 = []
    for r_nm in (30.0, 38.0, 46.0, 55.0):
        d_r = _make_plain_w1(154.0, r_nm, t_nm=150.0, w_amp=0.08, max_r=2150.0)
        rr = evaluate_cavity_v4(
            d_r,
            ng=161,
            n_mc=8,
            n_direct_mc=0,
            run_systematic=False,
            k_eigs=12,
            tol=3e-4,
            max_eval_modes=10,
            shifts_nm=(400.0, 445.0, 495.0),
            fallback_shifts_nm=(),
        )
        if not rr["gate_ok"]:
            failures.append(f"AC-02 r0={r_nm} failed gate: {rr.get('gate_reason')}")
        lams_r0.append(rr["lambda0_nm"])
        gammas_r0.append(rr["Gamma_GaN"])
    print(
        f"  r0 blueshift (plain W1 a=154, r0=30..55): lam={[round(x,2) for x in lams_r0]}, "
        f"Gamma={[round(x,4) for x in gammas_r0]}",
        flush=True,
    )
    if not all(lams_r0[i] > lams_r0[i + 1] for i in range(3)):
        failures.append(f"AC-02 r0 blueshift not monotonic: {lams_r0}")
    if (
        not all(0.0 < g < 1.0 for g in gammas_r0)
        or not (gammas_r0[-1] < gammas_r0[0])
        or len({round(g, 3) for g in gammas_r0}) < 3
    ):
        failures.append(f"AC-02 r0 Gamma_GaN invalid variation: {gammas_r0}")

    # 3. C6v degeneracy detection on isotropic H1 (h1_defect_a172_r48)
    r_h1 = evaluate_cavity_v4(designs["h1_defect_a172_r48"]["cavity"], ng=201, n_mc=8, n_direct_mc=0)
    print(f"  C6v H1 degeneracy: Q0/Q1={r_h1['Q0_over_Q1']:.3f}, deg_dim={r_h1['diagnostics']['degeneracy_dim']}, Vm={r_h1['Vm_over_lambda_n_cubed']:.3f}", flush=True)
    if r_h1["Q0_over_Q1"] >= 5.0:
        failures.append(f"AC-02 C6v H1 false Q0/Q1 >= 5.0: {r_h1['Q0_over_Q1']}")

    # 4. General topology: H1, L3 localization (Vm < 2.5) + square lattice convergence
    r_l3 = evaluate_cavity_v4(designs["l3_defect_a172_r48"]["cavity"], ng=201, n_mc=8, n_direct_mc=0)
    print(f"  Topology localization: H1 Vm={r_h1['Vm_over_lambda_n_cubed']:.3f}, L3 Vm={r_l3['Vm_over_lambda_n_cubed']:.3f}", flush=True)
    if r_h1["Vm_over_lambda_n_cubed"] >= 2.5 or r_l3["Vm_over_lambda_n_cubed"] >= 2.5:
        failures.append(f"AC-02 H1/L3 Vm >= 2.5: H1={r_h1['Vm_over_lambda_n_cubed']}, L3={r_l3['Vm_over_lambda_n_cubed']}")

    sq_holes = []
    for ix in range(-8, 9):
        for iy in range(-8, 9):
            if ix == 0 and iy == 0:
                continue
            x, y = ix * 172.0, iy * 172.0
            if math.hypot(x, y) + 42.0 <= 2300.0:
                sq_holes.append([x, y, 42.0])
    r_sq = evaluate_cavity_v4({"slab_thickness_nm": 150.0, "hole_radius_nm": 42.0, "holes_nm": sq_holes}, ng=161, n_mc=8, n_direct_mc=0)
    print(f"  Square lattice (H1): converged={r_sq['solver_converged']}, SCORE={r_sq['SCORE']:.6f}, lam={r_sq['lambda0_nm']:.2f}nm, Q={r_sq['Q_ideal']:.1f}", flush=True)
    if not r_sq["solver_converged"] or r_sq["SCORE"] <= 0.0:
        failures.append(f"AC-02 square lattice failed: {r_sq}")

    # 5. Disorder MC: radius-only sigma_r=10nm degradation + parallel loss scaling (higher Q -> lower Q_retention)
    w1_hiq = _make_w1_row1(134.0, 32.0, 0.15, t_nm=160.0)
    r_mc_r10 = evaluate_cavity_v4(w1_hiq, ng=161, n_mc=12, n_direct_mc=0, sigma_pos_nm=0.0, sigma_r_nm=10.0, k_eigs=8, tol=3e-4)
    r_hiq_s3 = evaluate_cavity_v4(w1_hiq, ng=161, n_mc=16, n_direct_mc=0, sigma_pos_nm=3.0, sigma_r_nm=3.0, k_eigs=8, tol=3e-4)
    r_loq_s3 = evaluate_cavity_v4(designs["cand_v2_best"]["cavity"], ng=161, n_mc=16, n_direct_mc=0, sigma_pos_nm=3.0, sigma_r_nm=3.0, k_eigs=8, tol=3e-4)
    print(
        f"  MC sigma_r=10 only: Q_ret={r_mc_r10['Q_retention']:.4f}, dVm_rel={r_mc_r10['dVm_rel_sigma3nm']:.4f} | "
        f"Parallel loss: HiQ({r_hiq_s3['Q_ideal']:.0f}) ret={r_hiq_s3['Q_retention']:.4f} vs LoQ({r_loq_s3['Q_ideal']:.0f}) ret={r_loq_s3['Q_retention']:.4f}",
        flush=True,
    )
    if r_mc_r10["Q_retention"] >= 0.99 or r_mc_r10["dVm_rel_sigma3nm"] <= 0.0:
        failures.append(f"AC-02 sigma_r=10 failed to degrade: ret={r_mc_r10['Q_retention']}, dVm={r_mc_r10['dVm_rel_sigma3nm']}")
    if r_hiq_s3["Q_retention"] >= r_loq_s3["Q_retention"]:
        failures.append(f"AC-02 parallel loss law violated: HiQ ret={r_hiq_s3['Q_retention']} >= LoQ ret={r_loq_s3['Q_retention']}")

    # 6. Gamma_GaN >= 0.80 reachability
    w1_g80 = _make_w1_row1(138.0, 33.0, 0.16, t_nm=160.0)
    r_g80 = evaluate_cavity_v4(w1_g80, ng=161, n_mc=8, n_direct_mc=0, k_eigs=8, tol=3e-4)
    print(f"  Gamma_GaN >= 0.80 witness (t=160,a=138,r=33): Gamma={r_g80['Gamma_GaN']:.4f}, lam={r_g80['lambda0_nm']:.2f}nm, Q={r_g80['Q_ideal']:.1f}", flush=True)
    if r_g80["Gamma_GaN"] < 0.80:
        failures.append(f"AC-02 Gamma_GaN >= 0.80 witness failed: {r_g80['Gamma_GaN']}")

    # 7. Scoring C1 continuity & Q monotonicity
    from eat.evaluators.v4.scoring import _f_mode_volume, _f_wavelength_staged

    eps = 1.0e-5
    for v_knot in (1.5, 5.0):
        dl = (_f_mode_volume(v_knot) - _f_mode_volume(v_knot - eps)) / eps
        dr = (_f_mode_volume(v_knot + eps) - _f_mode_volume(v_knot)) / eps
        if abs(dl - dr) > 1.0e-3 or abs(_f_mode_volume(v_knot + 1e-8) - _f_mode_volume(v_knot - 1e-8)) > 1.0e-6:
            failures.append(f"AC-02 _f_mode_volume C1 fail at Vm={v_knot}: dl={dl}, dr={dr}")
    for lam_knot in (435.0, 445.0, 425.0, 455.0):
        dl = (_f_wavelength_staged(lam_knot) - _f_wavelength_staged(lam_knot - eps)) / eps
        dr = (_f_wavelength_staged(lam_knot + eps) - _f_wavelength_staged(lam_knot)) / eps
        if abs(dl - dr) > 1.0e-3:
            failures.append(f"AC-02 _f_wavelength_staged C1 fail at lam={lam_knot}: dl={dl}, dr={dr}")
    q_scores = [
        compute_v4_score(
            {
                "Q_ideal": qv,
                "Q_robust_sigma3": 0.6 * qv,
                "Q_retention": 0.6,
                "Vm_over_lambda_n_cubed": 2.6,
                "dVm_rel_sigma3nm": 0.05,
                "cm_drift_over_a": 0.05,
                "Q0_over_Q1": 8.0,
                "delta_lambda_nm": 6.0,
                "Gamma_GaN": 0.85,
                "lambda0_nm": 440.0,
            }
        )[0]
        for qv in (50.0, 500.0, 50000.0)
    ]
    print(f"  Score monotonicity Q=(50, 500, 50k): {[round(x, 5) for x in q_scores]}", flush=True)
    if not (q_scores[0] < q_scores[1] < q_scores[2]):
        failures.append(f"AC-02 Q score monotonicity failed: {q_scores}")

    # 8. 3-run reproducibility & seed_offset audit
    rep_scores = [
        evaluate_cavity_v4(w1_hiq, ng=161, n_mc=8, n_direct_mc=0, k_eigs=8, tol=3e-4, seed_offset=0)["SCORE"]
        for _ in range(3)
    ]
    spread = (max(rep_scores) - min(rep_scores)) / max(sum(rep_scores) / 3.0, 1e-12)
    r_s1 = evaluate_cavity_v4(w1_hiq, ng=161, n_mc=8, n_direct_mc=0, k_eigs=8, tol=3e-4, seed_offset=1)
    r_s0 = evaluate_cavity_v4(w1_hiq, ng=161, n_mc=8, n_direct_mc=0, k_eigs=8, tol=3e-4, seed_offset=0)
    print(f"  3-run spread={spread:.2e}, seed0 Q_rob={r_s0['Q_robust_sigma3']} vs seed1 Q_rob={r_s1['Q_robust_sigma3']}", flush=True)
    if spread >= 1.0e-3:
        failures.append(f"AC-02 3-run variance >= 0.1%: {rep_scores}")
    if r_s0["Q_robust_sigma3"] == r_s1["Q_robust_sigma3"] and r_s0["dVm_rel_sigma3nm"] == r_s1["dVm_rel_sigma3nm"]:
        failures.append("AC-02 seed_offset did not change MC realization")


def test_ac03_calibration_antigoodhart(failures: list[str]) -> None:
    print("\n=== [AC-03] Calibration Parameter Cap, Anti-Goodhart Audit, & LOFO Report ===", flush=True)
    cal = load_calibration()
    p_cnt = len(cal.get("params", {}))
    print(f"  calibration.json parameter_count={p_cnt}, params={cal.get('params')}", flush=True)
    if p_cnt > 6 or cal.get("parameter_count", 99) > 6:
        failures.append(f"AC-03 parameter_count > 6: {cal}")

    forbidden_re = re.compile(r"(surrogate_v3|evaluators\.v3|cand_v2_best|eat2_champion|eat3_iter15|tail_ratio|ansatz_family\s*==)")
    for pyf in sorted(V4_DIR.glob("*.py")):
        if pyf.name in ("calibrate_v4.py", "test_v4_acceptance.py"):
            continue
        txt = pyf.read_text(encoding="utf-8")
        if forbidden_re.search(txt):
            failures.append(f"AC-03 Anti-Goodhart scan matched forbidden token in {pyf.name}")

    rep_md = (V4_DIR / "CALIBRATION_REPORT.md").read_text(encoding="utf-8")
    for line in rep_md.splitlines():
        if line.startswith("- **Mode-Matched") or line.startswith("- **Full 15-Row"):
            print("  " + line, flush=True)


def test_ac05_blackbox_failclosed_correlation(designs: dict[str, dict[str, Any]], failures: list[str]) -> None:
    print("\n=== [AC-05] Metadata Invariance, Fail-Closed, & probe_eval/eval Correlation ===", flush=True)

    # 1. Metadata invariance
    d0 = copy.deepcopy(designs["cand_v2_best"]["cavity"])
    d1 = copy.deepcopy(d0)
    d1["name"] = "spoofed_perfect_cavity_v999"
    d1["ansatz_family"] = "quantum_magic_ansatz"
    d1["lattice_constant_nm"] = 999.0
    d1["params"] = {"p": 999.0, "a": 100.0, "tail_ratio": 0.99}
    d1["envelope_params"] = {"fake": True}
    r0 = evaluate_cavity_v4(d0, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, k_eigs=8, tol=3e-4)
    r1 = evaluate_cavity_v4(d1, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, k_eigs=8, tol=3e-4)
    meta_diff = max(abs(r0[k] - r1[k]) for k in ("SCORE", "Q_ideal", "Vm_over_lambda_n_cubed", "lambda0_nm", "Gamma_GaN"))
    print(f"  Metadata invariance max diff = {meta_diff:.2e}", flush=True)
    if meta_diff != 0.0:
        failures.append(f"AC-05 metadata mutated result by {meta_diff}")

    # 2. Fail-Closed test in isolated temp directory (never touches live workspace)
    with tempfile.TemporaryDirectory() as td:
        tmp_repo = _stage_temp_repo(
            Path(td),
            raw_code='def build_cavity():\n    raise RuntimeError("Injected broken candidate")\n',
        )
        fc_proc = subprocess.run(
            [sys.executable, "-u", str(tmp_repo / "eat" / "eval.py")],
            cwd=str(tmp_repo),
            capture_output=True,
            text=True,
        )
    print(f"  Fail-Closed broken candidate: rc={fc_proc.returncode}, stdout={fc_proc.stdout.strip()!r}", flush=True)
    if fc_proc.returncode == 0 or "SCORE: 0" not in fc_proc.stdout or "falling back" in (fc_proc.stdout + fc_proc.stderr).lower():
        failures.append(f"AC-05 Fail-Closed violated: rc={fc_proc.returncode}, out={fc_proc.stdout}, err={fc_proc.stderr}")

    # 3. probe_eval (ng=161, n_mc=8, n_direct_mc=0) vs eval (ng=201, n_mc=16, n_direct_mc=2) rank correlation
    eval_set: list[tuple[str, dict[str, Any]]] = [
        ("unperturbed_a172", designs["unperturbed_a172"]["cavity"]),
        ("eat2_champion_iter13", designs["eat2_champion_iter13"]["cavity"]),
        ("unperturbed_a172_r48", designs["unperturbed_a172_r48"]["cavity"]),
        ("h1_defect_a172_r48", designs["h1_defect_a172_r48"]["cavity"]),
        ("w1_440_a144", _make_w1_row1(144.0, 33.0, 0.15, t_nm=160.0, max_r=2100.0)),
        ("w1_440_a140", _make_w1_row1(140.0, 33.0, 0.16, t_nm=160.0, max_r=2100.0)),
        ("w1_440_a134", _make_w1_row1(134.0, 32.0, 0.15, t_nm=160.0, max_r=2100.0)),
        ("w1_440_a136", _make_w1_row1(136.0, 32.0, 0.16, t_nm=160.0, max_r=2100.0)),
        ("w1_440_a138", _make_w1_row1(138.0, 33.0, 0.16, t_nm=160.0, max_r=2100.0)),
        ("w1_plain_a156_r46", _make_plain_w1(156.0, 46.0, t_nm=150.0, w_amp=0.12, max_r=2150.0)),
    ]
    sp_p, sp_e, qp_l, qe_l = [], [], [], []
    for label, dc in eval_set:
        rp = evaluate_cavity_v4(dc, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, k_eigs=12, tol=3e-4, max_eval_modes=10)
        re_ = evaluate_cavity_v4(dc, ng=201, n_mc=16, n_direct_mc=2, run_systematic=False)
        sp_p.append(rp["SCORE"])
        sp_e.append(re_["SCORE"])
        qp_l.append(rp["Q_ideal"])
        qe_l.append(re_["Q_ideal"])
        print(
            f"  Corr {label:22s}: probe S={rp['SCORE']:.5f} Q={rp['Q_ideal']:6.1f} | eval S={re_['SCORE']:.5f} Q={re_['Q_ideal']:6.1f}",
            flush=True,
        )
    rho_score = _spearman(sp_p, sp_e)
    rho_q = _spearman(qp_l, qe_l)
    print(f"  probe_eval vs eval Spearman: SCORE={rho_score:+.4f}, Q_ideal={rho_q:+.4f}", flush=True)
    if rho_score < 0.95:
        failures.append(f"AC-05 probe_eval vs eval SCORE Spearman {rho_score:+.4f} < 0.95")


def _make_mpl_wgm_disk() -> dict[str, Any]:
    """Track 3 MPL-WGM staggered bipartite moire microdisk (catalog sec 3)."""
    r0 = 34.0
    r_disk = 1750.0
    holes = []
    ring_specs = [(1, 16, 955.0), (2, 16, 1100.0), (3, 20, 1245.0), (4, 20, 1390.0)]
    for j, n_j, r_j0 in ring_specs:
        for k in range(n_j):
            phi0 = 2.0 * math.pi * k / n_j + (math.pi / n_j) * (j % 2)
            phi = phi0 + 0.015 * math.sin(2.0 * phi0)
            rad = r_j0 - 10.0 * math.cos(2.0 * phi0)
            holes.append([rad * math.cos(phi), rad * math.sin(phi), r0])
    return {
        "slab_thickness_nm": 155.0,
        "hole_radius_nm": r0,
        "holes_nm": holes,
        "outer_boundary": {"slab_shape": "disk", "outer_radius_nm": r_disk},
    }


def _make_dfm_1d_nanobeam() -> dict[str, Any]:
    """Track 2 DFM-1D dual-row solid-core fishbone moire 1D ladder (catalog sec 4)."""
    r0 = 34.0
    a0 = 162.0
    y0 = 90.0
    lm = 1200.0
    dc = 0.055
    um = 4.5
    lam_m = 12.0 * a0
    dym = 6.0
    holes = []
    for n in range(-26, 27):
        if n == 0:
            continue
        sgn = 1.0 if n > 0 else -1.0
        x0 = (n - 0.5 * sgn) * a0
        x = x0 - dc * (0.5 * math.sqrt(math.pi)) * lm * math.erf(x0 / lm) + um * math.sin(2.0 * math.pi * x0 / lam_m) * math.exp(-0.5 * (x0 / lm) ** 2)
        yy = y0 + dym * math.exp(-0.5 * (x0 / lm) ** 2)
        holes.append([x, yy, r0])
        holes.append([x, -yy, r0])
    return {
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0,
        "holes_nm": holes,
        "outer_boundary": {"slab_shape": "nanobeam", "beam_length_nm": 9000.0, "beam_width_nm": 450.0},
    }


def test_ac06_rev4_multitopology_and_adjoint(designs: dict[str, dict[str, Any]], failures: list[str]) -> None:
    print("\n=== [AC-06] rev4 Process Firewall, Multi-Topology SDF, Regimes, Systematic Corners & Adjoint ===", flush=True)
    from eat.evaluators.v4 import compute_hole_gradients_v4

    # 1. Aspect ratio cap enforcement (t=180, r0=30 => AR=3.0 > 2.80 must FAIL; t=168, r0=30 => AR=2.80 PASS)
    d_bad_ar = copy.deepcopy(designs["h1_defect_a172_r48"]["cavity"])
    d_bad_ar["slab_thickness_nm"] = 180.0
    d_bad_ar["hole_radius_nm"] = 30.0
    d_bad_ar["holes_nm"] = [[h[0], h[1], 30.0] for h in d_bad_ar["holes_nm"]]
    ok_ar, msg_ar, _ = check_fabrication_gates(d_bad_ar)
    print(f"  Aspect-ratio cap AR=3.0: ok={ok_ar} ({msg_ar})", flush=True)
    if ok_ar:
        failures.append("AC-06 failed to reject aspect_ratio=3.0 > 2.80")

    # 2. Geometric L3 ban detector (L3 rejected under ban_l3_core=True, H1 allowed)
    ok_l3_ban, msg_l3_ban, _ = check_fabrication_gates(designs["l3_defect_a172_r48"]["cavity"], ban_l3_core=True)
    ok_h1_ban, msg_h1_ban, _ = check_fabrication_gates(designs["h1_defect_a172_r48"]["cavity"], ban_l3_core=True)
    print(f"  L3 ban detector: L3_ok={ok_l3_ban} ({msg_l3_ban}), H1_ok={ok_h1_ban}", flush=True)
    if ok_l3_ban or not ok_h1_ban:
        failures.append(f"AC-06 L3 ban detector mismatch: L3_ok={ok_l3_ban}, H1_ok={ok_h1_ban}")

    # 3. Track 3 MPL-WGM finite disk evaluation + outer wall clearance enforcement
    d_disk = _make_mpl_wgm_disk()
    r_disk = evaluate_cavity_v4(d_disk, ng=161, n_mc=8, n_direct_mc=0, run_systematic=True, k_eigs=12, tol=3e-4)
    print(
        f"  Track 3 MPL-WGM disk: gate={r_disk['gate_ok']}, conv={r_disk['solver_converged']}, "
        f"lam={r_disk['lambda0_nm']:.2f}nm, Q_ideal={r_disk['Q_ideal']:.1f}, Q_worst={r_disk['Q_worst']:.1f}, "
        f"Vm={r_disk['Vm_over_lambda_n_cubed']:.2f}, S_wall={r_disk['S_wall']:.3f}, SCORE={r_disk['SCORE']:.4f}",
        flush=True,
    )
    if not (r_disk["gate_ok"] and r_disk["solver_converged"] and r_disk["S_wall"] > 0.0 and r_disk["Q_ideal"] > 50.0):
        failures.append(f"AC-06 MPL-WGM disk failed: {r_disk}")

    d_disk_bad_edge = copy.deepcopy(d_disk)
    d_disk_bad_edge["outer_boundary"]["outer_radius_nm"] = 1440.0  # w_edge < 40 nm
    ok_de, msg_de, _ = check_fabrication_gates(d_disk_bad_edge)
    if ok_de:
        failures.append("AC-06 failed to reject disk with w_edge < 40 nm")

    # 4. Track 2 DFM-1D nanobeam evaluation (rectangular grid) + Regime B sapphire check
    d_beam = _make_dfm_1d_nanobeam()
    r_beam = evaluate_cavity_v4(d_beam, ng=161, n_mc=8, n_direct_mc=0, run_systematic=True, k_eigs=10, tol=3e-4)
    print(
        f"  Track 2 DFM-1D nanobeam: gate={r_beam['gate_ok']}, conv={r_beam['solver_converged']}, "
        f"grid=({r_beam['diagnostics']['ngx']}x{r_beam['diagnostics']['ngy']}), lam={r_beam['lambda0_nm']:.2f}nm, "
        f"Q_ideal={r_beam['Q_ideal']:.1f}, Q_worst={r_beam['Q_worst']:.1f}, S_wall={r_beam['S_wall']:.3f}, SCORE={r_beam['SCORE']:.4f}",
        flush=True,
    )
    if not (r_beam["gate_ok"] and r_beam["solver_converged"] and r_beam["S_wall"] > 0.0):
        failures.append(f"AC-06 DFM-1D nanobeam failed: {r_beam}")

    # 5. Regime B Sapphire & Sac_t=350 checks
    r_sap = evaluate_cavity_v4(d_disk, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, regime="B_sapphire", k_eigs=10, tol=3e-4)
    r_sac = evaluate_cavity_v4(d_disk, ng=161, n_mc=8, n_direct_mc=0, run_systematic=False, regime="A_sac300", k_eigs=10, tol=3e-4)
    print(
        f"  Regime check (MPL-WGM): B_sapphire Q_ideal={r_sap['Q_ideal']:.1f} (lam={r_sap['lambda0_nm']:.2f}nm), "
        f"A_sac300 Q_sub={r_sac['Q_sub']:.1f}",
        flush=True,
    )
    if not (r_sap["solver_converged"] and r_sac["solver_converged"] and r_sac["Q_sub"] < 1.0e9):
        failures.append(f"AC-06 regime check failed: sap={r_sap}, sac={r_sac}")

    # 6. No Q_retention inversion: raising Q_ideal at fixed Q_robust MUST strictly raise SCORE
    base_m = {
        "Q_ideal": 10000.0,
        "Q_robust_sigma3": 4500.0,
        "Q_sys_min": 4500.0,
        "Q_retention": 0.45,
        "Vm_over_lambda_n_cubed": 2.5,
        "dVm_rel_sigma3nm": 0.08,
        "cm_drift_over_a": 0.15,
        "Q0_over_Q1": 12.0,
        "delta_lambda_nm": 8.0,
        "Gamma_GaN": 0.82,
        "S_wall": 1.0,
        "lambda0_nm": 440.0,
    }
    hi_m = dict(base_m, Q_ideal=25000.0, Q_retention=0.18)
    s_lo, _ = compute_v4_score(base_m)
    s_hi, _ = compute_v4_score(hi_m)
    print(f"  No retention-inversion: Q_ideal=10k S={s_lo:.5f} < Q_ideal=25k (same Q_rob) S={s_hi:.5f}", flush=True)
    if not (s_hi > s_lo):
        failures.append(f"AC-06 retention inversion still present: {s_lo} vs {s_hi}")

    # 7. Exact local-stencil Adjoint Gradient verification against finite differences
    d_adj = _make_w1_row1(138.0, 33.0, 0.16, t_nm=160.0, max_r=1500.0)
    g_res = compute_hole_gradients_v4(d_adj, ng=121, step_nm=0.5)
    if not g_res.get("ok"):
        failures.append(f"AC-06 adjoint failed: {g_res}")
        return
    dlam_adj = np.asarray(g_res["d_lambda_dxy"], dtype=np.float64)
    # Pick the hole with largest |d_lambda/dx| + |d_lambda/dy| for finite-difference cross-check
    mags = np.linalg.norm(dlam_adj, axis=1)
    top_idx = int(np.argmax(mags))
    axis = 0 if abs(dlam_adj[top_idx, 0]) >= abs(dlam_adj[top_idx, 1]) else 1
    fd_step = 1.0
    d_p = copy.deepcopy(d_adj)
    d_m = copy.deepcopy(d_adj)
    d_p["holes_nm"][top_idx][axis] += fd_step
    d_m["holes_nm"][top_idx][axis] -= fd_step
    # Evaluate raw unaligned eigensolve on same grid to match adjoint frame
    from eat.evaluators.v4.grid_eps import build_grid_material
    from eat.evaluators.v4.maxwell25d import PML_THICKNESS_UM, assemble_maxwell_operator, solve_raw_eigenpairs
    from eat.evaluators.v4.rad3d import build_cavity_modes, select_modes
    from eat.evaluators.v4.slab3d import LAMBDA_REF_NM, UM_SCALE, estimate_pitch_and_fill, solve_slab3d

    cal_p = load_calibration()["params"]
    def _raw_lam(des: dict[str, Any]) -> float:
        hxy = np.asarray([(h[0], h[1]) for h in des["holes_nm"]], dtype=np.float64)
        hr = np.asarray([h[2] for h in des["holes_nm"]], dtype=np.float64)
        _, fa = estimate_pitch_and_fill(hxy, 33.0)
        sl = solve_slab3d(160.0, fa, LAMBDA_REF_NM, c_eps_eff=float(cal_p.get("c_eps_eff", 1.0)))
        cx0, cy0 = float(np.mean(hxy[:, 0])), float(np.mean(hxy[:, 1]))
        mr = float(np.max(np.hypot(hxy[:, 0] - cx0, hxy[:, 1] - cy0) + hr)) / UM_SCALE
        lu = 2.0 * (max(mr, 1.90) + 0.45 + PML_THICKNESS_UM)
        mt = build_grid_material(hxy, hr, sl, ng=121, L_um=lu)
        Lo, pm = assemble_maxwell_operator(mt, sl)
        rm = solve_raw_eigenpairs(Lo, pm, mt, k_eigs=10, tol=3e-4)
        ms = build_cavity_modes(rm, mt, sl, pm, cal_p)
        return select_modes(ms)["primary"].lambda_nm

    fd_val = (_raw_lam(d_p) - _raw_lam(d_m)) / (2.0 * fd_step)
    adj_val = float(dlam_adj[top_idx, axis])
    rel_err = abs(adj_val - fd_val) / max(abs(fd_val), 1.0e-5)
    print(f"  Adjoint d(lam)/dx check (hole #{top_idx}, axis={axis}): adj={adj_val:+.5f}, FD={fd_val:+.5f}, rel_err={rel_err:.3f}", flush=True)
    if rel_err > 0.15 or (adj_val * fd_val <= 0.0 and abs(fd_val) > 1.0e-4):
        failures.append(f"AC-06 adjoint vs FD mismatch: adj={adj_val}, fd={fd_val}, rel_err={rel_err}")


def main() -> int:
    t0 = time.perf_counter()
    designs = _load_designs()
    failures: list[str] = []

    test_ac01_performance_ram_concurrency(failures)
    test_ac02_physics_symmetry_sanity(designs, failures)
    test_ac03_calibration_antigoodhart(failures)
    test_ac05_blackbox_failclosed_correlation(designs, failures)
    test_ac06_rev4_multitopology_and_adjoint(designs, failures)

    dt = time.perf_counter() - t0
    print(f"\n=== Acceptance Suite Finished in {dt:.1f}s (failures={len(failures)}) ===", flush=True)
    if failures:
        for f in failures:
            print("FAIL:", f, flush=True)
        return 1
    print("ALL AC-01, AC-02, AC-03(Audit), AC-05, AC-06(rev4) CHECKS PASSED.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
