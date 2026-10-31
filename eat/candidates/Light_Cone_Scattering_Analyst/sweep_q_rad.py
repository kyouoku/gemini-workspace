#!/usr/bin/env python3
"""Investigate if and when Q_rad > 250 in eat/eval.py."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

from deep_profiler import make_cavity, evaluate_design_all

def sweep_q_rad_potentials():
    print("=" * 80)
    print("SWEEPING PARAMETERS TO DISCOVER HOW TO ACHIEVE Q_RAD > 250 IN EAT/EVAL.PY")
    print("=" * 80)

    # Let's test combinations of:
    # 1. Lattice constant a in [185.0, 199.0]
    # 2. Envelope width sigmax, sigmay in [500, 1000]
    # 3. Displacement A in [10, 168.5]
    # 4. Exponent p in [2.0, 2.4]

    configs = [
        # (a, r0, A, sigma, p, label)
        (195.34, 39.0, 168.5, 515.0, 2.20, "Landed baseline"),
        (197.00, 39.0, 168.5, 515.0, 2.20, "Landed at a=197"),
        (199.00, 39.0, 168.5, 515.0, 2.20, "Landed at a=199"),
        (195.34, 39.0, 50.0, 515.0, 2.20, "Gentle A=50nm"),
        (197.00, 39.0, 50.0, 515.0, 2.20, "Gentle A=50nm, a=197"),
        (199.00, 39.0, 50.0, 515.0, 2.20, "Gentle A=50nm, a=199"),
        (195.34, 39.0, 25.0, 515.0, 2.20, "Gentle A=25nm"),
        (197.00, 39.0, 25.0, 515.0, 2.20, "Gentle A=25nm, a=197"),
        (199.00, 39.0, 25.0, 515.0, 2.20, "Gentle A=25nm, a=199"),
        (195.34, 39.0, 10.0, 515.0, 2.20, "Gentle A=10nm"),
        (197.00, 39.0, 10.0, 515.0, 2.20, "Gentle A=10nm, a=197"),
        (199.00, 39.0, 10.0, 515.0, 2.20, "Gentle A=10nm, a=199"),
        (199.00, 39.0, 5.0, 515.0, 2.20, "Gentle A=5nm, a=199"),
        (199.00, 39.0, 2.0, 515.0, 2.20, "Gentle A=2nm, a=199"),
        (199.00, 39.0, 0.0, 515.0, 2.20, "Unperturbed A=0nm, a=199"),
        # Wide envelopes
        (199.00, 39.0, 50.0, 750.0, 2.20, "Wide sigma=750, A=50, a=199"),
        (199.00, 39.0, 25.0, 750.0, 2.20, "Wide sigma=750, A=25, a=199"),
        (199.00, 39.0, 50.0, 950.0, 2.20, "Wide sigma=950, A=50, a=199"),
        (199.00, 39.0, 25.0, 950.0, 2.20, "Wide sigma=950, A=25, a=199"),
        (199.00, 39.0, 10.0, 950.0, 2.20, "Wide sigma=950, A=10, a=199"),
    ]

    print(f"{'Label':<32} | {'a':>6} | {'A':>5} | {'sig':>5} | {'w_min':>6} | {'q_rad':>9} | {'q_ideal':>8} | {'Q0/Q1':>6} | {'Vm':>6}")
    print("-" * 95)
    for a, r0, A, s, p, label in configs:
        cand = make_cavity(a_nm=a, r0_nm=r0, A_nm=A, sigmax_nm=s, sigmay_nm=s, p_power=p)
        res = evaluate_design_all(cand)
        if not res["gate_ok"]:
            print(f"{label:<32} | GATE VIOLATION: {res['msg']}")
            continue
        off = res["off"]
        print(f"{label:<32} | {a:6.2f} | {A:5.1f} | {s:5.0f} | {res['w_min']:6.2f} | {off['q_rad']:9.3f} | {off['q_ideal']:8.2f} | {off['q0_over_q1']:6.3f} | {off['vm_norm']:6.3f}")

sweep_q_rad_potentials()
