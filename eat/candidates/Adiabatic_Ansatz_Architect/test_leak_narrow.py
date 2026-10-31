import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
sys.path.insert(0, str(repo_eat / "candidates" / "Adiabatic_Ansatz_Architect"))
import fast_ansatz_screener as screener

sx = 538.20
sy = 493.40
p_base = 2.20
A = 168.50

print("Testing narrow leak grid around rs=750 nm:")
for rs in [720.0, 750.0, 780.0, 820.0]:
    for al in [-0.35, -0.25, -0.15, -0.08]:
        def disp_test(x0, y0, r0, rs_v=rs, al_v=al):
            s = math.hypot(x0 / sx, y0 / sy)
            u_core = A * s * math.exp(-(s ** p_base))
            w_leak = math.exp(-(((r0 - rs_v) / 120.0) ** 2))
            cos2_theta = (x0 * x0) / (r0 * r0)
            u = u_core * (1.0 + al_v * cos2_theta * w_leak)
            return u * (x0 / r0), u * (y0 / r0)

        cand = screener.build_cand_from_disp(disp_test, f"test_rs{rs}_al{al}")
        res = screener.fast_eval_design(cand)
        print(f"rs={rs:4.0f}, al={al:+5.2f} | Q01={res['Q0_over_Q1']:.4f} | E1_Q01={res['E1_Q01']:.3f} | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}")
