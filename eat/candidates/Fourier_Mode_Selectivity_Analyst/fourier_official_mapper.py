#!/usr/bin/env python3
"""Ultra-fast (50ms/point) Fourier-space and Edge leakage mapper for Official Evaluator v2.0.
Maps how outer dipole leak channels (rs, ss, alpha) and core parameters affect:
- edge1_frac (energy of psi1 outside 1650 nm)
- edge_fraction (energy of psi0 outside 1750 nm)
- q0_over_q1 in official evaluator v2.0
- q_rad, q_lat, q_ideal
- vm_norm
"""
import math, sys, time
from pathlib import Path
repo_root = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_root))

from eat.eval import check_fabrication_gates, solve_envelope_and_physics

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(
    a_nm=195.340, r0_nm=39.00, t_nm=150.0,
    A_nm=168.50, sigmax_nm=538.20, sigmay_nm=493.40, p_power=2.20,
    rs_nm=725.0, ss_nm=130.0, alpha=-0.235,
    r_outer_leak_nm=0.0, s_outer_leak_nm=150.0, alpha_outer=0.0,
    max_radius_nm=2000.0,
):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u_core = A_nm * s * math.exp(-(s ** p_power))
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak = math.exp(-(((r0 - rs_nm) / ss_nm) ** 2))
                mod = 1.0 + alpha * cos2_theta * w_leak
                if r_outer_leak_nm > 0 and abs(alpha_outer) > 1e-5:
                    w_leak2 = math.exp(-(((r0 - r_outer_leak_nm) / s_outer_leak_nm) ** 2))
                    mod += alpha_outer * cos2_theta * w_leak2
                u = u_core * mod
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}

print("=== Mapping Official Evaluator v2.0 Mode Selectivity ===", flush=True)

# 1. Baseline
base = make_cavity()
ok, msg, geom = check_fabrication_gates(base)
holes = [(float(h[0]), float(h[1])) for h in base["holes_nm"]]
radii = [geom["r0_nm"]] * len(holes)
r_base = solve_envelope_and_physics(holes, radii, geom["t_nm"], geom["a_eff_nm"])
print(f"BASELINE: Q_ideal={r_base['q_ideal']:.1f}, Q_rad={r_base['q_rad']:.1f}, Q_lat={r_base['q_lat']:.1f}, Vm={r_base['vm_norm']:.3f}, Q0/Q1={r_base['q0_over_q1']:.3f}", flush=True)

# 2. Sweep outer dipole leak channel radius (r_outer_leak) and amplitude (alpha_outer)
print("\n--- Sweep Outer Dipole Leak Channel: r_out in [1000, 1600] nm, alpha_out in [-0.50, 0.0] ---", flush=True)
best_q0q1 = 0.0
best_cfg = None

for r_out in [1000.0, 1150.0, 1300.0, 1450.0, 1600.0]:
    for s_out in [120.0, 180.0, 240.0]:
        for a_out in [-0.15, -0.30, -0.45]:
            c = make_cavity(r_outer_leak_nm=r_out, s_outer_leak_nm=s_out, alpha_outer=a_out)
            ok, msg, geom = check_fabrication_gates(c)
            if not ok:
                continue
            holes = [(float(h[0]), float(h[1])) for h in c["holes_nm"]]
            res = solve_envelope_and_physics(holes, radii, geom["t_nm"], geom["a_eff_nm"])
            if res["q0_over_q1"] > best_q0q1:
                best_q0q1 = res["q0_over_q1"]
                best_cfg = (r_out, s_out, a_out, res)
            if res["q0_over_q1"] > 2.0:
                print(f"r_out={r_out:.0f}, s_out={s_out:.0f}, a_out={a_out:.2f} | Q0/Q1={res['q0_over_q1']:.3f} | Q_ideal={res['q_ideal']:.1f} (rad={res['q_rad']:.1f}, lat={res['q_lat']:.1f}) | Vm={res['vm_norm']:.3f} | w_min={geom['w_min_nm']:.1f}", flush=True)

if best_cfg:
    r_out, s_out, a_out, res = best_cfg
    print(f"\nBEST CONFIG: r_out={r_out}, s_out={s_out}, a_out={a_out} => Q0/Q1={res['q0_over_q1']:.3f}, Q_ideal={res['q_ideal']:.1f}, Vm={res['vm_norm']:.3f}", flush=True)
else:
    print("\nNo config reached Q0/Q1 > 2.0 in simple additive outer leak", flush=True)
