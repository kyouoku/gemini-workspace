#!/usr/bin/env python3
"""Co-tuning of Core Compression + Peripheral Dipole Leak Channel + Extended Fourier Sine Lobe.

Synergy:
1. Peripheral dipole leak channel along x-axis (alpha < 0 at r_sink ~ 650-750 nm) boosts E1_Q01.
2. Core amplitude A and sigma scale compresses Vm into [2.50, 2.65] (f_vm ~ 1.120).
3. Gentle outer sine lobe boosts E6_Q01.
"""
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import fast_ansatz_screener as screener

print("=== Screening Synergy Matrix ===", flush=True)

sx_base = 538.20
sy_base = 493.40
p_base = 2.20

best_candidates = []

for scale_sig in [0.96, 0.98, 1.00]:
    sx = sx_base * scale_sig
    sy = sy_base * scale_sig
    for A in [170.0, 174.0, 178.0]:
        for alpha in [-0.45, -0.35, -0.25]:
            for A_sine in [0.0, 2.0, 3.5]:
                def disp_synergy(x0, y0, r0, sx_v=sx, sy_v=sy, A_v=A, al_v=alpha, As_v=A_sine):
                    s = math.hypot(x0 / sx_v, y0 / sy_v)
                    u_core = A_v * s * math.exp(-(s ** p_base))
                    
                    # 1. Peripheral dipole leak channel along x-axis at r ~ 680 nm, sigma ~ 200 nm
                    w_leak = math.exp(-(((r0 - 680.0) / 200.0) ** 2))
                    cos2_theta = (x0 * x0) / (r0 * r0)
                    u_leak = u_core * (1.0 + al_v * cos2_theta * w_leak)
                    
                    # 2. Gentle outer sine lobe for E6 Fourier injection
                    if As_v > 0.0:
                        u_sine = As_v * math.sin(math.pi * r0 / 1400.0) * math.exp(-((r0 / 1400.0) ** 2))
                    else:
                        u_sine = 0.0
                    
                    u = u_leak + u_sine
                    return u * (x0 / r0), u * (y0 / r0)

                cand = screener.build_cand_from_disp(disp_synergy, f"s{scale_sig:.2f}_A{A:.0f}_al{alpha:+.2f}_As{A_sine:.1f}")
                res = screener.fast_eval_design(cand)
                if not res.get("gate_ok"):
                    continue

                vm = res["Vm"]
                q01 = res["Q0_over_Q1"]
                score = res["SCORE"]

                # We look for configurations that have higher Q01 than baseline (1.716) and Vm in [2.45, 2.70]
                if q01 >= 1.715 and 2.45 <= vm <= 2.75 and res["E3_Vm"] > 1.0:
                    best_candidates.append((score, q01, vm, scale_sig, A, alpha, A_sine, res))
                    print(f"s_sig={scale_sig:.2f}, A={A:5.1f}, al={alpha:+5.2f}, As={A_sine:3.1f} | SCORE={score:.6f} | Q01={q01:.4f} (E1={res['E1_Q01']:.3f}, E6={res['E6_Q01']:.3f}) | Vm={vm:.4f} (E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}", flush=True)

best_candidates.sort(key=lambda x: x[0], reverse=True)
print("\n=== TOP 5 HIGH-SCORE BREAKTHROUGH CANDIDATES ===", flush=True)
for item in best_candidates[:5]:
    sc, q01, vm, ss, a, al, asine, res = item
    print(f"SCORE={sc:.6f} | Q01={q01:.4f} (E1={res['E1_Q01']:.3f}, E6={res['E6_Q01']:.3f}) | Vm={vm:.4f} (E3={res['E3_Vm']:.2f}) | ss={ss:.2f}, A={a:.1f}, al={al:+.2f}, As={asine:.1f}")
