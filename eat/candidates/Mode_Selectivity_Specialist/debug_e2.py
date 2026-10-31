import sys
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))

from candidate.cavity_design import build_cavity
import evaluator_e2_coupled_mode as e2
import evaluator_e1_fdfd as e1
import evaluator_e4_gauss_bragg as e4

cand = build_cavity()
t_nm = float(cand["slab_thickness_nm"])
r0_nm = float(cand["hole_radius_nm"])
coords = [(float(x), float(y)) for x, y in cand["holes_nm"]]
radii = [r0_nm] * len(coords)

print("=== E2 Detailed Diagnostics ===")
res2 = e2._evaluate_single_realization(coords, radii, t_nm)
for k, v in res2.items():
    if not isinstance(v, (list, dict)):
        print(f"  {k}: {v}")

tb2 = e2._build_tb_and_solve(coords, radii, t_nm)
print(f"  tb w0: {tb2['w0']:.8f}, w1: {tb2['w1']:.8f}, diff: {abs(tb2['w1'] - tb2['w0']):.8e}")
dw_rel = abs(tb2["w1"] - tb2["w0"]) / tb2["w0"]
print(f"  dw_rel: {dw_rel:.8e}, 1 + 12*dw_rel: {1.0 + 12.0 * dw_rel:.4f}")

eta0 = e2._compute_lightcone_leakage(coords, tb2["psi0"], tb2["a_avg"], tb2["k_m_vecs"])
eta1 = e2._compute_lightcone_leakage(coords, tb2["psi1"], tb2["a_avg"], tb2["k_m_vecs"])
print(f"  eta0: {eta0:.8e}, eta1: {eta1:.8e}, ratio eta1/eta0: {eta1/eta0:.4f}")

print("\n=== E1 Detailed Diagnostics ===")
n_eff_slab, t_eff_nm = e1.solve_te0_effective_index(t_nm)
nominal_holes = [(x, y, r0_nm) for x, y in coords]
res1 = e1.compute_mode_metrics(nominal_holes, t_nm, n_eff_slab, t_eff_nm)
for k, v in res1.items():
    if not isinstance(v, (list, dict)):
        print(f"  {k}: {v}")

print("\n=== E4 Detailed Diagnostics ===")
gate_ok, _, stats = e4.check_gates(cand)
rad_stats = e4._extract_radial_statistics(coords, r0_nm)
var_sol = e4._solve_variational_envelope(coords, r0_nm, t_nm, rad_stats)
res4 = e4._compute_bragg_and_radiation(coords, r0_nm, t_nm, rad_stats, var_sol)
for k, v in res4.items():
    if not isinstance(v, (list, dict)):
        print(f"  {k}: {v}")
