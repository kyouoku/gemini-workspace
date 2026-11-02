import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_scaled_conduit(
    a_nm=193.8,
    r0_nm=39.28,
    t_nm=150.5,
    A_core=145.0, # scaled from 168.5 to keep max_ur < 66.0
    sigmax=538.20,
    sigmay=493.40,
    p_core=2.20,
    rs_in=705.0,
    ss_in=130.0,
    alpha_in=-0.228,
    A_out_x=-50.0,
    A_out_y=6.0,
    r_out=1450.0,
    s_out=230.0,
    p_out=1.92,
    max_radius_nm=2420.0,
):
    holes = []
    n_rings = 14
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > 2490.0:
                continue

            if r0 > 1e-4:
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))

                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                cos4_theta = cos2_theta * cos2_theta
                sin2_theta = (y0 * y0) / (r0 * r0)
                sin4_theta = sin2_theta * sin2_theta

                s_o = (r0 - r_out) / s_out
                w_radial = math.exp(-(abs(s_o) ** p_out))
                u_out = (A_out_x * cos4_theta + A_out_y * sin4_theta) * w_radial

                u_total = u1 + u_out
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((x, y))

    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for Ac in [135.0, 140.0, 145.0, 150.0]:
    for Aox in [-40.0, -50.0, -60.0]:
        c = build_scaled_conduit(A_core=Ac, A_out_x=Aox, a_nm=193.8)
        ok, viols, meta = s3.check_gates(c)
        if not ok: continue
        sol = s3.solve_physics_v3(meta['coords'], meta['radii'], meta['t_nm'], meta['a_eff_nm'])
        mur = sol['max_ur_nm']
        vm = sol['Vm_over_lambda_n_cubed']
        qid = sol['Q_ideal']
        rcm = sol['r_cm_nm']
        print(f"Ac={Ac:5.1f} Aox={Aox:5.1f} | mur={mur:5.2f} | Vm={vm:5.3f} (pde={sol['Vm_pde_norm']:.3f}, pert={sol['Vm_pert_norm']:.3f}) | Q_id={qid:6.1f} | r_cm={rcm:5.2f}")
