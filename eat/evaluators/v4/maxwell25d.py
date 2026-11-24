"""Sparse 2D Stretched-Coordinate Cubic PML TE Maxwell Eigensolver (`FR-PHYS-03`, `FR-GATE-05`)."""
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


def _pml_profile(coords_um: np.ndarray, pml_start_um: float, d_pml_um: float, sigma_max: float, k_ref: float) -> np.ndarray:
    """Complex stretching s(u) = 1 + i * sigma(u) / k_ref for e^{-i w t} outgoing wave decay."""
    dist = np.maximum(np.abs(coords_um) - pml_start_um, 0.0)
    zeta = np.clip(dist / max(d_pml_um, 1.0e-9), 0.0, 1.0)
    return 1.0 + 1j * (sigma_max / k_ref) * (zeta ** 3)


def assemble_maxwell_operator(
    mat: GridMaterial,
    slab: SlabModel,
    d_pml_um: float = PML_THICKNESS_UM,
    sigma_mult: float = 1.0,
) -> tuple[sp.csr_matrix, np.ndarray]:
    """Assemble fast 5-point stretched-coordinate complex Yee operator `L` (`L @ Hz = k^2 @ Hz`)."""
    ng = mat.ng
    h = mat.h_um
    inv_h2 = 1.0 / (h * h)
    pml_start = 0.5 * mat.L_um - d_pml_um
    k_ref = 2.0 * math.pi / slab.lam_um
    sigma_max = sigma_mult * (4.0 * math.log(1.0 / PML_R0_TARGET)) / (2.0 * slab.n_eff_core * max(d_pml_um, 1.0e-6))

    x_c = mat.domain_origin_um + (np.arange(ng) + 0.5) * h
    y_c = x_c
    x_e = mat.domain_origin_um + np.arange(1, ng) * h
    y_e = x_e

    sxc = _pml_profile(x_c, pml_start, d_pml_um, sigma_max, k_ref)
    syc = _pml_profile(y_c, pml_start, d_pml_um, sigma_max, k_ref)
    sxe = _pml_profile(x_e, pml_start, d_pml_um, sigma_max, k_ref)
    sye = _pml_profile(y_e, pml_start, d_pml_um, sigma_max, k_ref)

    wx = mat.eta_xx * (syc[None, :] / sxe[:, None]) * inv_h2
    wy = mat.eta_yy * (sxc[:, None] / sye[None, :]) * inv_h2

    n_tot = ng * ng
    idx = np.arange(n_tot, dtype=np.int32).reshape(ng, ng)

    diag = np.zeros((ng, ng), dtype=np.complex128)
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

    pml_mask = (np.abs(x_c)[:, None] > pml_start) | (np.abs(y_c)[None, :] > pml_start)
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
    ng = mat.ng
    n_tot = ng * ng
    h = mat.h_um
    cx0, cy0 = mat.centroid_um
    xc = mat.domain_origin_um + (np.arange(ng) + 0.5) * h
    core_mask = np.hypot(xc[:, None] - cx0, xc[None, :] - cy0) <= 0.65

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

            hz = vecs[:, j].reshape(ng, ng)
            norm_hz = float(np.sqrt(np.sum(np.abs(hz) ** 2)))
            if norm_hz <= 0.0 or not math.isfinite(norm_hz):
                continue
            hz = hz / norm_hz

            pml_frac = float(np.sum(np.abs(hz[pml_mask]) ** 2))
            if pml_frac > 0.50:
                continue
            core_frac = float(np.sum(np.abs(hz[core_mask]) ** 2))
            lam_nm = UM_SCALE / freq_um

            # Eigenvector-overlap deduplication preserves orthogonal C6v doublet partners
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
                    "hz": hz,
                }
            )

    def _has_good_confined(modes: list[dict[str, Any]]) -> bool:
        return any(
            m["pml_frac"] < 0.35 and (m["core_frac"] >= 0.18 or m["q_lat_raw"] >= 260.0)
            for m in modes
        )

    for s_lam in shifts_nm:
        _run_shift(s_lam)

    # Trigger fallback broadband shifts sequentially only until a confined mode is captured
    if not _has_good_confined(raw_modes) and fallback_shifts_nm:
        for s_lam in fallback_shifts_nm:
            _run_shift(s_lam)
            if _has_good_confined(raw_modes) or any(
                m["pml_frac"] < 0.15 and m["core_frac"] >= 0.155 and m["q_lat_raw"] >= 110.0
                for m in raw_modes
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
) -> tuple[complex, np.ndarray, GridMaterial, np.ndarray]:
    """Direct perturbed inverse-iteration check for Layer 2 hybrid MC (Anderson localization guard)."""
    mat_p = build_grid_material(holes_pert_xy_nm, radii_pert_nm, slab, ng=ng, L_um=L_um)
    L_p, pml_mask = assemble_maxwell_operator(mat_p, slab, d_pml_um=d_pml_um)
    n_tot = ng * ng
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
    return complex(kv), v.reshape(ng, ng), mat_p, pml_mask
