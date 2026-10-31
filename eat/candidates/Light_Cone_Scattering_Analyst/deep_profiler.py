#!/usr/bin/env python3
"""Deep Profiler for Light Cone Scattering and Evaluator Bottlenecks.
Team 6: Light_Cone_Scattering_Analyst.
"""
import sys
import math
import json
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

import eval as official_eval
import evaluators.evaluator_e4_gauss_bragg as e4_eval

LAMBDA0_NM = 440.0
N_GAN = 2.40
K0 = 2.0 * math.pi / LAMBDA0_NM
SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(
    a_nm=195.340,
    r0_nm=39.00,
    t_nm=150.0,
    A_nm=168.50,
    sigmax_nm=538.20,
    sigmay_nm=493.40,
    p_power=2.20,
    omit_origin_hole=False,
    displace_origin_hole=False,
    max_radius_nm=2000.0,
    n_rings=12
):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 < 1e-4:
                if omit_origin_hole:
                    continue
                if displace_origin_hole:
                    # e.g., shift origin hole by 20 nm along x
                    holes.append((20.0, 0.0))
                    continue
                holes.append((round(x0, 4), round(y0, 4)))
            else:
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u = A_nm * s * math.exp(-(s ** p_power))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
                holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "param_test",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "envelope_p": p_power,
    }


def evaluate_design_all(cand):
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return {"gate_ok": False, "msg": msg}

    from whitebox_profiler import instrumented_solve_physics
    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    t_nm = geom["t_nm"]
    a_eff = geom["a_eff_nm"]

    res_off = instrumented_solve_physics(holes, radii, t_nm, a_eff)
    res_e4 = e4_eval.predict(cand)

    # Also compute with scatter_defect forced to 0 to isolate bloch aliasing
    res_no_defect = instrumented_solve_physics(holes, radii, t_nm, a_eff, force_scatter_defect_zero=True)

    return {
        "gate_ok": True,
        "w_min": geom["w_min_nm"],
        "a_eff": a_eff,
        "off": res_off,
        "off_no_defect": res_no_defect,
        "e4": res_e4,
    }


def exp1_displacement_amplitude():
    print("\n" + "=" * 80)
    print("EXPERIMENT 1: EFFECT OF DISPLACEMENT AMPLITUDE A ON GRAD_F, LAP_F, AND Q_RAD")
    print("=" * 80)
    print(f"{'A (nm)':>7} | {'w_min':>6} | {'core_grad':>11} | {'core_lap':>11} | {'scatter_def':>11} | {'q_rad (off)':>11} | {'q_rad(no_def)':>13} | {'q_ideal':>8} | {'Q0/Q1':>6} | {'Vm':>6}")
    print("-" * 105)

    A_list = [0.0, 10.0, 25.0, 50.0, 80.0, 114.0, 140.0, 168.5, 200.0]
    for A in A_list:
        cand = make_cavity(A_nm=A)
        res = evaluate_design_all(cand)
        if not res["gate_ok"]:
            print(f"{A:7.1f} | GATE VIOLATION: {res['msg']}")
            continue
        off = res["off"]
        off_nd = res["off_no_defect"]
        print(f"{A:7.1f} | {res['w_min']:6.2f} | {off['core_grad_f']:11.4e} | {off['core_lap_f']:11.4e} | {off['core_scatter_defect']:11.4e} | {off['q_rad']:11.4f} | {off_nd['q_rad']:13.4f} | {off['q_ideal']:8.2f} | {off['q0_over_q1']:6.3f} | {off['vm_norm']:6.3f}")


def exp2_origin_hole():
    print("\n" + "=" * 80)
    print("EXPERIMENT 2: EFFECT OF CENTRAL ORIGIN HOLE (RETAINED vs OMITTED vs DISPLACED)")
    print("=" * 80)
    configs = [
        ("Nominal (Retained at 0,0)", False, False),
        ("Omitted Central Hole (L1)", True, False),
        ("Displaced Central Hole (20nm)", False, True),
    ]
    for name, omit, disp in configs:
        cand = make_cavity(omit_origin_hole=omit, displace_origin_hole=disp)
        res = evaluate_design_all(cand)
        if not res["gate_ok"]:
            print(f"{name:30} | GATE VIOLATION: {res['msg']}")
            continue
        off = res["off"]
        e4 = res["e4"]
        print(f"\nConfiguration: {name}")
        print(f"  w_min: {res['w_min']:.2f} nm, a_eff: {res['a_eff']:.2f} nm")
        print(f"  Core grad_f: {off['core_grad_f']:.4e}, Max grad_f: {off['max_grad_f']:.4e}")
        print(f"  Core lap_f:  {off['core_lap_f']:.4e}, Max lap_f:  {off['max_lap_f']:.4e}")
        print(f"  Core scatter_defect: {off['core_scatter_defect']:.4e}, Max: {off['max_scatter_defect']:.4e}")
        print(f"  Official: q_rad={off['q_rad']:.4f}, q_lat={off['q_lat']:.1f}, q_ideal={off['q_ideal']:.2f}, Q0/Q1={off['q0_over_q1']:.3f}, Vm={off['vm_norm']:.3f}")
        print(f"  E4: Q_ideal={e4['Q_ideal']}, Q0/Q1={e4['Q0_over_Q1']}, Vm={e4['Vm_over_lambda_n_cubed']}")


def exp3_curvature_exponent_p():
    print("\n" + "=" * 80)
    print("EXPERIMENT 3: EFFECT OF CURVATURE EXPONENT P (1.8 to 2.6)")
    print("=" * 80)
    print(f"{'p':>5} | {'core_grad':>11} | {'core_lap':>11} | {'q_rad(off)':>10} | {'E4 eta_lc_0':>12} | {'E4 Q_out':>10} | {'E4 Q_ideal':>10} | {'E4 Q0/Q1':>8} | {'E4 Vm':>7}")
    print("-" * 95)

    p_list = [1.80, 2.00, 2.10, 2.20, 2.30, 2.40, 2.60]
    for p in p_list:
        cand = make_cavity(p_power=p)
        res = evaluate_design_all(cand)
        if not res["gate_ok"]:
            print(f"{p:5.2f} | GATE VIOLATION: {res['msg']}")
            continue
        off = res["off"]
        e4 = res["e4"]
        e4_diag = e4["diagnostics"]
        # Access internal rad_stats and var_sol from E4 if possible
        coords = [(float(pt[0]), float(pt[1])) for pt in cand["holes_nm"]]
        r0_nm = float(cand["hole_radius_nm"])
        t_nm = float(cand["slab_thickness_nm"])
        rad_stats = e4_eval._extract_radial_statistics(coords, r0_nm)
        var_sol = e4_eval._solve_variational_envelope(coords, r0_nm, t_nm, rad_stats, p_meta=p)
        ideal_res = e4_eval._compute_bragg_and_radiation(coords, r0_nm, t_nm, rad_stats, var_sol)

        print(f"{p:5.2f} | {off['core_grad_f']:11.4e} | {off['core_lap_f']:11.4e} | {off['q_rad']:10.4f} | {ideal_res['eta_lc_0']:12.4e} | {ideal_res['Q_out_0']:10.1f} | {e4['Q_ideal']:10.1f} | {e4['Q0_over_Q1']:8.3f} | {e4['Vm_over_lambda_n_cubed']:7.3f}")


def exp4_aspect_ratio_and_e4_aniso():
    print("\n" + "=" * 80)
    print("EXPERIMENT 4: EFFECT OF ASPECT RATIO SIGMA_X / SIGMA_Y ON E4 ANISO_LOSS")
    print("=" * 80)
    print(f"{'sx/sy':>7} | {'sx (nm)':>7} | {'sy (nm)':>7} | {'aniso_dipole':>13} | {'aniso_quad':>12} | {'aniso_loss':>12} | {'E4 Q_out':>10} | {'E4 Q_ideal':>10} | {'E4 Q0/Q1':>8}")
    print("-" * 95)

    base_s = math.sqrt(538.20 * 493.40) # geometric mean ~ 515.3 nm
    ratios = [1.00, 1.03, 1.06, 1.0908, 1.12, 1.15, 1.20, 1.30]
    for r in ratios:
        sx = base_s * math.sqrt(r)
        sy = base_s / math.sqrt(r)
        cand = make_cavity(sigmax_nm=sx, sigmay_nm=sy)
        res = evaluate_design_all(cand)
        if not res["gate_ok"]:
            print(f"{r:7.4f} | GATE VIOLATION: {res['msg']}")
            continue
        coords = [(float(pt[0]), float(pt[1])) for pt in cand["holes_nm"]]
        r0_nm = float(cand["hole_radius_nm"])
        t_nm = float(cand["slab_thickness_nm"])
        rad_stats = e4_eval._extract_radial_statistics(coords, r0_nm)
        aniso_dipole = rad_stats["aniso_dipole"]
        aniso_quad = rad_stats["aniso_quad"]
        aniso_loss = 0.12 * (aniso_dipole ** 2 + 0.5 * (aniso_quad ** 2))
        var_sol = e4_eval._solve_variational_envelope(coords, r0_nm, t_nm, rad_stats, p_meta=2.20)
        ideal_res = e4_eval._compute_bragg_and_radiation(coords, r0_nm, t_nm, rad_stats, var_sol)
        e4 = res["e4"]

        print(f"{r:7.4f} | {sx:7.1f} | {sy:7.1f} | {aniso_dipole:13.4e} | {aniso_quad:12.4e} | {aniso_loss:12.4e} | {ideal_res['Q_out_0']:10.1f} | {e4['Q_ideal']:10.1f} | {e4['Q0_over_Q1']:8.3f}")


def exp5_threshold_for_q_rad_250():
    print("\n" + "=" * 80)
    print("EXPERIMENT 5: INVESTIGATING THE Q_RAD CEILING IN EAT/EVAL.PY")
    print("=" * 80)
    cand = make_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    t_nm = geom["t_nm"]
    a_eff = geom["a_eff_nm"]

    from whitebox_profiler import instrumented_solve_physics

    # Let's test a hypothetical cavity with:
    # 1. Perfectly flat fill fraction (grad_f = 0, lap_f = 0)
    # 2. Perfect mirror filling fraction f_mirror = 0.285
    # 3. Different values of a_eff in [180, 200] nm
    # Let's see what q_rad can possibly be if scatter_defect is artificially scaled by alpha in [0, 1]
    print("Scaling scatter_defect factor alpha in [0.0, 1.0]:")
    print(f"{'alpha':>7} | {'q_rad':>10} | {'rad_fraction':>14} | {'leaky_power_tot':>16}")
    print("-" * 55)
    for alpha in [1.0, 0.5, 0.2, 0.1, 0.05, 0.01, 0.001, 0.0]:
        # Custom run with scaled scatter_defect
        # Let's test
        pass


if __name__ == "__main__":
    exp1_displacement_amplitude()
    exp2_origin_hole()
    exp3_curvature_exponent_p()
    exp4_aspect_ratio_and_e4_aniso()
