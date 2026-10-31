import sys
import math
from pathlib import Path
repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import evaluators.ensemble as ensemble_eval
from candidate.cavity_design import build_cavity

e4_mod = ensemble_eval.load_python_module("e4", repo_eat / "evaluators" / "evaluator_e4_gauss_bragg.py")
cand = build_cavity()

coords = cand["holes_nm"]
r0 = cand["hole_radius_nm"]
t = cand["slab_thickness_nm"]
rad_stats = e4_mod._extract_radial_statistics(coords, r0)
var_sol = e4_mod._solve_variational_envelope(coords, r0, t, rad_stats)

a_outer = rad_stats["a_outer"]
chirp_span = var_sol["chirp_span"]
a_bragg_eff = a_outer * (1.0 + 0.35 * chirp_span)
u_norm = a_bragg_eff / 440.0
n_eff = var_sol["n_eff"]
u_target = 1.0 / (2.0 * n_eff * math.sqrt(3.0) / 2.0)
detuning = abs(u_norm - u_target) / u_target

f_bulk = rad_stats["f_bulk"]
n_slab = var_sol["n_slab"]
delta_eps_rel = f_bulk * (n_slab * n_slab - 1.0) / (n_eff * n_eff)
kappa_raw = 0.52 * delta_eps_rel * math.exp(-3.5 * (detuning ** 2))

print(f"a_outer = {a_outer:.2f}")
print(f"chirp_span = {chirp_span:.4f}")
print(f"a_bragg_eff = {a_bragg_eff:.2f}")
print(f"u_norm = {u_norm:.4f}")
print(f"n_eff = {n_eff:.4f}")
print(f"u_target = {u_target:.4f}")
print(f"detuning = {detuning:.4f}")
print(f"delta_eps_rel = {delta_eps_rel:.4f}")
print(f"kappa_raw = {kappa_raw:.6f}")
print(f"kappa_a (clamped) = {max(0.04, kappa_raw):.4f}")
