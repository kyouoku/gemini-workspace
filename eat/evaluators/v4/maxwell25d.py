"""Sparse 2D Stretched-Coordinate Cubic PML TE Maxwell Eigensolver (`FR-PHYS-03`, `FR-GATE-05`, rev4).

rev4 Extensions:
- Rectangular `(ngx, ngy)` grid support for high-aspect-ratio 1D nanobeams (`DFM-1D`).
- Topology-unbiased `in_body_frac` confinement metric replacing the `r <= 0.65 um` small-core bias.
- Single-LU dual-mode perturbed inverse iteration for fast systematic corner cliff detection.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from .grid_eps import GridMaterial, build_grid_material
from .slab3d import SlabModel

PML_THICKNESS_UM = 0.55
PML_R0_TARGET = 1.0e-8
UM_SCALE = 1000.0
MIN_FREQ_UM = 1.0 / 0.520  # ~1.9231 um^-1 (520.0 nm)
MAX_FREQ_UM = 1.0 / 0.380  # ~2.6316 um^-1 (380.0 nm)


def _pml_profile(
    coords_um: np.ndarray,
    center_um: float,
    pml_start_half_um: float,
    d_pml_um: float,
    sigma_max: float,
    k_ref: float,
) -> np.ndarray:
    """Complex stretching s(u) = 1 + i * sigma(u) / k_ref for e^{-i w t} outgoing wave decay."""
    dist = np.maximum(np.abs(coords_um - center_um) - pml_start_half_um, 0.0)
    zeta = np.clip(dist / max(d_pml_um, 1.0e-9), 0.0, 1.0)
    return 1.0 + 1j * (sigma_max / k_ref) * (zeta ** 3)


def assemble_maxwell_operator(
    mat: GridMaterial,
    slab: SlabModel,
    d_pml_um: float = PML_THICKNESS_UM,
    sigma_mult: float = 1.0,
) -> tuple[sp.csr_matrix, np.ndarray]:
    """Assemble fast 5-point stretched-coordinate complex Yee operator `L` (`L @ Hz = k^2 @ Hz`)."""
    ngx, ngy = mat.ngx, mat.ngy
    h = mat.h_um
    inv_h2 = 1.0 / (h * h)
    pml_start_x = 0.5 * mat.L_x_um - d_pml_um
    pml_start_y = 0.5 * mat.L_y_um - d_pml_um
    dom_cx = mat.origin_x_um + 0.5 * mat.L_x_um
    dom_cy = mat.origin_y_um + 0.5 * mat.L_y_um
    k_ref = 2.0 * math.pi / slab.lam_um
    sigma_max = sigma_mult * (4.0 * math.log(1.0 / PML_R0_TARGET)) / (2.0 * slab.n_eff_core * max(d_pml_um, 1.0e-6))

    x_c = mat.origin_x_um + (np.arange(ngx) + 0.5) * h
    y_c = mat.origin_y_um + (np.arange(ngy) + 0.5) * h
    x_e = mat.origin_x_um + np.arange(1, ngx) * h
    y_e = mat.origin_y_um + np.arange(1, ngy) * h

    sxc = _pml_profile(x_c, dom_cx, pml_start_x, d_pml_um, sigma_max, k_ref)
    syc = _pml_profile(y_c, dom_cy, pml_start_y, d_pml_um, sigma_max, k_ref)
    sxe = _pml_profile(x_e, dom_cx, pml_start_x, d_pml_um, sigma_max, k_ref)
    sye = _pml_profile(y_e, dom_cy, pml_start_y, d_pml_um, sigma_max, k_ref)

    wx = mat.eta_xx * (syc[None, :] / sxe[:, None]) * inv_h2
    wy = mat.eta_yy * (sxc[:, None] / sye[None, :]) * inv_h2

    n_tot = ngx * ngy
    idx = np.arange(n_tot, dtype=np.int32).reshape(ngx, ngy)

    diag = np.zeros((ngx, ngy), dtype=np.complex128)
    u_x = idx[:-1, :].ravel()
    v_x = idx[1:, :].ravel()
    wx_f = wx.ravel()
    diag[:-1, :] += wx
    diag[1:, :] += wx

    u_y = idx[:, :-1].ravel()
    v_y = idx[:, 1:].ravel()
    wy_f = wy.ravel()
    diag[:, :-1] += wy
    diag[:, 1:] += wy

    all_i = idx.ravel()
    rows = np.concatenate([u_x, v_x, u_y, v_y, all_i])
    cols = np.concatenate([v_x, u_x, v_y, u_y, all_i])
    vals = np.concatenate([-wx_f, -wx_f, -wy_f, -wy_f, diag.ravel()])

    K = sp.coo_matrix((vals, (rows, cols)), shape=(n_tot, n_tot), dtype=np.complex128).tocsr()
    inv_scell = (1.0 / (sxc[:, None] * syc[None, :])).ravel()
    L = sp.diags(inv_scell, offsets=0, format="csr") @ K

    pml_mask = (np.abs(x_c - dom_cx)[:, None] > pml_start_x) | (np.abs(y_c - dom_cy)[None, :] > pml_start_y)
    return L, pml_mask


def solve_raw_eigenpairs(
    L_op: sp.csr_matrix,
    pml_mask: np.ndarray,
    mat: GridMaterial,
    *,
    k_eigs: int = 10,
    shifts_nm: tuple[float, ...] = (440.0,),
    fallback_shifts_nm: tuple[float, ...] = (406.0, 474.0),
    tol: float = 1.0e-5,
) -> list[dict[str, Any]]:
    """Solve complex shifted-invert eigenproblem using fast `MMD_AT_PLUS_A` sparse LU."""
    ngx, ngy = mat.ngx, mat.ngy
    n_tot = ngx * ngy
    h = mat.h_um
    cx0, cy0 = mat.centroid_um
    xc = mat.origin_x_um + (np.arange(ngx) + 0.5) * h
    yc = mat.origin_y_um + (np.arange(ngy) + 0.5) * h
    core_mask = np.hypot(xc[:, None] - cx0, yc[None, :] - cy0) <= 0.65
    body_mask = mat.in_body_mask & (~pml_mask)

    raw_modes: list[dict[str, Any]] = []
    ident = sp.eye(n_tot, format="csc", dtype=np.complex128)
    L_csc = L_op.tocsc()
    rng_v0 = np.random.default_rng(12345)
    v0 = rng_v0.standard_normal(n_tot) + 0.1j * rng_v0.standard_normal(n_tot)
    v0 = v0.astype(np.complex128)

    def _run_shift(lam_s_nm: float) -> None:
        sigma = (2.0 * math.pi / (lam_s_nm / UM_SCALE)) ** 2
        A_shift = L_csc - sigma * ident
        lu = spla.splu(A_shift, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.01)
        opinv = spla.LinearOperator(A_shift.shape, matvec=lu.solve, dtype=np.complex128)
        vals, vecs = spla.eigs(
            L_op,
            k=k_eigs,
            sigma=sigma,
            OPinv=opinv,
            which="LM",
            v0=v0,
            tol=tol,
            maxiter=300,
        )
        for j in range(vals.shape[0]):
            kv = np.sqrt(vals[j])
            if kv.real <= 0:
                kv = -kv
            freq_um = float(kv.real / (2.0 * math.pi))
            if not (MIN_FREQ_UM <= freq_um <= MAX_FREQ_UM):
                continue
            im_k = float(kv.imag)
            if im_k > 1.0e-6:
                continue

            hz = vecs[:, j].reshape(ngx, ngy)
            norm_hz = float(np.sqrt(np.sum(np.abs(hz) ** 2)))
            if norm_hz <= 0.0 or not math.isfinite(norm_hz):
                continue
            hz = hz / norm_hz

            pml_frac = float(np.sum(np.abs(hz[pml_mask]) ** 2))
            if pml_frac > 0.50:
                continue
            core_frac = float(np.sum(np.abs(hz[core_mask]) ** 2))
            in_body_frac = float(np.sum(np.abs(hz[body_mask]) ** 2))
            abs2_phys = (np.abs(hz) ** 2) * (~pml_mask)
            s1_p = float(np.sum(abs2_phys))
            s2_p = float(np.sum(abs2_phys * abs2_phys))
            a_eff_um2 = ((s1_p * s1_p) / max(s2_p, 1.0e-30)) * (h * h)
            lam_nm = UM_SCALE / freq_um

            if any(
                abs(lam_nm - prev["lambda_nm"]) < 0.15 and abs(complex(np.vdot(hz, prev["hz"]))) > 0.85
                for prev in raw_modes
            ):
                continue

            q_lat_raw = min(-float(kv.real) / (2.0 * min(im_k, -1.0e-11)), 1.0e9)
            raw_modes.append(
                {
                    "k_complex": complex(kv),
                    "freq_um": freq_um,
                    "lambda_nm": lam_nm,
                    "q_lat_raw": q_lat_raw,
                    "pml_frac": pml_frac,
                    "core_frac": core_frac,
                    "in_body_frac": in_body_frac,
                    "a_eff_um2": a_eff_um2,
                    "hz": hz,
                }
            )

    def _has_good_confined(modes: list[dict[str, Any]]) -> bool:
        shape = mat.outer_boundary.get("slab_shape", "infinite_slab")
        if shape == "infinite_slab":
            return any(
                m["pml_frac"] < 0.35 and (m["core_frac"] >= 0.18 or m["q_lat_raw"] >= 260.0)
                for m in modes
            )
        return any(
            m["pml_frac"] < 0.35
            and m["in_body_frac"] >= 0.45
            and (
                (m["a_eff_um2"] <= 2.0 and m["q_lat_raw"] >= 260.0)
                or (m["pml_frac"] < 0.02 and m["q_lat_raw"] >= 900.0)
            )
            for m in modes
        )

    for s_lam in shifts_nm:
        _run_shift(s_lam)

    if not _has_good_confined(raw_modes) and fallback_shifts_nm:
        shape = mat.outer_boundary.get("slab_shape", "infinite_slab")
        for s_lam in fallback_shifts_nm:
            _run_shift(s_lam)
            if _has_good_confined(raw_modes) or (
                shape == "infinite_slab"
                and any(
                    m["pml_frac"] < 0.15 and m["core_frac"] >= 0.155 and m["q_lat_raw"] >= 110.0
                    for m in raw_modes
                )
            ):
                break

    return raw_modes


def refine_perturbed_mode_direct(
    holes_pert_xy_nm: np.ndarray,
    radii_pert_nm: np.ndarray,
    slab: SlabModel,
    ng: int,
    L_um: float,
    k0_init: float,
    hz_init: np.ndarray,
    d_pml_um: float = PML_THICKNESS_UM,
    n_iter: int = 3,
    *,
    outer_boundary: dict[str, Any] | None = None,
    L_y_um: float | None = None,
    ngy: int | None = None,
    grid_shift_um: tuple[float, float] = (0.0, 0.0),
    sec_hz_init: np.ndarray | None = None,
) -> tuple[Any, ...]:
    """Direct perturbed inverse-iteration check (Layer-2 hybrid MC & systematic corner cliffs).

    If `sec_hz_init` is None, returns `(kp, hz_p, mat_p, pml_mask)` (backward-compatible 4-tuple).
    If `sec_hz_init` is provided, reuses the same LU factorization to also refine the closest
    competing mode (orthogonalized against `hz_p`) and returns `(kp, hz_p, mat_p, pml_mask, kp_sec, hz_sec)`.
    """
    mat_p = build_grid_material(
        holes_pert_xy_nm,
        radii_pert_nm,
        slab,
        ng=ng,
        L_um=L_um,
        outer_boundary=outer_boundary,
        L_y_um=L_y_um,
        ngy=ngy,
        grid_shift_um=grid_shift_um,
    )
    L_p, pml_mask = assemble_maxwell_operator(mat_p, slab, d_pml_um=d_pml_um)
    ngx_p, ngy_p = mat_p.ngx, mat_p.ngy
    n_tot = ngx_p * ngy_p
    sigma = float(k0_init ** 2)
    A_shift = L_p.tocsc() - sigma * sp.eye(n_tot, format="csc", dtype=np.complex128)
    lu = spla.splu(A_shift, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.01)

    v = hz_init.ravel().astype(np.complex128, copy=True)
    v /= max(float(np.linalg.norm(v)), 1.0e-12)
    for _ in range(n_iter):
        v = lu.solve(v)
        nrm = float(np.linalg.norm(v))
        if nrm > 0.0:
            v /= nrm

    lv = L_p @ v
    lam_sq = complex(np.vdot(v, lv) / np.vdot(v, v))
    kv = np.sqrt(lam_sq)
    if kv.real <= 0:
        kv = -kv

    if sec_hz_init is None:
        return complex(kv), v.reshape(ngx_p, ngy_p), mat_p, pml_mask

    # Reuse the already-factored LU to track competing mode shift (2 deflated inverse-iteration steps)
    v2 = sec_hz_init.ravel().astype(np.complex128, copy=True)
    v2 -= complex(np.vdot(v, v2)) * v
    nrm2 = float(np.linalg.norm(v2))
    if nrm2 > 1.0e-12:
        v2 /= nrm2
        for _ in range(2):
            v2 = lu.solve(v2)
            v2 -= complex(np.vdot(v, v2)) * v
            nrm2 = float(np.linalg.norm(v2))
            if nrm2 > 1.0e-12:
                v2 /= nrm2
        lv2 = L_p @ v2
        lam2_sq = complex(np.vdot(v2, lv2) / max(abs(complex(np.vdot(v2, v2))), 1.0e-15))
        kv2 = np.sqrt(lam2_sq)
        if kv2.real <= 0:
            kv2 = -kv2
        return complex(kv), v.reshape(ngx_p, ngy_p), mat_p, pml_mask, complex(kv2), v2.reshape(ngx_p, ngy_p)

    return complex(kv), v.reshape(ngx_p, ngy_p), mat_p, pml_mask, None, None
