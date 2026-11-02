import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
from eat.evaluators.v3.surrogate_v3 import predict, check_gates, solve_physics_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_candidate_variant(
    ansatz_type="cubic",
    a_nm=193.95,
    r0_nm=39.28,
    t_nm=150.5,
    A=229.0,
    R_c=1050.0,
    ellipticity=1.08,
    p_exp=2.15,
    A1=45.0,
    A2=95.0,
    sig1_x=340.0,
    sig1_y=280.0,
    sig2=680.0,
    p2=3.0,
    alpha_conduit=0.0,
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
                if ansatz_type == "cubic":
                    # Gentle Adiabatic Cubic / Quartic Taper
                    r_sc = math.hypot(x0 / ellipticity, y0)
                    xi = r_sc / R_c
                    if xi < 1.0:
                        u = A * xi * ((1.0 - xi * xi) ** 2)
                    else:
                        u = 0.0
                elif ansatz_type == "super_gaussian":
                    # Tightly Bound Windowed Super-Gaussian
                    sigx = R_c
                    sigy = R_c / ellipticity
                    s = math.hypot(x0 / sigx, y0 / sigy)
                    u_raw = A * s * math.exp(-(s ** p_exp))
                    # Smooth C2 cutoff window between 0.8*max_R and max_R
                    if r0 > 1250.0:
                        win = 0.0
                    elif r0 > 950.0:
                        tau = (r0 - 950.0) / 300.0
                        win = 1.0 - (3.0 * tau**2 - 2.0 * tau**3)
                    else:
                        win = 1.0
                    u = u_raw * win
                elif ansatz_type == "harmonic_multi":
                    # Harmonic Multi-Envelope
                    s1 = math.hypot(x0 / sig1_x, y0 / sig1_y)
                    u1 = A1 * s1 * math.exp(-(s1 ** 2.0))
                    s2 = r0 / sig2
                    u2 = A2 * s2 * math.exp(-(s2 ** p2))
                    if alpha_conduit != 0.0:
                        cos2_th = (x0 * x0) / (r0 * r0)
                        w_cond = math.exp(-(((r0 - r_cond) / s_cond) ** 2))
                        u_tot = (u1 + u2) * (1.0 + alpha_conduit * cos2_th * w_cond)
                    else:
                        u_tot = u1 + u2
                    if r0 > 1250.0:
                        win = 0.0
                    elif r0 > 950.0:
                        tau = (r0 - 950.0) / 300.0
                        win = 1.0 - (3.0 * tau**2 - 2.0 * tau**3)
                    else:
                        win = 1.0
                    u = u_tot * win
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

if __name__ == "__main__":
    best_results = []
    
    print("Testing Family 2: Cubic Taper variants...")
    for Rc in [950.0, 1050.0, 1150.0, 1250.0]:
        for el in [1.00, 1.06, 1.10, 1.15]:
            for A_try in [225.0, 228.0, 230.0, 232.0]:
                c = build_candidate_variant(ansatz_type="cubic", R_c=Rc, ellipticity=el, A=A_try, a_nm=193.95)
                # Quick check gate and solve
                ok, _, meta = check_gates(c)
                if not ok: continue
                sol = solve_physics_v3(meta["coords"], meta["radii"], meta["t_nm"], meta["a_eff_nm"])
                mur = sol["max_ur_nm"]
                vm = sol["Vm_over_lambda_n_cubed"]
                qid = sol["Q_ideal"]
                if 5.0 <= mur < 66.0 and 1.5 <= vm <= 5.0:
                    res = predict(c, n_mc=2)
                    score = res.get("SCORE", 0.0)
                    best_results.append(("cubic", score, res, {"Rc": Rc, "el": el, "A": A_try}))
                    print(f"  [Cubic Rc={Rc:.0f} el={el:.2f} A={A_try:.1f}] SCORE={score:.6f} Vm={res['Vm_over_lambda_n_cubed']:.4f} Q_id={res['Q_ideal']:.1f} drift={res['cm_drift_over_a']:.4f} mur={mur:.2f}")

    print("\nTesting Family 1: Windowed Super-Gaussian variants...")
    for Rc in [450.0, 500.0, 550.0]:
        for el in [1.06, 1.10, 1.15]:
            for A_try in [138.0, 142.0, 145.0, 147.0]:
                c = build_candidate_variant(ansatz_type="super_gaussian", R_c=Rc, ellipticity=el, A=A_try, a_nm=193.95, p_exp=2.15)
                ok, _, meta = check_gates(c)
                if not ok: continue
                sol = solve_physics_v3(meta["coords"], meta["radii"], meta["t_nm"], meta["a_eff_nm"])
                mur = sol["max_ur_nm"]
                vm = sol["Vm_over_lambda_n_cubed"]
                qid = sol["Q_ideal"]
                if 5.0 <= mur < 66.0 and 1.5 <= vm <= 5.0:
                    res = predict(c, n_mc=2)
                    score = res.get("SCORE", 0.0)
                    best_results.append(("super_gaussian", score, res, {"Rc": Rc, "el": el, "A": A_try}))
                    print(f"  [SG Rc={Rc:.0f} el={el:.2f} A={A_try:.1f}] SCORE={score:.6f} Vm={res['Vm_over_lambda_n_cubed']:.4f} Q_id={res['Q_ideal']:.1f} drift={res['cm_drift_over_a']:.4f} mur={mur:.2f}")

    print("\nTesting Family 3: Harmonic Multi-Envelope variants...")
    for A1_try in [35.0, 42.0, 48.0]:
        for A2_try in [80.0, 95.0, 105.0]:
            c = build_candidate_variant(ansatz_type="harmonic_multi", A1=A1_try, A2=A2_try, a_nm=193.95)
            ok, _, meta = check_gates(c)
            if not ok: continue
            sol = solve_physics_v3(meta["coords"], meta["radii"], meta["t_nm"], meta["a_eff_nm"])
            mur = sol["max_ur_nm"]
            vm = sol["Vm_over_lambda_n_cubed"]
            qid = sol["Q_ideal"]
            if 5.0 <= mur < 66.0 and 1.5 <= vm <= 5.0:
                res = predict(c, n_mc=2)
                score = res.get("SCORE", 0.0)
                best_results.append(("harmonic_multi", score, res, {"A1": A1_try, "A2": A2_try}))
                print(f"  [Multi A1={A1_try:.1f} A2={A2_try:.1f}] SCORE={score:.6f} Vm={res['Vm_over_lambda_n_cubed']:.4f} Q_id={res['Q_ideal']:.1f} drift={res['cm_drift_over_a']:.4f} mur={mur:.2f}")

    best_results.sort(key=lambda x: x[1], reverse=True)
    print("\n=== TOP 5 CANDIDATES ===")
    for rank, (ftype, score, res, params) in enumerate(best_results[:5], 1):
        print(f"#{rank} {ftype} | SCORE: {score:.6f} | Vm: {res['Vm_over_lambda_n_cubed']:.4f} | Q_ideal: {res['Q_ideal']:.1f} | Q_rob: {res['Q_robust_sigma3']:.1f} | drift: {res['cm_drift_over_a']:.4f} | params: {params}")
