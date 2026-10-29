import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_chirp_cavity(
    a_core=197.0,
    a_mirror=188.0,
    r0_nm=52.6,
    r_chirp=600.0,
    A_gauss=60.0,
    sig_gauss=550.0,
    max_radius=2050.0,
):
    """Radial pitch chirping from a_core down to a_mirror + central Gaussian displacement."""
    holes = []
    n_rings = 13
    da = a_core - a_mirror

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            # Unperturbed reference coordinates at a_mirror
            x0 = a_mirror * (m + 0.5 * n)
            y0 = a_mirror * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius:
                continue

            if r0 > 1e-4:
                # 1. Pitch chirp: expands core to a_core
                # u_chirp(r) gives dr/dr_0 = 1 + da/a_mirror * exp(-(r0/r_chirp)^2)
                # Integral of exp(-(r/r_c)^2) is sqrt(pi)/2 * r_c * erf(r/r_c)
                u_chirp = da * (r_chirp / a_mirror) * (math.sqrt(math.pi) / 2.0) * math.erf(r0 / r_chirp)
                
                # 2. Local Gaussian confinement
                u_gauss = A_gauss * (r0 / sig_gauss) * math.exp(-((r0 / sig_gauss) ** 2))
                
                total_u = u_chirp + u_gauss
                x = x0 + total_u * (x0 / r0)
                y = y0 + total_u * (y0 / r0)
            else:
                x, y = 0.0, 0.0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"chirp_ac{a_core}_am{a_mirror}_r0{r0_nm}_rc{r_chirp}_Ag{A_gauss}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("=== Testing Heterostructure Pitch Chirp ===")
for r0 in [50.0, 52.0, 52.6]:
    for da in [4.0, 7.0, 9.0]:
        for rc in [500.0, 700.0]:
            for Ag in [0.0, 40.0, 80.0]:
                cand = build_chirp_cavity(
                    a_core=188.0 + da,
                    a_mirror=188.0,
                    r0_nm=r0,
                    r_chirp=rc,
                    A_gauss=Ag,
                    sig_gauss=550.0,
                )
                ok, msg, geom = official_eval.check_fabrication_gates(cand)
                if not ok:
                    continue
                score, met = official_eval.evaluate_surrogate(cand, geom)
                if score > 0.070:
                    print(f"r0={r0:.1f}, da={da:.1f}, rc={rc:.0f}, Ag={Ag:.1f} -> SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.3f} | drift={met['cm_drift_over_a']:.3f} | dVm={met['dVm_rel_sigma3nm']:.3f} | w_min={met['w_min_nm']:.1f}")
