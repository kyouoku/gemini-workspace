"""Exact Complex-Symmetric Local-Stencil Adjoint Gradient Engine (`adjoint_25d.py`, rev4).

Computes analytical-stencil coordinate gradients `d(lambda_nm)/d(x_k, y_k)` and
`d(ln Q_lat)/d(x_k, y_k)` for ALL N holes simultaneously using a SINGLE eigensolve
(zero extra LU factorizations!), exploiting the exact complex-symmetry of the stretched-
coordinate Yee operator `L = D^{-1} K` (`K^T = K`, `D^T = D` => exact left eigenvector
`v_L^T = v_R^T D`, so `d(k^2)/dp = (v_R^T (dK/dp) v_R) / (v_R^T D v_R)`).
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from .gates import check_fabrication_gates, extract_geometry, extract_outer_boundary
from .grid_eps import SUBPIXEL_OVERSAMPLE, GridMaterial, _farjadpour_tensor, _hole_sdf_and_normal_block, build_grid_material, canonical_align_geometry
from .maxwell25d import PML_THICKNESS_UM, _pml_profile, assemble_maxwell_operator, solve_raw_eigenpairs
from .rad3d import build_cavity_modes, compute_sidewall_participation, select_modes
from .slab3d import LAMBDA_REF_NM, UM_SCALE, SlabModel, estimate_pitch_and_fill, resolve_regime, solve_slab3d

XY_PAD_UM = 0.45


def compute_local_adjoint_gradients(
    holes_xy_nm: np.ndarray,
    radii_nm: np.ndarray,
    hz: np.ndarray,
    k_complex: complex,
    mat: GridMaterial,
    slab: SlabModel,
    *,
    d_pml_um: float = PML_THICKNESS_UM,
    step_nm: float = 0.5,
    hole_indices: list[int] | None = None,
) -> dict[str, np.ndarray]:
    """Compute exact local-stencil adjoint gradients of `k_complex`, `lambda_nm`, and `ln(Q_lat)`.

    Returns dict with `(N, 2)` float64 arrays `d_lambda_dxy` [nm/nm] and `d_log_qlat_dxy` [1/nm].
    Note: Gradients are returned in the SAME coordinate frame as `holes_xy_nm`.
    """
    ngx, ngy = mat.ngx, mat.ngy
    h = mat.h_um
    inv_h2 = 1.0 / (h * h)
    os_factor = SUBPIXEL_OVERSAMPLE
    h_sub = h / float(os_factor)
    step_fine = h / float(2 * os_factor)

    pml_start_x = 0.5 * mat.L_x_um - d_pml_um
    pml_start_y = 0.5 * mat.L_y_um - d_pml_um
    dom_cx = mat.origin_x_um + 0.5 * mat.L_x_um
    dom_cy = mat.origin_y_um + 0.5 * mat.L_y_um
    k_ref = 2.0 * math.pi / slab.lam_um
    sigma_max = (4.0 * math.log(1.0 / 1.0e-8)) / (2.0 * slab.n_eff_core * max(d_pml_um, 1.0e-6))

    x_c = mat.origin_x_um + (np.arange(ngx) + 0.5) * h
    y_c = mat.origin_y_um + (np.arange(ngy) + 0.5) * h
    x_e = mat.origin_x_um + np.arange(1, ngx) * h
    y_e = mat.origin_y_um + np.arange(1, ngy) * h

    sxc = _pml_profile(x_c, dom_cx, pml_start_x, d_pml_um, sigma_max, k_ref)
    syc = _pml_profile(y_c, dom_cy, pml_start_y, d_pml_um, sigma_max, k_ref)
    sxe = _pml_profile(x_e, dom_cx, pml_start_x, d_pml_um, sigma_max, k_ref)
    sye = _pml_profile(y_e, dom_cy, pml_start_y, d_pml_um, sigma_max, k_ref)

    # Complex-symmetric normalization denominator: v_R^T D v_R (unconjugated!)
    d_cell = sxc[:, None] * syc[None, :]
    denom = complex(np.sum(d_cell * (hz * hz)))
    if abs(denom) < 1.0e-20:
        n_h = holes_xy_nm.shape[0]
        return {
            "d_lambda_dxy": np.zeros((n_h, 2), dtype=np.float64),
            "d_log_qlat_dxy": np.zeros((n_h, 2), dtype=np.float64),
        }

    # Precompute edge sensitivities: coeff_x[i,j] * d_eta_xx[i,j], coeff_y[i,j] * d_eta_yy[i,j]
    diff_x = hz[1:, :] - hz[:-1, :]
    diff_y = hz[:, 1:] - hz[:, :-1]
    sens_x = (syc[None, :] / sxe[:, None]) * inv_h2 * (diff_x * diff_x) / denom
    sens_y = (sxc[:, None] / sye[None, :]) * inv_h2 * (diff_y * diff_y) / denom

    holes_um = np.asarray(holes_xy_nm, dtype=np.float64) / UM_SCALE
    radii_um = np.asarray(radii_nm, dtype=np.float64) / UM_SCALE
    n_holes = holes_um.shape[0]

    # Spatial index helper: find neighbors within interaction radius of each hole patch
    d_lambda = np.zeros((n_holes, 2), dtype=np.float64)
    d_log_qlat = np.zeros((n_holes, 2), dtype=np.float64)
    k0 = float(k_complex.real)
    im_k = min(float(k_complex.imag), -1.0e-11)
    lam_nm = UM_SCALE * 2.0 * math.pi / max(k0, 1.0e-9)
    dp_um = step_nm / UM_SCALE

    indices = list(range(n_holes)) if hole_indices is None else hole_indices

    def _patch_quad(
        patch_holes_um: np.ndarray,
        patch_radii_um: np.ndarray,
        ix0: int,
        ix1: int,
        iy0: int,
        iy1: int,
    ) -> complex:
        nx_c = ix1 - ix0
        ny_c = iy1 - iy0
        # Fine grid covering cells [ix0..ix1-1] and their interior x/y edges
        x0_f = mat.origin_x_um + ix0 * h + step_fine
        y0_f = mat.origin_y_um + iy0 * h + step_fine
        phi_p, nx_p, ny_p = _hole_sdf_and_normal_block(
            patch_holes_um,
            patch_radii_um,
            x0_f,
            y0_f,
            step_fine,
            nx_c * 2 * os_factor,
            ny_c * 2 * os_factor,
            outer_boundary=mat.outer_boundary,
        )

        def _ex5(arr: np.ndarray, sx: int, cx: int, sy: int, cy: int) -> np.ndarray:
            sub = arr[sx : sx + cx * 10 : 2, sy : sy + cy * 10 : 2]
            return sub.reshape(cx, os_factor, cy, os_factor).transpose(0, 2, 1, 3)

        val = 0.0j
        if nx_c > 1:
            x_phi = _ex5(phi_p, 5, nx_c - 1, 0, ny_c)
            x_nx = _ex5(nx_p, 5, nx_c - 1, 0, ny_c)
            x_ny = _ex5(ny_p, 5, nx_c - 1, 0, ny_c)
            _, eta_x, _, _ = _farjadpour_tensor(
                x_phi, x_nx, x_ny, h_sub, slab.eps_gan_eff, slab.eps_hole_eff, slab.eta_gan_eff, slab.eta_hole_eff
            )
            val += complex(np.sum(sens_x[ix0 : ix1 - 1, iy0:iy1] * eta_x))
        if ny_c > 1:
            y_phi = _ex5(phi_p, 0, nx_c, 5, ny_c - 1)
            y_nx = _ex5(nx_p, 0, nx_c, 5, ny_c - 1)
            y_ny = _ex5(ny_p, 0, nx_c, 5, ny_c - 1)
            eta_y, _, _, _ = _farjadpour_tensor(
                y_phi, y_nx, y_ny, h_sub, slab.eps_gan_eff, slab.eps_hole_eff, slab.eta_gan_eff, slab.eta_hole_eff
            )
            val += complex(np.sum(sens_y[ix0:ix1, iy0 : iy1 - 1] * eta_y))
        return val

    for idx in indices:
        hx, hy = float(holes_um[idx, 0]), float(holes_um[idx, 1])
        hr = float(radii_um[idx])
        pad = hr + dp_um + 1.5 * h
        ix0 = max(0, int(math.floor((hx - pad - mat.origin_x_um) / h)))
        ix1 = min(ngx, int(math.ceil((hx + pad - mat.origin_x_um) / h)) + 1)
        iy0 = max(0, int(math.floor((hy - pad - mat.origin_y_um) / h)))
        iy1 = min(ngy, int(math.ceil((hy + pad - mat.origin_y_um) / h)) + 1)
        if ix1 - ix0 < 2 or iy1 - iy0 < 2:
            continue

        # Only include holes whose SDF could touch this patch
        x_lo = mat.origin_x_um + ix0 * h - (hr + 2.0 * h)
        x_hi = mat.origin_x_um + ix1 * h + (hr + 2.0 * h)
        y_lo = mat.origin_y_um + iy0 * h - (hr + 2.0 * h)
        y_hi = mat.origin_y_um + iy1 * h + (hr + 2.0 * h)
        nbr_mask = (
            (holes_um[:, 0] >= x_lo)
            & (holes_um[:, 0] <= x_hi)
            & (holes_um[:, 1] >= y_lo)
            & (holes_um[:, 1] <= y_hi)
        )
        nbr_idxs = np.nonzero(nbr_mask)[0]
        local_pos = int(np.nonzero(nbr_idxs == idx)[0][0])
        sub_h = holes_um[nbr_idxs].copy()
        sub_r = radii_um[nbr_idxs]

        for axis in (0, 1):
            sub_h[local_pos, axis] = holes_um[idx, axis] + dp_um
            q_plus = _patch_quad(sub_h, sub_r, ix0, ix1, iy0, iy1)
            sub_h[local_pos, axis] = holes_um[idx, axis] - dp_um
            q_minus = _patch_quad(sub_h, sub_r, ix0, ix1, iy0, iy1)
            sub_h[local_pos, axis] = holes_um[idx, axis]

            dk2_dp = (q_plus - q_minus) / (2.0 * step_nm)  # per nm
            dk_dp = dk2_dp / (2.0 * k_complex)
            d_lambda[idx, axis] = -(lam_nm / max(k0, 1.0e-9)) * float(dk_dp.real)
            d_log_qlat[idx, axis] = float(dk_dp.real) / max(k0, 1.0e-9) - float(dk_dp.imag) / im_k

    return {
        "d_lambda_dxy": d_lambda,
        "d_log_qlat_dxy": d_log_qlat,
    }


def compute_hole_gradients_v4(
    design: dict[str, Any],
    *,
    ng: int = 161,
    regime: str | None = None,
    step_nm: float = 0.5,
    calibration: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """End-to-end black-box coordinate gradient query for a candidate cavity design."""
    from .evaluator_v4 import load_calibration

    ok, msg, geom_meta = check_fabrication_gates(design, regime=regime, ban_l3_core=False)
    if not ok:
        return {"ok": False, "error": msg}

    cal_full = calibration or load_calibration()
    cal_params = cal_full.get("params", {})
    t_nm, r0_nm, holes_3 = extract_geometry(design)
    outer_boundary = extract_outer_boundary(design)
    holes_xy_nm = np.asarray([(x, y) for x, y, _ in holes_3], dtype=np.float64)
    radii_nm = np.asarray([r for _, _, r in holes_3], dtype=np.float64)

    reg_name, nt, nb, sac_t = resolve_regime(regime)
    _, f_air = estimate_pitch_and_fill(holes_xy_nm, r0_nm, outer_boundary=outer_boundary)
    slab = solve_slab3d(
        t_nm,
        f_air,
        LAMBDA_REF_NM,
        n_clad_top=nt,
        n_clad_bot=nb,
        c_eps_eff=float(cal_params.get("c_eps_eff", 1.0)),
        sac_t_nm=sac_t,
    )

    shape = outer_boundary["slab_shape"]
    if shape == "nanobeam":
        L_x_um = float(outer_boundary["beam_length_nm"]) / UM_SCALE + 2.0 * (XY_PAD_UM + PML_THICKNESS_UM)
        L_y_um = float(outer_boundary["beam_width_nm"]) / UM_SCALE + 2.0 * (0.65 + PML_THICKNESS_UM)
        ngx_use = min(361, max(ng, int(round(L_x_um / 0.032))))
        if ngx_use % 2 == 0:
            ngx_use += 1
        h_use = L_x_um / float(ngx_use)
        ngy_use = max(55, int(round(L_y_um / h_use)))
        if ngy_use % 2 == 0:
            ngy_use += 1
        L_y_use = ngy_use * h_use
        mat = build_grid_material(
            holes_xy_nm, radii_nm, slab, ng=ngx_use, L_um=L_x_um, outer_boundary=outer_boundary, L_y_um=L_y_use, ngy=ngy_use
        )
    else:
        if shape == "disk":
            max_r_um = float(outer_boundary["outer_radius_nm"]) / UM_SCALE
        else:
            cx0, cy0 = float(np.mean(holes_xy_nm[:, 0])), float(np.mean(holes_xy_nm[:, 1]))
            max_r_um = float(np.max(np.hypot(holes_xy_nm[:, 0] - cx0, holes_xy_nm[:, 1] - cy0) + radii_nm)) / UM_SCALE
        L_um = 2.0 * (max(max_r_um, 1.90) + XY_PAD_UM + PML_THICKNESS_UM)
        mat = build_grid_material(holes_xy_nm, radii_nm, slab, ng=ng, L_um=L_um, outer_boundary=outer_boundary)

    L_op, pml_mask = assemble_maxwell_operator(mat, slab)
    raw_modes = solve_raw_eigenpairs(L_op, pml_mask, mat, k_eigs=10, tol=3.0e-4)
    modes = build_cavity_modes(raw_modes, mat, slab, pml_mask, cal_params, holes_xy_nm=holes_xy_nm, radii_nm=radii_nm)
    sel = select_modes(modes, slab_shape=shape)
    primary = sel["primary"]
    if primary is None:
        return {"ok": False, "error": "No valid cavity mode found."}
    primary.S_wall = compute_sidewall_participation(
        primary.ex_2d, primary.ey_2d, primary.dx_2d, primary.dy_2d, primary.u_2d * (~pml_mask), mat,
        holes_xy_nm=holes_xy_nm, radii_nm=radii_nm,
    )

    grads = compute_local_adjoint_gradients(
        holes_xy_nm, radii_nm, primary.hz, primary.k_complex, mat, slab, step_nm=step_nm
    )
    return {
        "ok": True,
        "regime": reg_name,
        "lambda0_nm": round(primary.lambda_nm, 4),
        "Q_ideal": round(primary.Q_ideal, 3),
        "Q_lat": round(primary.Q_lat, 3),
        "Q_rad": round(primary.Q_rad, 3),
        "S_wall": round(primary.S_wall, 5),
        "d_lambda_dxy": grads["d_lambda_dxy"].tolist(),
        "d_log_qlat_dxy": grads["d_log_qlat_dxy"].tolist(),
    }
