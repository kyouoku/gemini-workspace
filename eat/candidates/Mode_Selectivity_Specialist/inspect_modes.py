import math
import sys
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))

from candidate.cavity_design import build_cavity
import evaluator_e2_coupled_mode as e2

cand = build_cavity()
coords = [(float(x), float(y)) for x, y in cand["holes_nm"]]
r0 = float(cand["hole_radius_nm"])
t = float(cand["slab_thickness_nm"])

n_sites = len(coords)
adj_dists = [[] for _ in range(n_sites)]
for i in range(n_sites):
    xi, yi = coords[i]
    for j in range(i + 1, n_sites):
        dx = coords[j][0] - xi
        dy = coords[j][1] - yi
        d = math.hypot(dx, dy)
        if d <= e2.D_CUTOFF_NM:
            adj_dists[i].append((j, d, dx, dy))
            adj_dists[j].append((i, d, -dx, -dy))

a_loc = []
ff_loc = []
omega_diag = []
for i in range(n_sites):
    nbrs = sorted(adj_dists[i], key=lambda item: item[1])
    k_nn = min(6, len(nbrs))
    a_i = sum(nbrs[m][1] for m in range(k_nn)) / float(k_nn) if k_nn > 0 else e2.A_CAL_NM
    a_loc.append(a_i)
    ff_i = (2.0 * math.pi / math.sqrt(3.0)) * ((r0 / a_i) ** 2)
    ff_loc.append(ff_i)
    da_rel = (a_i - e2.A_CAL_NM) / e2.A_CAL_NM
    dff = ff_i - e2.FF_CAL
    dt_rel = (t - e2.T_CAL_NM) / e2.T_CAL_NM
    w_i = e2.OMEGA_SITE_0 - e2.OMEGA_REF * (e2.ALPHA_A * da_rel - e2.ALPHA_FF * dff - e2.ALPHA_T * dt_rel)
    omega_diag.append(w_i)

sparse_edges = []
for i in range(n_sites):
    for j, d, dx, dy in adj_dists[i]:
        if j <= i:
            continue
        a_ij = 0.5 * (a_loc[i] + a_loc[j])
        if d > 1.95 * a_ij:
            continue
        ff_ij = 0.5 * (ff_loc[i] + ff_loc[j])
        kappa_mag = e2.OMEGA_REF * e2.KAPPA_0 * math.exp(-(d - e2.A_CAL_NM) / e2.DECAY_L_NM) * (1.0 + e2.BETA_FF * (ff_ij - e2.FF_CAL))
        gauge_sign = -1.0 / 3.0 if d < 1.38 * a_ij else 1.0 / 3.0
        sparse_edges.append((i, j, 3.0 * gauge_sign * kappa_mag))

r_sites = [math.hypot(x, y) for x, y in coords]
order = sorted(range(n_sites), key=lambda idx: r_sites[idx])
n_core = min(e2.N_CORE_SITES, n_sites)
basis_vecs = []
for k in range(n_core):
    vec = [0.0] * n_sites
    vec[order[k]] = 1.0
    basis_vecs.append(vec)

if n_sites > n_core:
    outer_indices = order[n_core:]
    r_min_out = r_sites[outer_indices[0]]
    r_max_out = max(r_sites[outer_indices[-1]], r_min_out + 1.0)
    dr = (r_max_out - r_min_out) / float(e2.N_RINGS_RADIAL)
    for sh in range(e2.N_RINGS_RADIAL):
        r_center = r_min_out + (sh + 0.5) * dr
        width = max(dr * 0.85, 40.0)
        for m_ang in (0, 1, 2):
            vec = [0.0] * n_sites
            norm_sq = 0.0
            for idx in outer_indices:
                x, y = coords[idx]
                r_val = r_sites[idx]
                w_rad = math.exp(-0.5 * (((r_val - r_center) / width) ** 2))
                if m_ang == 1 and r_val > 1e-3:
                    w_rad *= x / r_val
                elif m_ang == 2 and r_val > 1e-3:
                    w_rad *= y / r_val
                vec[idx] = w_rad
                norm_sq += w_rad * w_rad
            if norm_sq > 1e-8:
                inv_norm = 1.0 / math.sqrt(norm_sq)
                for idx in outer_indices:
                    vec[idx] *= inv_norm
                basis_vecs.append(vec)

ortho_basis = []
for vec in basis_vecs:
    v = list(vec)
    for u in ortho_basis:
        dot = sum(v[i] * u[i] for i in range(n_sites))
        if abs(dot) > 1e-12:
            for i in range(n_sites):
                v[i] -= dot * u[i]
    nrm = math.sqrt(sum(x * x for x in v))
    if nrm > 1e-7:
        inv_n = 1.0 / nrm
        ortho_basis.append([x * inv_n for x in v])

dim_sub = len(ortho_basis)
hu_list = []
for u in ortho_basis:
    hu = [omega_diag[i] * u[i] for i in range(n_sites)]
    for i, j, h_ij in sparse_edges:
        hu[i] += h_ij * u[j]
        hu[j] += h_ij * u[i]
    hu_list.append(hu)

h_sub = [[0.0] * dim_sub for _ in range(dim_sub)]
for a in range(dim_sub):
    hu_a = hu_list[a]
    for b in range(a, dim_sub):
        u_b = ortho_basis[b]
        val = sum(hu_a[i] * u_b[i] for i in range(n_sites))
        h_sub[a][b] = val
        h_sub[b][a] = val

evals, evecs = e2._jacobi_eigen(h_sub, dim_sub)
idx_sorted = sorted(range(dim_sub), key=lambda k: evals[k])

print("First 15 eigenvalues:")
for rank, idx in enumerate(idx_sorted[:15]):
    diff = evals[idx] - evals[idx_sorted[0]]
    dw = diff / evals[idx_sorted[0]]
    print(f"  Rank {rank}: eval={evals[idx]:.9f}, diff={diff:.3e}, dw_rel={dw:.3e}, lambda={1.0/evals[idx]:.2f} nm")
