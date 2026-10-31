import sys
from pathlib import Path
repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import evaluators.ensemble as ensemble_eval
from candidate.cavity_design import build_cavity

e4_mod = ensemble_eval.load_python_module("e4", repo_eat / "evaluators" / "evaluator_e4_gauss_bragg.py")
cand = build_cavity()

# Call private helpers to inspect breakdown
coords = cand["holes_nm"]
r0 = cand["hole_radius_nm"]
t = cand["slab_thickness_nm"]
rad_stats = e4_mod._extract_radial_statistics(coords, r0)
var_sol = e4_mod._solve_variational_envelope(coords, r0, t, rad_stats)
res_bragg = e4_mod._compute_bragg_and_radiation(coords, r0, t, rad_stats, var_sol)

print(f"aniso_dipole = {rad_stats['aniso_dipole']:.6f}")
print(f"aniso_quad = {rad_stats['aniso_quad']:.6f}")
aniso_loss = 0.12 * (rad_stats['aniso_dipole']**2 + 0.5 * rad_stats['aniso_quad']**2)
print(f"aniso_loss = {aniso_loss:.6e}")
print(f"p_env = {var_sol['p_env']:.4f}")
print(f"sigma_env = {var_sol['sigma_env_nm']:.2f}")
print(f"chirp_span = {var_sol['chirp_span']:.4f}")
print(f"Q_in_0 = {res_bragg['Q_in_0']:.1f}")
print(f"Q_out_0 = {res_bragg['Q_out_0']:.1f}")
print(f"eta_lc_0 = {res_bragg['eta_lc_0']:.6e}")
print(f"kappa_a = {res_bragg['kappa_a']:.4f}")
print(f"n_rings_eff = {res_bragg['n_rings_eff']:.2f}")
print(f"Q_ideal = {res_bragg['Q_ideal']:.1f}")
print(f"Q0/Q1 = {res_bragg['Q0_over_Q1']:.3f}")
