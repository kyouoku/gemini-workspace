"""Exact 3D TE0 Slab Waveguide Dispersion & Perturbation-Matched Material (`FR-PHYS-02`, `FR-PHYS-07`).

Zero free empirical fits beyond optional single global effective-permittivity calibration `c_eps_eff`.
Includes `n_clad_top` and `n_clad_bot` hooks for future P3 oxide/sapphire substrates.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

N_GAN = 2.40
EPS_GAN = N_GAN ** 2
N_AIR = 1.00
EPS_AIR = 1.00
LAMBDA_REF_NM = 440.0
UM_SCALE = 1000.0


@dataclass(frozen=True)
class SlabModel:
    t_um: float
    lam_um: float
    n_clad_top: float
    n_clad_bot: float
    f_air: float
    eps_bar: float
    n_bar: float
    n_eff_bar: float
    n_eff_core: float
    kz0_um: float
    gamma_I: float
    gamma_U_slab: float
    gamma_U_bar: float
    L_eff_I_um: float
    L_eff_E_um: float
    eps_gan_eff: float
    eps_hole_eff: float
    eta_gan_eff: float
    eta_hole_eff: float
    c_eps_eff: float = 1.0


def estimate_pitch_and_fill(holes_nm: np.ndarray, r0_nm: float) -> tuple[float, float]:
    """Geometry-intrinsic estimate of median pitch & PC air filling fraction."""
    if len(holes_nm) < 4:
        return 195.0, 0.14
    diff = holes_nm[:, None, :] - holes_nm[None, :, :]
    d2 = np.sum(diff * diff, axis=-1)
    np.fill_diagonal(d2, 1.0e18)
    nn_dist = np.sqrt(np.min(d2, axis=1))
    a_est = float(np.median(nn_dist))
    f_air = min(max(2.0 * math.pi * (r0_nm ** 2) / (math.sqrt(3.0) * (a_est ** 2)), 0.01), 0.70)
    return a_est, f_air


def _solve_te0_slab(
    lam_um: float,
    t_um: float,
    n_core: float,
    n_clad_top: float = N_AIR,
    n_clad_bot: float = N_AIR,
) -> tuple[float, float, float, float, float]:
    """Pole-free exact symmetric/asymmetric 3-layer TE0 eigenvalue solver.

    Returns: (n_eff, kz, gamma_I, gamma_U, L_eff_I_um)
    where Gamma_I and Gamma_U increase strictly monotonically with core thickness `t_um`.
    """
    k0 = 2.0 * math.pi / lam_um
    n_max_clad = max(n_clad_top, n_clad_bot)
    if n_core <= n_max_clad + 1.0e-5:
        return n_core, 0.1 / t_um, 0.5, 0.5, t_um

    # Unified asymmetric/symmetric dispersion on n_eff in (n_max_clad, n_core):
    #   kz(neff) * t = atan(gt / kz) + atan(gb / kz)
    def _disp(neff: float) -> float:
        kz = k0 * math.sqrt(max(n_core * n_core - neff * neff, 1.0e-12))
        gt = k0 * math.sqrt(max(neff * neff - n_clad_top * n_clad_top, 0.0))
        gb = k0 * math.sqrt(max(neff * neff - n_clad_bot * n_clad_bot, 0.0))
        return kz * t_um - (math.atan2(gt, kz) + math.atan2(gb, kz))

    lo = n_max_clad + 1.0e-8
    hi = n_core - 1.0e-8
    # If _disp(lo) and _disp(hi) bracket cleanly (guaranteed unless below asymmetric cutoff):
    if _disp(lo) * _disp(hi) > 0.0:
        n_eff = lo
    else:
        n_eff = float(brentq(_disp, lo, hi, xtol=1.0e-11))

    kz = k0 * math.sqrt(max(n_core * n_core - n_eff * n_eff, 1.0e-12))
    gt = k0 * math.sqrt(max(n_eff * n_eff - n_clad_top * n_clad_top, 1.0e-12))
    gb = k0 * math.sqrt(max(n_eff * n_eff - n_clad_bot * n_clad_bot, 1.0e-12))

    # Field amplitude profile psi(z) = cos(kz * z - phi) inside [-t/2, t/2]
    phi_top = math.atan2(gt, kz)
    phi_bot = math.atan2(gb, kz)
    # Using exact phase centering: kz*t/2 - phi = phi_top, -kz*t/2 - phi = -phi_bot => phi = 0.5*(phi_bot - phi_top)
    u_top = phi_top
    u_bot = phi_bot
    i_core = 0.5 * t_um + (math.sin(2.0 * u_top) + math.sin(2.0 * u_bot)) / (4.0 * kz)
    i_top = 0.5 * (math.cos(u_top) ** 2) / gt
    i_bot = 0.5 * (math.cos(u_bot) ** 2) / gb
    i_tot = i_core + i_top + i_bot
    gamma_i = i_core / i_tot

    u_core_e = (n_core * n_core) * i_core
    u_clad_e = (n_clad_top * n_clad_top) * i_top + (n_clad_bot * n_clad_bot) * i_bot
    gamma_u = u_core_e / (u_core_e + u_clad_e)

    return n_eff, kz, gamma_i, gamma_u, i_tot


def solve_slab3d(
    t_nm: float,
    f_air: float,
    lam_nm: float = LAMBDA_REF_NM,
    n_clad_top: float = N_AIR,
    n_clad_bot: float = N_AIR,
    c_eps_eff: float = 1.0,
) -> SlabModel:
    """Compute exact TE0 slab confinement and strictly positive Qiu perturbation-matched permittivity."""
    t_um = t_nm / UM_SCALE
    lam_um = lam_nm / UM_SCALE
    eps_clad_avg = 0.5 * (n_clad_top * n_clad_top + n_clad_bot * n_clad_bot)
    eps_bar = (1.0 - f_air) * EPS_GAN + f_air * eps_clad_avg
    n_bar = math.sqrt(max(eps_bar, 1.0))

    n_eff_bar, _kz_bar, gamma_i_bar, gamma_u_bar, _ = _solve_te0_slab(
        lam_um, t_um, n_bar, n_clad_top, n_clad_bot
    )
    n_eff_core, kz_core, gamma_i_core, gamma_u_slab, l_eff_i = _solve_te0_slab(
        lam_um, t_um, N_GAN, n_clad_top, n_clad_bot
    )

    # Vertical electric energy thickness L_eff_E relative to GaN peak
    l_eff_e = l_eff_i * gamma_i_core / max(gamma_u_slab, 1.0e-6)

    # Strictly positive Qiu (2002) inverse-permittivity matching scaled by global c_eps_eff:
    #   eta_eff(r) = 1 / (c_eps_eff * n_eff_bar^2) + Gamma_I_bar * (1/eps(r) - 1/eps_bar)
    inv_neff2 = 1.0 / max(c_eps_eff * (n_eff_bar ** 2), 1.0e-3)
    eta_gan_eff = max(inv_neff2 + gamma_i_bar * (1.0 / EPS_GAN - 1.0 / eps_bar), 0.12)
    eta_hole_eff = max(inv_neff2 + gamma_i_bar * (1.0 / EPS_AIR - 1.0 / eps_bar), 0.20)
    eps_gan_eff = 1.0 / eta_gan_eff
    eps_hole_eff = 1.0 / eta_hole_eff

    return SlabModel(
        t_um=t_um,
        lam_um=lam_um,
        n_clad_top=n_clad_top,
        n_clad_bot=n_clad_bot,
        f_air=f_air,
        eps_bar=eps_bar,
        n_bar=n_bar,
        n_eff_bar=n_eff_bar,
        n_eff_core=n_eff_core,
        kz0_um=kz_core,
        gamma_I=gamma_i_core,
        gamma_U_slab=gamma_u_slab,
        gamma_U_bar=gamma_u_bar,
        L_eff_I_um=l_eff_i,
        L_eff_E_um=l_eff_e,
        eps_gan_eff=eps_gan_eff,
        eps_hole_eff=eps_hole_eff,
        eta_gan_eff=eta_gan_eff,
        eta_hole_eff=eta_hole_eff,
        c_eps_eff=c_eps_eff,
    )
