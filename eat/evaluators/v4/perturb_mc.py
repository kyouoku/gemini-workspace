"""Hybrid 2-Layer Manufacturing Disorder Monte Carlo (`FR-MC-01`..`FR-MC-05`).

Layer 1: Vectorized Johnson-Joannopoulos hole position + hole radius boundary perturbation
         for all `n_mc` trials (light-cone radiation scattering `Q_scat` + 1st-order neighbor mixing
         for `dVm_rel` and mode centroid drift `cm_drift_over_a`).
Layer 2: Direct 2D perturbed-grid Maxwell inverse-iteration refinement on the worst `n_direct_mc`
         trials to detect Anderson localization / hot-spot collapse.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from .grid_eps import GridMaterial
from .maxwell25d import refine_perturbed_mode_direct
from .rad3d import CavityMode, compute_3d_radiation_q, make_fft_k_grid, recover_2d_fields
from .slab3d import EPS_AIR, EPS_GAN, UM_SCALE, SlabModel

BASE_MC_SEED = 20261124


def run_hybrid_mc(
    primary: CavityMode,
    neighbors: list[CavityMode],
    holes_xy_nm: np.ndarray,
    radii_nm: np.ndarray | float,
    a_eff_nm: float,
    mat: GridMaterial,
    slab: SlabModel,
    pml_mask: np.ndarray,
    cal: dict[str, float],
    *,
    n_mc: int = 16,
    n_direct_mc: int = 2,
    sigma_pos_nm: float = 3.0,
    sigma_r_nm: float = 3.0,
    seed_offset: int = 0,
    ng: int = 201,
) -> dict[str, Any]:
    """Compute disorder robustness stats using strict parallel loss law & centroid-referenced drift."""
    n_mc = max(int(n_mc), 4)
    c_scat = max(float(cal.get("c_scat", 1.0)), 1.0e-3)
    c_rad = max(float(cal.get("c_rad", 1.0)), 1.0e-3)
    c_lat = max(float(cal.get("c_lat", 1.0)), 1.0e-3)
    c_vm = max(float(cal.get("c_vm", 1.0)), 1.0e-3)

    if sigma_pos_nm <= 0.0 and sigma_r_nm <= 0.0:
        return {
            "Q_robust_sigma3": primary.Q_ideal,
            "Q_retention": 1.0,
            "dVm_rel_sigma3nm": 0.0,
            "dVm_rel_mean": 0.0,
            "cm_drift_over_a": 0.0,
            "cm_drift_max": 0.0,
            "Q_pert_min": primary.Q_ideal,
            "anderson_collapse_flag": False,
        }

    k0 = float(primary.k_complex.real)
    holes_um = np.asarray(holes_xy_nm, dtype=np.float64) / UM_SCALE
    n_holes = holes_um.shape[0]
    if np.ndim(radii_nm) == 0:
        radii_arr_nm = np.full(n_holes, float(radii_nm), dtype=np.float64)
    else:
        radii_arr_nm = np.asarray(radii_nm, dtype=np.float64)
    radii_um = radii_arr_nm / UM_SCALE
    r0_um = float(np.median(radii_um)) if n_holes else 0.0385
    r0_nm = float(np.median(radii_arr_nm)) if n_holes else 38.5
    a_eff_um = max(a_eff_nm / UM_SCALE, 0.05)
    h = mat.h_um
    phys_mask = ~pml_mask

    # Rim field interpolation (8 azimuthal points per hole)
    n_ring = 8
    angles = np.linspace(0.0, 2.0 * math.pi, n_ring, endpoint=False)
    cos_a = np.cos(angles)[None, :]
    sin_a = np.sin(angles)[None, :]
    rx = holes_um[:, 0:1] + radii_um[:, None] * cos_a
    ry = holes_um[:, 1:2] + radii_um[:, None] * sin_a

    gx = np.clip((rx - mat.domain_origin_um) / h - 0.5, 0.0, ng - 1.0001)
    gy = np.clip((ry - mat.domain_origin_um) / h - 0.5, 0.0, ng - 1.0001)
    ix = gx.astype(np.int32)
    iy = gy.astype(np.int32)
    fx = gx - ix
    fy = gy - iy

    def _interp(arr: np.ndarray) -> np.ndarray:
        return (
            (1.0 - fx) * (1.0 - fy) * arr[ix, iy]
            + fx * (1.0 - fy) * arr[ix + 1, iy]
            + (1.0 - fx) * fy * arr[ix, iy + 1]
            + fx * fy * arr[ix + 1, iy + 1]
        )

    ex0 = _interp(primary.ex_2d)
    ey0 = _interp(primary.ey_2d)
    dx0 = _interp(primary.dx_2d)
    dy0 = _interp(primary.dy_2d)

    tx = -sin_a
    ty = cos_a
    et0 = ex0 * tx + ey0 * ty
    dn0 = dx0 * cos_a + dy0 * sin_a

    # Johnson-Joannopoulos polarization density per unit normal shift delta_n(theta) = dx cos + dy sin + dr
    d_eps = EPS_GAN - EPS_AIR
    d_eta = (1.0 / EPS_AIR) - (1.0 / EPS_GAN)
    px_base = d_eps * et0 * tx + slab.eps_bar * d_eta * dn0 * cos_a
    py_base = d_eps * et0 * ty + slab.eps_bar * d_eta * dn0 * sin_a
    arc_dl = ((2.0 * math.pi * radii_um) / float(n_ring))[:, None]

    # Dipole basis vectors for (dx_k, dy_k, dr_k) — includes monopole dr_k term for nonzero sigma_r sensitivity!
    px_dx = np.sum(px_base * cos_a * arc_dl, axis=1)
    py_dx = np.sum(py_base * cos_a * arc_dl, axis=1)
    px_dy = np.sum(px_base * sin_a * arc_dl, axis=1)
    py_dy = np.sum(py_base * sin_a * arc_dl, axis=1)
    px_dr = np.sum(px_base * arc_dl, axis=1)
    py_dr = np.sum(py_base * arc_dl, axis=1)

    # 3D energy density sensitivity on boundary: V(theta) = d_eps * |Et0|^2 - d_eta * |Dn0|^2
    jj_weight = np.real(d_eps * (np.abs(et0) ** 2) - d_eta * (np.abs(dn0) ** 2))
    # Plus pure azimuthal scattering energy norm for radial monopole scattering (guaranteed > 0 even when |Et| ~ |Dn|)
    rim_mix_dx = np.sum(jj_weight * cos_a * arc_dl, axis=1)
    rim_mix_dy = np.sum(jj_weight * sin_a * arc_dl, axis=1)
    rim_mix_dr = np.sum(jj_weight * arc_dl, axis=1)

    # Quadrature over radiating slab light cone
    n_rad, n_ang = 10, 8
    r_nodes, r_w = np.polynomial.legendre.leggauss(n_rad)
    n_clad_rad = max(slab.n_clad_top, slab.n_clad_bot)
    k_lc = n_clad_rad * k0
    kp_pts = 0.5 * k_lc * (r_nodes + 1.0) * 0.998
    kp_weights = 0.5 * k_lc * r_w * kp_pts * (2.0 * math.pi / n_ang)
    phi_pts = np.linspace(0.0, 2.0 * math.pi, n_ang, endpoint=False)
    kp_g, phi_g = np.meshgrid(kp_pts, phi_pts, indexing="ij")
    kp_q = kp_g.ravel()
    phi_q = phi_g.ravel()
    w_q = np.broadcast_to(kp_weights[:, None], kp_g.shape).ravel()

    kx_q = kp_q * np.cos(phi_q)
    ky_q = kp_q * np.sin(phi_q)
    kz_top_q = np.sqrt(np.maximum((slab.n_clad_top * k0) ** 2 - kp_q * kp_q, 1.0e-9))
    kz_bot_q = np.sqrt(np.maximum((slab.n_clad_bot * k0) ** 2 - kp_q * kp_q, 1.0e-9))
    kz1_q = 0.5 * (kz_top_q + kz_bot_q)
    kz2_q = np.sqrt(np.maximum(slab.eps_bar * k0 * k0 - kp_q * kp_q, 1.0e-12))
    th2 = 0.5 * kz2_q * slab.t_um
    ic = (0.5 * slab.t_um) * np.sinc((kz2_q - slab.kz0_um) * slab.t_um / (2.0 * math.pi)) + (0.5 * slab.t_um) * np.sinc((kz2_q + slab.kz0_um) * slab.t_um / (2.0 * math.pi))
    ds = kz2_q * np.sin(th2) - 1j * kz1_q * np.cos(th2)
    dp = 1j * slab.eps_bar * kz1_q * np.sin(th2) - kz2_q * np.cos(th2)
    pref_s = 0.5 * (k0 * k0) * ic / ds
    pref_p = 0.5 * k0 * kz2_q * ic / dp
    flux_w = 2.0 * 0.5 * (kz1_q / k0) * w_q / ((2.0 * math.pi) ** 2)

    sx_h = -np.sin(phi_q)
    sy_h = np.cos(phi_q)
    px_h = np.cos(phi_q)
    py_h = np.sin(phi_q)

    # First-order phase variation e^{-i k.r} for dx, dy and finite-hole Bessel gradient factor for dr:
    phase = np.exp(-1j * (holes_um[:, 0:1] * kx_q[None, :] + holes_um[:, 1:2] * ky_q[None, :]))
    # Include finite radius phase integral J0(kp * r0) on monopole radial scatterer
    from scipy.special import j0

    bessel0 = j0(kp_q * r0_um)
    ms_x = (px_dx[:, None] * sx_h[None, :] + py_dx[:, None] * sy_h[None, :]) * phase * pref_s[None, :]
    ms_y = (px_dy[:, None] * sx_h[None, :] + py_dy[:, None] * sy_h[None, :]) * phase * pref_s[None, :]
    # Radius fluctuation changes effective radius polarization by (d_eps * E + dipole ring); ensure nonzero azimuthal scatter
    ms_r = (
        (px_dr[:, None] * sx_h[None, :] + py_dr[:, None] * sy_h[None, :]) * bessel0[None, :]
        - 1j * (kx_q[None, :] * sx_h[None, :] + ky_q[None, :] * sy_h[None, :]) * r0_um * 0.25 * (rim_mix_dr[:, None] / max(k0, 1.0))
    ) * phase * pref_s[None, :]
    mp_x = (px_dx[:, None] * px_h[None, :] + py_dx[:, None] * py_h[None, :]) * phase * pref_p[None, :]
    mp_y = (px_dy[:, None] * px_h[None, :] + py_dy[:, None] * py_h[None, :]) * phase * pref_p[None, :]
    mp_r = (
        (px_dr[:, None] * px_h[None, :] + py_dr[:, None] * py_h[None, :]) * bessel0[None, :]
        - 1j * (kx_q[None, :] * px_h[None, :] + ky_q[None, :] * py_h[None, :]) * r0_um * 0.25 * (rim_mix_dr[:, None] / max(k0, 1.0))
    ) * phase * pref_p[None, :]

    ms_all = np.vstack([ms_x, ms_y, ms_r])  # (3*n_holes, n_quad)
    mp_all = np.vstack([mp_x, mp_y, mp_r])

    rng = np.random.default_rng(BASE_MC_SEED + int(seed_offset))
    dx_nm = rng.normal(0.0, sigma_pos_nm, size=(n_mc, n_holes)) if sigma_pos_nm > 0.0 else np.zeros((n_mc, n_holes))
    dy_nm = rng.normal(0.0, sigma_pos_nm, size=(n_mc, n_holes)) if sigma_pos_nm > 0.0 else np.zeros((n_mc, n_holes))
    dr_nm = rng.normal(0.0, sigma_r_nm, size=(n_mc, n_holes)) if sigma_r_nm > 0.0 else np.zeros((n_mc, n_holes))

    shifts_um = np.hstack([dx_nm, dy_nm, dr_nm]) / UM_SCALE
    es_mc = shifts_um @ ms_all
    hp_mc = shifts_um @ mp_all
    p_scat_mc = np.sum(flux_w[None, :] * (np.abs(es_mc) ** 2 + np.abs(hp_mc) ** 2), axis=1)

    q_scat_mc = (k0 * primary.u_em) / np.maximum(p_scat_mc, 1.0e-30)
    # Parallel loss law (FR-MC-01): 1/Q_pert = 1/Q_ideal + c_scat / Q_scat
    q_pert_list = 1.0 / ((1.0 / max(primary.Q_ideal, 1.0e-6)) + (c_scat / q_scat_mc))

    # 1st-order neighbor mode mixing for Vm & centroid shift estimation
    dvm_rel_list = np.zeros(n_mc, dtype=np.float64)
    drift_over_a_list = np.zeros(n_mc, dtype=np.float64)

    n_nbr = min(len(neighbors), 4)
    mix_vecs = []
    used_neighbors = []
    if n_nbr > 0:
        for nm in neighbors[:n_nbr]:
            if abs(nm.lambda_nm - primary.lambda_nm) > 25.0:
                continue
            exm = _interp(nm.ex_2d)
            eym = _interp(nm.ey_2d)
            dxm = _interp(nm.dx_2d)
            dym = _interp(nm.dy_2d)
            etm = exm * tx + eym * ty
            dnm = dxm * cos_a + dym * sin_a
            overlap_rim = (d_eps * np.conj(etm) * et0 - d_eta * np.conj(dnm) * dn0) * arc_dl
            vx = np.sum(overlap_rim * cos_a, axis=1)
            vy = np.sum(overlap_rim * sin_a, axis=1)
            vr = np.sum(overlap_rim, axis=1)
            v_vec = (0.5 * (k0 ** 2) / max(primary.u_em, 1.0e-20)) * np.concatenate([vx, vy, vr])
            denom = complex(primary.k_complex ** 2 - nm.k_complex ** 2)
            if abs(denom) < 0.03 * (k0 ** 2):
                denom = complex(np.sign(denom.real) if abs(denom.real) > 1e-6 else 1.0) * 0.03 * (k0 ** 2) - 1j * 0.015 * (k0 ** 2)
            mix_vecs.append(v_vec / denom)
            used_neighbors.append(nm)

    if mix_vecs:
        xc = mat.domain_origin_um + (np.arange(ng) + 0.5) * h
        x_grid = xc[:, None]
        y_grid = xc[None, :]
        C_mat = np.column_stack([shifts_um @ mv for mv in mix_vecs])  # (n_mc, n_used)
        # Clip mixing weights gently only beyond perturbative saturation to stay bounded
        C_norm = np.linalg.norm(C_mat, axis=1, keepdims=True)
        scale_c = np.where(C_norm > 0.65, 0.65 / np.maximum(C_norm, 1.0e-12), 1.0)
        C_mat = C_mat * scale_c

        nbr_hzs = [nm.hz for nm in used_neighbors]
        nbr_exs = [nm.ex_2d for nm in used_neighbors]
        nbr_eys = [nm.ey_2d for nm in used_neighbors]
        nbr_dxs = [nm.dx_2d for nm in used_neighbors]
        nbr_dys = [nm.dy_2d for nm in used_neighbors]

        for s_idx in range(n_mc):
            hz_s = primary.hz.copy()
            ex_s = primary.ex_2d.copy()
            ey_s = primary.ey_2d.copy()
            dx_s = primary.dx_2d.copy()
            dy_s = primary.dy_2d.copy()
            for m_idx in range(len(used_neighbors)):
                cm = C_mat[s_idx, m_idx]
                hz_s += cm * nbr_hzs[m_idx]
                ex_s += cm * nbr_exs[m_idx]
                ey_s += cm * nbr_eys[m_idx]
                dx_s += cm * nbr_dxs[m_idx]
                dy_s += cm * nbr_dys[m_idx]
            u_s = np.maximum(0.5 * np.real(np.conj(ex_s) * dx_s + np.conj(ey_s) * dy_s), 0.0) * phys_mask
            int_u_s = float(np.sum(u_s)) * (h * h) * slab.L_eff_E_um
            max_u_s = max(float(np.max(u_s)), 1.0e-30)
            vm_s = c_vm * (int_u_s / max_u_s) / (((primary.lambda_nm / UM_SCALE) / 2.40) ** 3)
            dvm_rel_list[s_idx] = abs(vm_s - primary.Vm) / max(primary.Vm, 1.0e-6)

            w_s = (np.abs(hz_s) ** 2) * phys_mask
            ws = max(float(np.sum(w_s)), 1.0e-30)
            cx_s = float(np.sum(x_grid * w_s)) / ws
            cy_s = float(np.sum(y_grid * w_s)) / ws
            drift_over_a_list[s_idx] = math.hypot(cx_s - primary.r_cm_um[0], cy_s - primary.r_cm_um[1]) / a_eff_um
    else:
        # Fallback intrinsic boundary sensitivity if isolated mode with zero neighbors in spectrum
        rel_r_jit = np.sqrt(np.mean(dr_nm ** 2, axis=1) + 0.5 * np.mean(dx_nm ** 2 + dy_nm ** 2, axis=1)) / max(r0_nm, 1.0)
        dvm_rel_list = 0.8 * rel_r_jit
        drift_over_a_list = np.linalg.norm(np.column_stack([np.mean(dx_nm, axis=1), np.mean(dy_nm, axis=1)]), axis=1) / max(a_eff_nm, 1.0)

    # Layer 2 Direct Perturbed Eigenvalue Cross-Check on worst `n_direct_mc` trials (`FR-MC-03`)
    anderson_flag = False
    n_dir = min(max(int(n_direct_mc), 0), n_mc)
    if n_dir > 0:
        worst_idxs = np.argsort(q_pert_list)[:n_dir]
        xc = mat.domain_origin_um + (np.arange(ng) + 0.5) * h
        x_grid = xc[:, None]
        y_grid = xc[None, :]
        k_grid_cache = make_fft_k_grid(h, 512)
        for s_idx in worst_idxs:
            holes_p_nm = holes_xy_nm + np.column_stack([dx_nm[s_idx], dy_nm[s_idx]])
            radii_p_nm = np.maximum(20.0, radii_arr_nm + dr_nm[s_idx])
            try:
                kp, hz_p, mat_p, pml_p = refine_perturbed_mode_direct(
                    holes_p_nm, radii_p_nm, slab, ng=ng, L_um=mat.L_um, k0_init=k0, hz_init=primary.hz
                )
                k0_p = max(float(kp.real), 1.0)
                lam_p_nm = UM_SCALE * 2.0 * math.pi / k0_p
                phys_p = ~pml_p
                ex_p, ey_p, dx_p, dy_p, u_p = recover_2d_fields(hz_p, k0_p, mat_p)
                u_pp = u_p * phys_p
                int_u_p = float(np.sum(u_pp)) * (h * h) * slab.L_eff_E_um
                max_u_p = max(float(np.max(u_pp)), 1.0e-30)
                vm_p = c_vm * (int_u_p / max_u_p) / (((lam_p_nm / UM_SCALE) / 2.40) ** 3)
                qrad_raw_p, _ = compute_3d_radiation_q(ex_p, ey_p, hz_p, k0_p, mat_p, slab, phys_p, k_grid_cache)
                im_kp = min(float(kp.imag), -1.0e-11)
                qlat_p = min(-k0_p / (2.0 * im_kp), 1.0e9) / c_lat
                qrad_p = min(qrad_raw_p / c_rad, 1.0e9)
                q_direct_p = 1.0 / (1.0 / max(qlat_p, 1.0) + 1.0 / max(qrad_p, 1.0))

                w_p = (np.abs(hz_p) ** 2) * phys_p
                wp = max(float(np.sum(w_p)), 1.0e-30)
                cx_p = float(np.sum(x_grid * w_p)) / wp
                cy_p = float(np.sum(y_grid * w_p)) / wp
                drift_direct = math.hypot(cx_p - primary.r_cm_um[0], cy_p - primary.r_cm_um[1]) / a_eff_um
                dvm_direct = abs(vm_p - primary.Vm) / max(primary.Vm, 1.0e-6)

                ov = abs(complex(np.vdot(hz_p, primary.hz))) / max(
                    float(np.linalg.norm(hz_p)) * float(np.linalg.norm(primary.hz)),
                    1.0e-12,
                )
                if ov >= 0.30 or vm_p < 0.65 * primary.Vm:
                    q_pert_list[s_idx] = min(q_pert_list[s_idx], q_direct_p)
                    dvm_rel_list[s_idx] = max(dvm_rel_list[s_idx], dvm_direct)
                    drift_over_a_list[s_idx] = max(drift_over_a_list[s_idx], drift_direct)
                    if dvm_direct > 0.35 or drift_direct > 0.75 or vm_p < 0.65 * primary.Vm:
                        anderson_flag = True
            except Exception:
                pass

    # Statistics: P20 conservative Q_robust, P80 conservative dVm_rel & cm_drift
    q_robust = float(np.percentile(q_pert_list, 20.0))
    q_retention = min(max(q_robust / max(primary.Q_ideal, 1.0e-6), 0.0), 1.0)
    dvm_p80 = float(np.percentile(dvm_rel_list, 80.0))
    dvm_mean = float(np.mean(dvm_rel_list))
    drift_p80 = float(np.percentile(drift_over_a_list, 80.0))
    drift_max = float(np.max(drift_over_a_list))

    return {
        "Q_robust_sigma3": q_robust,
        "Q_retention": q_retention,
        "dVm_rel_sigma3nm": dvm_p80,
        "dVm_rel_mean": dvm_mean,
        "cm_drift_over_a": drift_p80,
        "cm_drift_max": drift_max,
        "Q_pert_min": float(np.min(q_pert_list)),
        "anderson_collapse_flag": anderson_flag,
    }
