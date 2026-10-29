import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))

ng = 25
half_span = 2200.0
dx = (2.0 * half_span) / (ng - 1)
xs = [-half_span + i * dx for i in range(ng)]
cell_area = dx * dx
s3_2 = math.sqrt(3.0) / 2.0
K0 = 2.0 * math.pi / 440.0
nk = 13
dk = (2.0 * K0) / (nk - 1)

a_eff = 193.0
k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff)))))

print(f"Testing rad_fraction vs mode width sigma at a_eff={a_eff:.1f}:")
for sig in [150.0, 200.0, 233.0, 260.0, 300.0, 350.0, 400.0, 500.0, 600.0]:
    field_samples = [[0.0] * ng for _ in range(ng)]
    total_bloch_norm = 0.0
    for i in range(1, ng - 1):
        for j in range(1, ng - 1):
            psi = math.exp(-(xs[i]**2 + xs[j]**2) / (2.0 * sig**2))
            c3 = (
                math.cos(k_carrier * xs[i])
                + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j]))
                + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))
            ) / math.sqrt(3.0)
            val = psi * c3
            field_samples[i][j] = val
            total_bloch_norm += val * val * cell_area

    leaky_power = 0.0
    for ikx in range(nk):
        kx = -K0 + ikx * dk
        for iky in range(nk):
            ky = -K0 + iky * dk
            k_mag = math.hypot(kx, ky)
            if k_mag >= K0:
                continue
            cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0) ** 2))
            re_ft = 0.0
            im_ft = 0.0
            for i in range(1, ng - 1):
                xi = xs[i]
                for j in range(1, ng - 1):
                    fval = field_samples[i][j]
                    phase = kx * xi + ky * xs[j]
                    re_ft += fval * math.cos(phase)
                    im_ft += fval * math.sin(phase)
            p_k = (re_ft * re_ft + im_ft * im_ft) * (cell_area * cell_area)
            leaky_power += p_k * (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi) ** 2)

    rad_frac = leaky_power / total_bloch_norm
    q_rad = 2.2 / rad_frac
    # calculate effective Vm
    tot_e = sum(math.exp(-(xs[i]**2 + xs[j]**2) / (sig**2)) for i in range(ng) for j in range(ng)) * cell_area
    eff_z = 0.78 * 150.0
    vm = (tot_e * eff_z) / ((440.0 / 2.40)**3)
    print(f"sigma={sig:5.1f} nm | Vm={vm:.3f} | rad_frac={rad_frac:.6f} | q_rad={q_rad:8.1f}")
