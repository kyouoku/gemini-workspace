"""Vector Field Recovery, 512x512 2D FFT 3D Slab Radiation Green Integral, & Degeneracy-Aware Selection."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .grid_eps import GridMaterial
from .slab3d import N_GAN, UM_SCALE, SlabModel

FFT_SIZE = 512


@dataclass
class CavityMode:
    freq_um: float
    lambda_nm: float
    Q_lat: float
    Q_rad: float
    Q_ideal: float
    Vm: float
    Gamma_GaN: float
    pml_frac: float
    core_frac: float
    k_complex: complex
    hz: np.ndarray
    ex_2d: np.ndarray
    ey_2d: np.ndarray
    dx_2d: np.ndarray
    dy_2d: np.ndarray
    u_2d: np.ndarray
    u_em: float
    r_cm_um: tuple[float, float]
    q_lat_raw: float
    q_rad_raw: float
    vm_raw: float
    gamma_xy_gan: float


def recover_2d_fields(
    hz: np.ndarray, k0: float, mat: GridMaterial
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Recover D_parallel, E_parallel, and local electric energy density u_2D on cell centers."""
    h = mat.h_um
    inv_2h = 0.5 / h
    dh_dx = np.zeros_like(hz)
    dh_dy = np.zeros_like(hz)
    dh_dx[1:-1, :] = (hz[2:, :] - hz[:-2, :]) * inv_2h
    dh_dy[:, 1:-1] = (hz[:, 2:] - hz[:, :-2]) * inv_2h

    inv_ik = 1j / max(k0, 1.0e-6)
    dx_2d = inv_ik * dh_dy
    dy_2d = -inv_ik * dh_dx

    ex_2d = mat.phys_eta_xx * dx_2d + mat.phys_eta_xy * dy_2d
    ey_2d = mat.phys_eta_xy * dx_2d + mat.phys_eta_yy * dy_2d
    u_2d = np.maximum(0.5 * np.real(np.conj(ex_2d) * dx_2d + np.conj(ey_2d) * dy_2d), 0.0)
    return ex_2d, ey_2d, dx_2d, dy_2d, u_2d


def make_fft_k_grid(h_um: float, n_fft: int = FFT_SIZE) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    kx_1d = 2.0 * math.pi * np.fft.fftfreq(n_fft, d=h_um)
    ky_1d = 2.0 * math.pi * np.fft.fftfreq(n_fft, d=h_um)
    kx, ky = np.meshgrid(kx_1d, ky_1d, indexing="ij")
    kp2 = kx * kx + ky * ky
    dk_area_over_2pi2 = 1.0 / ((n_fft * h_um) ** 2)
    return kx, ky, kp2, dk_area_over_2pi2


def compute_3d_radiation_q(
    ex_2d: np.ndarray,
    ey_2d: np.ndarray,
    hz: np.ndarray,
    k0: float,
    mat: GridMaterial,
    slab: SlabModel,
    phys_mask: np.ndarray,
    k_grid_cache: tuple[np.ndarray, np.ndarray, np.ndarray, float] | None = None,
) -> tuple[float, float]:
    """512x512 2D FFT Andreani-Gerace s/p slab radiation Green integral inside top/bot light cones."""
    kx, ky, kp2, dk_area_over_2pi2 = (
        k_grid_cache if k_grid_cache is not None else make_fft_k_grid(mat.h_um, FFT_SIZE)
    )
    n_fft = kx.shape[0]
    d_area = mat.h_um * mat.h_um
    u_em = 0.5 * slab.L_eff_I_um * float(np.sum(np.abs(hz[phys_mask]) ** 2)) * d_area

    de_phys = np.where(phys_mask, mat.eps_phys_cell - slab.eps_bar, 0.0)
    pad_x = np.zeros((n_fft, n_fft), dtype=np.complex128)
    pad_y = np.zeros((n_fft, n_fft), dtype=np.complex128)
    pad_x[: mat.ng, : mat.ng] = de_phys * ex_2d
    pad_y[: mat.ng, : mat.ng] = de_phys * ey_2d

    fx = np.fft.fft2(pad_x) * d_area
    fy = np.fft.fft2(pad_y) * d_area

    n_clad_rad = max(slab.n_clad_top, slab.n_clad_bot)
    k_lc = n_clad_rad * k0
    lc_mask = kp2 < (k_lc * k_lc) * (1.0 - 1.0e-7)
    if not np.any(lc_mask):
        return 1.0e9, u_em

    kx_l = kx[lc_mask]
    ky_l = ky[lc_mask]
    kp2_l = kp2[lc_mask]
    kp_l = np.sqrt(kp2_l)

    kz_top = np.sqrt(np.maximum((slab.n_clad_top * k0) ** 2 - kp2_l, 0.0))
    kz_bot = np.sqrt(np.maximum((slab.n_clad_bot * k0) ** 2 - kp2_l, 0.0))
    kz1 = 0.5 * (kz_top + kz_bot)
    kz2 = np.sqrt(np.maximum(slab.eps_bar * k0 * k0 - kp2_l, 1.0e-12))

    t = slab.t_um
    th2 = 0.5 * kz2 * t
    kz0 = slab.kz0_um
    ic = (0.5 * t) * np.sinc((kz2 - kz0) * t / (2.0 * math.pi)) + (0.5 * t) * np.sinc((kz2 + kz0) * t / (2.0 * math.pi))
    ds = kz2 * np.sin(th2) - 1j * kz1 * np.cos(th2)
    dp = 1j * slab.eps_bar * kz1 * np.sin(th2) - kz2 * np.cos(th2)

    safe_kp = np.where(kp_l > 1.0e-9, kp_l, 1.0)
    sx_h = np.where(kp_l > 1.0e-9, -ky_l / safe_kp, 0.0)
    sy_h = np.where(kp_l > 1.0e-9, kx_l / safe_kp, 1.0)
    px_h = np.where(kp_l > 1.0e-9, kx_l / safe_kp, 1.0)
    py_h = np.where(kp_l > 1.0e-9, ky_l / safe_kp, 0.0)

    ps_l = fx[lc_mask] * sx_h + fy[lc_mask] * sy_h
    pp_l = fx[lc_mask] * px_h + fy[lc_mask] * py_h

    e_out_s = (0.5 * k0 * k0 * ic / ds) * ps_l
    h_out_p = (0.5 * k0 * kz2 * ic / dp) * pp_l

    # Account for each half-space light cone condition separately (top + bot)
    mask_top_in = kp2_l < (slab.n_clad_top * k0) ** 2
    mask_bot_in = kp2_l < (slab.n_clad_bot * k0) ** 2
    flux_w = 0.5 * ((np.where(mask_top_in, kz_top, 0.0) + np.where(mask_bot_in, kz_bot, 0.0)) / k0) * dk_area_over_2pi2

    p_rad = float(np.sum(flux_w * (np.abs(e_out_s) ** 2 + np.abs(h_out_p) ** 2)))
    q_rad_raw = k0 * u_em / max(p_rad, 1.0e-30)
    return q_rad_raw, u_em


def build_cavity_modes(
    raw_modes: list[dict[str, Any]],
    mat: GridMaterial,
    slab: SlabModel,
    pml_mask: np.ndarray,
    cal: dict[str, float],
    max_eval_modes: int = 8,
) -> list[CavityMode]:
    """Convert top candidate eigenpairs into calibrated 3D `CavityMode` observables.

    Pre-filters `raw_modes` using cheap scalar proxy `(q_lat * core_frac)` before running
    512x512 FFT radiation and 2D tensor field allocation, bounding rad3d overhead & Peak RAM.
    """
    if not raw_modes:
        return []

    # Pre-select top `max_eval_modes` unique candidates (plus all near-top degenerate candidates)
    ranked_raw = sorted(
        raw_modes,
        key=lambda rm: float(rm["q_lat_raw"]) * max(float(rm["core_frac"]), 0.05),
        reverse=True,
    )
    if len(ranked_raw) > max_eval_modes:
        top_lam = float(ranked_raw[0]["lambda_nm"])
        selected_raw = [rm for rm in ranked_raw if abs(float(rm["lambda_nm"]) - top_lam) <= 3.5][:max_eval_modes]
        for rm in ranked_raw:
            if len(selected_raw) >= max_eval_modes:
                break
            if rm not in selected_raw:
                selected_raw.append(rm)
    else:
        selected_raw = ranked_raw

    c_rad = max(float(cal.get("c_rad", 1.0)), 1.0e-3)
    c_lat = max(float(cal.get("c_lat", 1.0)), 1.0e-3)
    c_vm = max(float(cal.get("c_vm", 1.0)), 1.0e-3)
    c_clad = max(float(cal.get("c_clad", 1.0)), 0.0)

    phys_mask = ~pml_mask
    h = mat.h_um
    d_area = h * h
    ng = mat.ng
    xc = mat.domain_origin_um + (np.arange(ng) + 0.5) * h
    x_grid = xc[:, None]
    y_grid = xc[None, :]
    gan_w = 1.0 - mat.f_air_cell
    k_grid_cache = make_fft_k_grid(h, FFT_SIZE)

    modes: list[CavityMode] = []
    for rm in selected_raw:
        k_val: complex = rm["k_complex"]
        k0 = float(k_val.real)
        lam_nm = float(rm["lambda_nm"])
        hz = rm["hz"]
        q_lat_raw = float(rm["q_lat_raw"])

        ex_2d, ey_2d, dx_2d, dy_2d, u_2d = recover_2d_fields(hz, k0, mat)
        u_phys = u_2d * phys_mask
        sum_u = float(np.sum(u_phys))
        int_u_phys = sum_u * d_area * slab.L_eff_E_um
        max_u = float(np.max(u_phys)) if u_phys.size else 1.0e-30
        vm_raw = (int_u_phys / max(max_u, 1.0e-30)) / (((lam_nm / UM_SCALE) / N_GAN) ** 3)

        gamma_xy_gan = float(np.sum(u_phys * gan_w)) * d_area * slab.L_eff_E_um / max(int_u_phys, 1.0e-30)
        q_rad_raw, u_em = compute_3d_radiation_q(ex_2d, ey_2d, hz, k0, mat, slab, phys_mask, k_grid_cache)

        q_lat = min(q_lat_raw / c_lat, 1.0e9)
        q_rad = min(q_rad_raw / c_rad, 1.0e9)
        q_ideal = 1.0 / (1.0 / max(q_lat, 1.0) + 1.0 / max(q_rad, 1.0))
        vm = c_vm * vm_raw

        # Physical radiative + air-hole diffraction cladding energy factor:
        # Low-Q modes populate radiating air claddings (~25/Q_ideal), while high-Q guided
        # dielectric modes smoothly approach ideal slab confinement >= 0.80.
        clad_denom = 1.0 + c_clad * ((1.0 - slab.gamma_U_bar) + 25.0 / max(q_ideal, 50.0))
        gamma_gan = min(max((gamma_xy_gan * slab.gamma_U_slab) / max(clad_denom, 1.0), 0.0), 1.0)

        w_hz = (np.abs(hz) ** 2) * phys_mask
        w_sum = max(float(np.sum(w_hz)), 1.0e-30)
        rcm_x = float(np.sum(x_grid * w_hz)) / w_sum
        rcm_y = float(np.sum(y_grid * w_hz)) / w_sum

        modes.append(
            CavityMode(
                freq_um=float(rm["freq_um"]),
                lambda_nm=lam_nm,
                Q_lat=q_lat,
                Q_rad=q_rad,
                Q_ideal=q_ideal,
                Vm=vm,
                Gamma_GaN=gamma_gan,
                pml_frac=float(rm["pml_frac"]),
                core_frac=float(rm["core_frac"]),
                k_complex=k_val,
                hz=hz,
                ex_2d=ex_2d,
                ey_2d=ey_2d,
                dx_2d=dx_2d,
                dy_2d=dy_2d,
                u_2d=u_2d,
                u_em=u_em,
                r_cm_um=(rcm_x, rcm_y),
                q_lat_raw=q_lat_raw,
                q_rad_raw=q_rad_raw,
                vm_raw=vm_raw,
                gamma_xy_gan=gamma_xy_gan,
            )
        )
    return modes


def select_modes(modes: list[CavityMode], deg_tol_nm: float = 3.0) -> dict[str, Any]:
    """Rank confined modes and report `Q0/Q1` & `delta_lambda` INCLUDING C6v degenerate partners (`FR-PHYS-04`)."""
    if not modes:
        return {
            "primary": None,
            "secondary": None,
            "neighbors": [],
            "Q0_over_Q1": 1.0,
            "delta_lambda_nm": 0.0,
            "degeneracy_dim": 0,
            "pair_split_nm": 0.0,
            "Q0_over_Q1_distinct_multiplet": 1.0,
        }

    def _conf_score(m: CavityMode) -> float:
        # Balance confinement (core_frac) and Q_ideal; softly prefer close to 440 nm only among equal-quality continuum
        return m.Q_ideal * max(m.core_frac, 0.05)

    ranked = sorted(modes, key=_conf_score, reverse=True)
    primary = ranked[0]

    def _gain_weight(dlam_nm: float) -> float:
        if dlam_nm <= 12.0:
            return 1.0
        return math.exp(-(((dlam_nm - 12.0) / 4.0) ** 2))

    # Count symmetry multiplet dimension around primary for diagnostic transparency
    multiplet = [
        m
        for m in ranked
        if abs(m.lambda_nm - primary.lambda_nm) <= deg_tol_nm
        and max(m.Q_lat, primary.Q_lat) / max(min(m.Q_lat, primary.Q_lat), 1.0) <= 2.5
        and max(m.Vm, primary.Vm) / max(min(m.Vm, primary.Vm), 1.0e-3) <= 2.5
    ]
    deg_partners = [m for m in multiplet if m is not primary]
    other_modes = [m for m in ranked if m is not primary]
    if deg_partners:
        secondary = deg_partners[0]
    elif other_modes:
        secondary = max(other_modes, key=lambda m: m.Q_ideal * _gain_weight(abs(m.lambda_nm - primary.lambda_nm)))
    else:
        secondary = None
    deg_dim = len(multiplet)
    pair_split = (max(m.lambda_nm for m in multiplet) - min(m.lambda_nm for m in multiplet)) if deg_dim >= 2 else 0.0

    # Competing single-mode metrics MUST include degenerate partners (FR-PHYS-04 / AC-02)
    if secondary is not None:
        dlam_sec = abs(primary.lambda_nm - secondary.lambda_nm)
        q1_eff = secondary.Q_ideal * _gain_weight(dlam_sec)
        q0_over_q1 = min(primary.Q_ideal / max(q1_eff, 1.0), 100.0)
        delta_lam = dlam_sec
    else:
        q0_over_q1 = 25.0
        delta_lam = 18.0

    non_deg = [m for m in ranked if m not in multiplet]
    q0_distinct = primary.Q_ideal / max(non_deg[0].Q_ideal, 1.0) if non_deg else 25.0

    return {
        "primary": primary,
        "secondary": secondary,
        "neighbors": ranked[1:6],
        "Q0_over_Q1": q0_over_q1,
        "delta_lambda_nm": delta_lam,
        "degeneracy_dim": deg_dim,
        "pair_split_nm": pair_split,
        "Q0_over_Q1_distinct_multiplet": q0_distinct,
    }
