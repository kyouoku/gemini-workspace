import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cavity_candidate(
    a_nm=193.80,
    r0_nm=39.28,
    t_nm=150.5,
    A_cubic=200.0,
    R_c=1100.0,
    ellipticity=1.10,
    n_rings=14,
):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > 2490.0:
                continue

            if r0 > 1e-4:
                r_sc = math.hypot(x0 / ellipticity, y0)
                xi = r_sc / R_c
                if xi < 1.0:
                    u = A_cubic * xi * ((1.0 - xi * xi) ** 2)
                else:
                    u = 0.0
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((x, y))

    return {
        "name": "gentle_adiabatic_cubic_taper_v1",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "A_cubic": A_cubic,
            "R_c": R_c,
            "ellipticity": ellipticity,
        },
    }

if __name__ == "__main__":
    cand = build_cavity_candidate()
    print("Testing candidate with official surrogate_v3...")
    ok, viols, meta = s3.check_gates(cand)
    print("Gate OK:", ok)
    if not ok:
        print("Violations:", viols)
        sys.exit(1)

    print(f"Holes: {len(cand['holes_nm'])}, w_min: {meta['w_min_nm']:.2f} nm, a_eff: {meta['a_eff_nm']:.2f} nm")
    
    sol = s3.solve_physics_v3(meta['coords'], meta['radii'], meta['t_nm'], meta['a_eff_nm'])
    print(f"Ideal Physics: Vm={sol['Vm_over_lambda_n_cubed']:.4f}, max_ur={sol['max_ur_nm']:.2f} nm, Q_id={sol['Q_ideal']:.2f}, r_cm={sol['r_cm_nm']:.4f} nm")
    
    res = s3.predict(cand, n_mc=16)
    print("\nPredict (16 MC runs):")
    for k, v in res.items():
        if k != "gate_violations":
            print(f"  {k}: {v}")
