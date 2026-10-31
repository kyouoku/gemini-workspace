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
a_nm = 195.340
r0_nm = 39.00
rs = 720.0
ss = 120.0
A = 168.50

print("Fine sweep of alpha around -0.22:", flush=True)
for al in [-0.24, -0.23, -0.22, -0.21, -0.20, -0.19]:
    def disp(x0, y0, r0, al_v=al):
        s = math.hypot(x0 / sx, y0 / sy)
        u_core = A * s * math.exp(-(s ** p_base))
        w_leak = math.exp(-(((r0 - rs) / ss) ** 2))
        cos2_theta = (x0 * x0) / (r0 * r0)
        u = u_core * (1.0 + al_v * cos2_theta * w_leak)
        return u * (x0 / r0), u * (y0 / r0)

    cand = screener.build_cand_from_disp(disp, f"al_{al:+.2f}", a_nm=a_nm, r0_nm=r0_nm)
    res = screener.fast_eval_design(cand)
    f_vm = 1.0 + 0.12 * math.exp(-((res['Vm'] - 2.6) / 1.1) ** 2)
    print(f"al={al:+5.2f} | Q01={res['Q0_over_Q1']:.4f} | E1_Q01={res['E1_Q01']:.3f} | Vm={res['Vm']:.4f} (f_vm={f_vm:.5f}, E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}", flush=True)
