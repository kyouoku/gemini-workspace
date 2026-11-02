import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm, r0_nm, t_nm, A_nm, sigma_d, p):
    holes = []
    n_rings = 12
    max_radius_nm = 2000.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A_nm * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("=== Investigating Vm vs (a, max_ur) ===")
# Test grid of a in [190, 196] and max_ur in [10, 80]
for a in [190.0, 192.0, 193.5, 193.9, 194.0, 194.1, 195.0]:
    for A in [50.0, 100.0, 140.0, 160.0]:
        design = make_cavity(a, 39.0, 150.0, A, 550.0, 2.2)
        gate_ok, _, meta = surrogate_v3.check_gates(design)
        res = surrogate_v3.solve_physics_v3(meta["coords"], meta["radii"], meta["t_nm"], meta["a_eff_nm"])
        a_ref, _ = surrogate_v3._fit_reference_lattice_vec(meta["coords"], meta["nn_dists"])
        print(f"a_nom={a:.1f}, A={A:.1f} | a_ref={a_ref:.2f}, max_ur={res['max_ur_nm']:.2f} | Vm={res['Vm_over_lambda_n_cubed']:.4f}, Vm_pde={res['Vm_pde_norm']:.4f}, Vm_pert={res['Vm_pert_norm']:.4f}, Q_ideal={res['Q_ideal']:.1f}")
