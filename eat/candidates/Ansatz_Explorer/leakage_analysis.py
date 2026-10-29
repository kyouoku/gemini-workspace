import sys, math
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

def analyze_leakage(design):
    ok, msg, geom = official_eval.check_fabrication_gates(design)
    holes = [(float(h[0]), float(h[1])) for h in design['holes_nm']]
    r0 = geom['r0_nm']
    t_nm = geom['t_nm']
    a_eff = geom['a_eff_nm']
    
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx
    
    sigma_p = max(120.0, 0.85 * a_eff)
    inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
    norm_gauss = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)
    
    fill_grid = [[0.0] * ng for _ in range(ng)]
    for hx, hy in holes:
        h_area = math.pi * r0 * r0
        cutoff = 3.0 * sigma_p
        ix_min = max(0, int((hx - cutoff + half_span) / dx))
        ix_max = min(ng - 1, int((hx + cutoff + half_span) / dx) + 1)
        iy_min = max(0, int((hy - cutoff + half_span) / dx))
        iy_max = min(ng - 1, int((hy + cutoff + half_span) / dx) + 1)
        for ix in range(ix_min, ix_max + 1):
            ddx = xs[ix] - hx
            for iy in range(iy_min, iy_max + 1):
                ddy = xs[iy] - hy
                r2 = ddx * ddx + ddy * ddy
                if r2 <= cutoff * cutoff:
                    fill_grid[ix][iy] += h_area * math.exp(-r2 * inv_2sig2) * norm_gauss
                    
    max_hole_center_r = max((math.hypot(hx, hy) for hx, hy in holes), default=1800.0)
    mirror_inner_r = min(800.0, 0.42 * max_hole_center_r)
    mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_center_r - 1.15 * a_eff)
    
    mirror_fill_vals = []
    for ix in range(ng):
        for iy in range(ng):
            f_loc = min(0.65, fill_grid[ix][iy])
            rr = math.hypot(xs[ix], xs[iy])
            if mirror_inner_r <= rr <= mirror_outer_r:
                mirror_fill_vals.append(f_loc)
    mean_mirror_f = sum(mirror_fill_vals) / max(1, len(mirror_fill_vals))
    
    pot_grid = [[0.0] * ng for _ in range(ng)]
    for ix in range(ng):
        for iy in range(ng):
            f_loc = min(0.65, fill_grid[ix][iy])
            rr = math.hypot(xs[ix], xs[iy])
            if rr <= mirror_outer_r:
                pot_grid[ix][iy] = 32.0 * (f_loc - mean_mirror_f)
            else:
                pot_grid[ix][iy] = 2.5 + 0.004 * (rr - mirror_outer_r)
                
    alpha_kin = 0.16 * (dx / 180.0) ** 2
    def apply_h(vec):
        out = [[0.0] * ng for _ in range(ng)]
        for i in range(1, ng - 1):
            for j in range(1, ng - 1):
                lap = vec[i + 1][j] + vec[i - 1][j] + vec[i][j + 1] + vec[i][j - 1] - 4.0 * vec[i][j]
                out[i][j] = -alpha_kin * lap + pot_grid[i][j] * vec[i][j]
        return out

    def normalize(vec):
        s = math.sqrt(sum(vec[i][j] ** 2 for i in range(ng) for j in range(ng))) or 1.0
        return [[vec[i][j] / s for j in range(ng)] for i in range(ng)]

    c_shift = 8.0
    psi0 = normalize([[math.exp(-(xs[i] ** 2 + xs[j] ** 2) / (2.0 * 520.0**2)) for j in range(ng)] for i in range(ng)])
    for _ in range(45):
        h0 = apply_h(psi0)
        nxt = [[c_shift * psi0[i][j] - h0[i][j] for j in range(ng)] for i in range(ng)]
        for k in range(ng):
            nxt[0][k] = nxt[ng - 1][k] = nxt[k][0] = nxt[k][ng - 1] = 0.0
        psi0 = normalize(nxt)

    k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff)))))
    s3_2 = math.sqrt(3.0) / 2.0
    
    # Analyze field_c3 and field_scatter
    total_bloch_norm = 0.0
    max_scatter = 0.0
    max_c3 = 0.0
    for i in range(1, ng - 1):
        for j in range(1, ng - 1):
            grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
            lap_f = abs(fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]) / (dx * dx)
            scatter_defect = 22.0 * grad_f + 9500.0 * lap_f
            c3 = (math.cos(k_carrier * xs[i]) + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j])) + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))) / math.sqrt(3.0)
            val = psi0[i][j] * (c3 + scatter_defect)
            total_bloch_norm += val * val * cell_area
            max_scatter = max(max_scatter, abs(psi0[i][j] * scatter_defect))
            max_c3 = max(max_c3, abs(psi0[i][j] * c3))
            
    print(f"a_eff={a_eff:.2f}, k_carrier={k_carrier:.5f}, K0={official_eval.K0:.5f}")
    print(f"max |psi0 * c3| = {max_c3:.4e}")
    print(f"max |psi0 * scatter_defect| = {max_scatter:.4e}")
    
    # Now check FT of psi0*c3 alone vs psi0*scatter_defect alone vs total
    for mode in ["total", "c3_only", "scatter_only"]:
        nk = 13
        K0 = official_eval.K0
        dk = (2.0 * K0) / (nk - 1)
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
                        grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
                        lap_f = abs(fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]) / (dx * dx)
                        scatter_defect = 22.0 * grad_f + 9500.0 * lap_f
                        c3 = (math.cos(k_carrier * xs[i]) + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j])) + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))) / math.sqrt(3.0)
                        if mode == "total":
                            fval = psi0[i][j] * (c3 + scatter_defect)
                        elif mode == "c3_only":
                            fval = psi0[i][j] * c3
                        else:
                            fval = psi0[i][j] * scatter_defect
                        if abs(fval) < 1e-7:
                            continue
                        phase = kx * xi + ky * xs[j]
                        re_ft += fval * math.cos(phase)
                        im_ft += fval * math.sin(phase)
                p_k = (re_ft * re_ft + im_ft * im_ft) * (cell_area * cell_area)
                leaky_power += p_k * (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi) ** 2)
        rad_frac = leaky_power / max(1e-12, total_bloch_norm)
        print(f"[{mode}] leaky_power={leaky_power:.4e}, rad_frac={rad_frac:.4e}")

if __name__ == "__main__":
    from candidates.Ansatz_Explorer.test_radial import make_cavity_radial_shift
    d = make_cavity_radial_shift(195.0, 48.0, 50.0, 500.0, omit_center=False)
    analyze_leakage(d)
