import sys, math
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

def make_cavity_radial_shift(a_nm: float, r0_nm: float, A_nm: float, sigma_nm: float, omit_center: bool = False):
    holes = []
    n_rings = 12
    s3_2 = math.sqrt(3.0) / 2.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            if omit_center and m == 0 and n == 0:
                continue
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (s3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > 2000.0:
                continue
            if r0 > 1e-6:
                # Radial shift outward
                # e.g. dr = A * (r0 / sigma) * exp(-(r0 / sigma)**2)
                dr = A_nm * (r0 / sigma_nm) * math.exp(-((r0 / sigma_nm) ** 2))
                x = x0 + dr * (x0 / r0)
                y = y0 + dr * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {
        "name": f"radial_A{A_nm}_sig{sigma_nm}_omit{omit_center}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("Testing full lattice (omit_center=False) with radial outward shift:")
for a in [180.0, 190.0, 195.0, 200.0]:
    for r0 in [45.0, 48.0, 50.0]:
        for A in [15.0, 30.0, 50.0]:
            for sig in [300.0, 500.0, 700.0]:
                d = make_cavity_radial_shift(a, r0, A, sig, omit_center=False)
                ok, msg, geom = official_eval.check_fabrication_gates(d)
                if not ok:
                    continue
                score, m = official_eval.evaluate_surrogate(d, geom)
                if score > 0.05 or m['Q_ideal'] > 1000:
                    print(f"a={a:.0f}, r0={r0:.0f}, A={A:.0f}, sig={sig:.0f} -> SCORE={score:.5f}, Q_ideal={m['Q_ideal']:.1f}, Q_rob={m['Q_robust_sigma3nm']:.1f}, Vm={m['Vm_lambda_n3']:.3f}, w_min={m['w_min_nm']:.1f}")
