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
al = -0.22

print("Ultra-fine sweep of A around 168.5:", flush=True)
for A in [168.2, 168.3, 168.4, 168.5, 168.6, 168.7]:
    def disp(x0, y0, r0, A_v=A):
        s = math.hypot(x0 / sx, y0 / sy)
        u_core = A_v * s * math.exp(-(s ** p_base))
        w_leak = math.exp(-(((r0 - rs) / ss) ** 2))
        cos2_theta = (x0 * x0) / (r0 * r0)
        u = u_core * (1.0 + al * cos2_theta * w_leak)
        return u * (x0 / r0), u * (y0 / r0)

    cand = screener.build_cand_from_disp(disp, f"A_{A:.2f}", a_nm=a_nm, r0_nm=r0_nm)
    res = screener.fast_eval_design(cand)
    f_vm = 1.0 + 0.12 * math.exp(-((res['Vm'] - 2.6) / 1.1) ** 2)
    print(f"A={A:5.2f} | Q01={res['Q0_over_Q1']:.4f} | E1_Q01={res['E1_Q01']:.3f} | Vm={res['Vm']:.4f} (f_vm={f_vm:.5f}, E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}", flush=True)
