import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_sg(a_nm=193.8, r0_nm=39.0, t_nm=150.0, p=2.0, sigma_d=550.0, A=152.7, R_max=1650.0):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max:
                continue
            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}

def build_cubic(a_nm=193.8, r0_nm=39.0, t_nm=150.0, A=220.0, R_c=1050.0, el=1.10, R_max=1650.0):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max:
                continue
            if r0 > 1e-4:
                r_sc = math.hypot(x0 / el, y0)
                xi = r_sc / R_c
                u = A * xi * ((1.0 - xi * xi) ** 2) if xi < 1.0 else 0.0
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}

print("--- Super-Gaussian sweep across R_max and A ---")
for rmax in [1450.0, 1550.0, 1620.0, 1650.0, 1720.0]:
    for A_try in [135.0, 145.0, 150.0, 152.0]:
        c = build_sg(A=A_try, R_max=rmax)
        ok, viols, meta = s3.check_gates(c)
        if not ok: continue
        res = s3.predict(c, n_mc=8)
        sol = s3.solve_physics_v3(meta['coords'], meta['radii'], meta['t_nm'], meta['a_eff_nm'])
        print(f"SG Rmax={rmax:.0f} A={A_try:5.1f} | SCORE={res['SCORE']:.6f} Vm={res['Vm_over_lambda_n_cubed']:.3f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f} mur={sol['max_ur_nm']:.2f}")

print("\n--- Cubic Taper sweep across R_max and A ---")
for rmax in [1450.0, 1550.0, 1620.0, 1650.0, 1720.0]:
    for A_try in [190.0, 205.0, 215.0, 225.0]:
        c = build_cubic(A=A_try, R_max=rmax)
        ok, viols, meta = s3.check_gates(c)
        if not ok: continue
        res = s3.predict(c, n_mc=8)
        sol = s3.solve_physics_v3(meta['coords'], meta['radii'], meta['t_nm'], meta['a_eff_nm'])
        print(f"Cubic Rmax={rmax:.0f} A={A_try:5.1f} | SCORE={res['SCORE']:.6f} Vm={res['Vm_over_lambda_n_cubed']:.3f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f} mur={sol['max_ur_nm']:.2f}")
