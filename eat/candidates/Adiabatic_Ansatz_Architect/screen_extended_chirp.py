#!/usr/bin/env python3
"""Targeted Co-Tuning of Extended Adiabatic Chirp:
A_ext in [1.0, 8.0] nm to achieve:
1. E6 Q0/Q1 >= 4.5 ~ 6.0+
2. E3 Vm in [2.5, 2.9] (NO perturbation inversion!)
3. Consensus Vm in [2.50, 2.65] (f_vm ~ 1.12 sweet spot)
4. Q_ideal >= 1550 ~ 1700+
5. Composite SCORE > 0.320+!
"""
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import fast_ansatz_screener as screener

sx_base = 538.20
sy_base = 493.40
p_base = 2.20

print("=== Screen: A_ext and A_base Co-Tuning for Extended Adiabatic Chirp ===", flush=True)

# s_cut in [2.0, 2.4, 2.8]
# A_ext in [2.0, 4.0, 6.0, 8.0]
# A_base in [165.0, 168.5, 172.0]
results = []
for sc in [2.2, 2.6, 3.0]:
    for A_ext in [1.5, 3.0, 5.0, 7.0]:
        for A_base in [166.0, 168.5, 171.0]:
            def disp_ext(x0, y0, r0, sc_v=sc, A2_v=A_ext, A1_v=A_base):
                s = math.hypot(x0 / sx_base, y0 / sy_base)
                u1 = A1_v * s * math.exp(-(s ** p_base))
                u2 = A2_v * math.sin(math.pi * s / sc_v) * math.exp(-((s / sc_v) ** 2))
                u = u1 + u2
                return u * (x0 / r0), u * (y0 / r0)

            cand = screener.build_cand_from_disp(disp_ext, f"sc{sc:.1f}_A2_{A_ext:.1f}_A1_{A_base:.1f}")
            res = screener.fast_eval_design(cand)
            if res.get("gate_ok"):
                sc_score = res["SCORE"]
                results.append((sc_score, sc, A_ext, A_base, res))
                print(f"sc={sc:.1f}, A2={A_ext:4.1f}, A1={A_base:5.1f} | SCORE={sc_score:.6f} | Q={res['Q_ideal']:.1f} | Q01={res['Q0_over_Q1']:.3f} (E1={res['E1_Q01']:.2f}, E6={res['E6_Q01']:.2f}) | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f})", flush=True)

results.sort(key=lambda x: x[0], reverse=True)
print("\n=== TOP 5 CONFIGURATIONS ===", flush=True)
for sc_score, sc, A_ext, A_base, res in results[:5]:
    print(f"SCORE={sc_score:.6f} | sc={sc:.1f}, A2={A_ext:4.1f}, A1={A_base:5.1f} | Q={res['Q_ideal']:.1f} | Q01={res['Q0_over_Q1']:.3f} | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f})")
