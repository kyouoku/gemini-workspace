#!/usr/bin/env python3
"""Investigate E4 Q_in clamping and official evaluator Q_rad ceiling."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

import eval as official_eval
import evaluators.evaluator_e4_gauss_bragg as e4_eval
import candidate.cavity_design as current_design

def inspect_e4_and_official():
    cand = current_design.build_cavity()
    coords = [(float(pt[0]), float(pt[1])) for pt in cand["holes_nm"]]
    r0_nm = float(cand["hole_radius_nm"])
    t_nm = float(cand["slab_thickness_nm"])

    rad_stats = e4_eval._extract_radial_statistics(coords, r0_nm)
    var_sol = e4_eval._solve_variational_envelope(coords, r0_nm, t_nm, rad_stats, p_meta=2.20)
    ideal_res = e4_eval._compute_bragg_and_radiation(coords, r0_nm, t_nm, rad_stats, var_sol)

    print("=== E4 GAUSS-BRAGG DETAILED BREAKDOWN ===")
    print("a_outer:", rad_stats["a_outer"])
    print("f_bulk:", rad_stats["f_bulk"])
    print("n_eff:", var_sol["n_eff"])
    print("chirp_span:", var_sol["chirp_span"])
    print("sigma_env:", var_sol["sigma_env_nm"])

    a_outer = rad_stats["a_outer"]
    chirp_span = var_sol["chirp_span"]
    a_bragg_eff = a_outer * (1.0 + 0.35 * chirp_span)
    u_norm = a_bragg_eff / 440.0
    u_target = 1.0 / (2.0 * var_sol["n_eff"] * math.sqrt(3.0) / 2.0)
    detuning = abs(u_norm - u_target) / u_target
    delta_eps_rel = rad_stats["f_bulk"] * (var_sol["n_slab"]**2 - 1.0) / (var_sol["n_eff"]**2)
    raw_kappa = 0.52 * delta_eps_rel * math.exp(-3.5 * (detuning ** 2))

    print(f"u_norm: {u_norm:.4f}, u_target: {u_target:.4f}, detuning: {detuning:.4f}")
    print(f"delta_eps_rel: {delta_eps_rel:.4f}")
    print(f"raw_kappa: {raw_kappa:.6f} vs floor 0.040000")
    print(f"effective kappa_a: {ideal_res['kappa_a']:.6f}")
    print(f"n_rings_eff: {ideal_res['n_rings_eff']:.4f}")
    trans_in = math.exp(-2.0 * ideal_res['kappa_a'] * ideal_res['n_rings_eff'])
    print(f"trans_in: {trans_in:.6f}")
    print(f"Q_in_0: {ideal_res['Q_in_0']:.2f}")
    print(f"Q_out_0: {ideal_res['Q_out_0']:.2f}")
    print(f"Q_ideal: {ideal_res['Q_ideal']:.2f}")
    print(f"Q_1: {ideal_res['Q_1']:.2f}")
    print(f"Q0_over_Q1: {ideal_res['Q0_over_Q1']:.4f}")

inspect_e4_and_official()
