import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
from eat.evaluators.v3.surrogate_v3 import predict, check_gates

SQRT3_2 = math.sqrt(3.0) / 2.0

# -------------------------------------------------------------
# Family 1: Tightly Bound Anisotropic Super-Gaussian
# -------------------------------------------------------------
def build_tight_super_gaussian(
    a_nm=193.8,
    r0_nm=39.28,
    t_nm=150.5,
    A_core=142.0,
    sigmax=480.0,
    sigmay=420.0,
    p_core=2.15,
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
                u = A_core * s * math.exp(-(s ** p_core))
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

# -------------------------------------------------------------
# Family 2: Gentle Adiabatic Cubic Taper
# -------------------------------------------------------------
def build_adiabatic_cubic_taper(
    a_nm=193.8,
    r0_nm=39.28,
    t_nm=150.5,
    A_cubic=220.0,
    R_c=1100.0,
    ellipticity=1.12, # sigmax/sigmay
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
                # Elliptic scaled radius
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
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

# -------------------------------------------------------------
# Family 3: Harmonic Multi-Envelope (Bichromatic Taper)
# -------------------------------------------------------------
def build_harmonic_multi_envelope(
    a_nm=193.8,
    r0_nm=39.28,
    t_nm=150.5,
    A1=45.0,
    sig1_x=340.0,
    sig1_y=280.0,
    p1=2.0,
    A2=95.0,
    sig2=680.0,
    p2=3.2,
    alpha_conduit=-0.15,
    r_cond=700.0,
    s_cond=150.0,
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
                s1 = math.hypot(x0 / sig1_x, y0 / sig1_y)
                u1 = A1 * s1 * math.exp(-(s1 ** p1))

                s2 = r0 / sig2
                u2 = A2 * s2 * math.exp(-(s2 ** p2))

                cos2_th = (x0 * x0) / (r0 * r0)
                w_cond = math.exp(-(((r0 - r_cond) / s_cond) ** 2))
                u_mod = (u1 + u2) * (1.0 + alpha_conduit * cos2_th * w_cond)

                x = x0 + u_mod * (x0 / r0)
                y = y0 + u_mod * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

def eval_and_report(name, cand):
    res = predict(cand, n_mc=4)
    score = res.get("SCORE", 0.0)
    vm = res.get("Vm_over_lambda_n_cubed")
    qid = res.get("Q_ideal")
    qrob = res.get("Q_robust_sigma3")
    drift = res.get("cm_drift_over_a")
    dlam = res.get("delta_lambda_nm")
    qratio = res.get("Q0_over_Q1")
    gamma = res.get("Gamma_GaN")
    diag = res.get("diagnostics", {})
    max_ur = diag.get("max_ur_nm")
    w_min = diag.get("w_min_nm")
    print(f"=== {name} ===")
    print(f"  SCORE: {score:.6f} | Vm: {vm:.4f} | Q_ideal: {qid} | Q_rob: {qrob} | drift: {drift:.4f}")
    print(f"  Q0/Q1: {qratio} | dlam: {dlam} | Gamma: {gamma:.4f} | max_ur: {max_ur:.2f} | w_min: {w_min:.2f}")
    print(f"  Vm_pde: {diag.get('Vm_pde_norm'):.4f} | Vm_pert: {diag.get('Vm_pert_norm'):.4f} | fft_lc: {diag.get('fft_lc_frac'):.3e}")
    return res

if __name__ == "__main__":
    c1 = build_tight_super_gaussian()
    eval_and_report("Family 1: Tightly Bound Super-Gaussian", c1)

    c2 = build_adiabatic_cubic_taper()
    eval_and_report("Family 2: Gentle Adiabatic Cubic Taper", c2)

    c3 = build_harmonic_multi_envelope()
    eval_and_report("Family 3: Harmonic Multi-Envelope", c3)
