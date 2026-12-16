"""Exact 3D TE0 Slab Waveguide Dispersion & Perturbation-Matched Material (`FR-PHYS-02`, `FR-PHYS-07`, rev4).

Zero free empirical fits beyond optional single global effective-permittivity calibration `c_eps_eff`.
Supports Regime A (air-bridge & finite sacrificial gap `Sac_t` over GaN substrate) and
Regime B (SiO2 n=1.46 / Sapphire n=1.78 bottom cladding), plus topology-aware air-fill estimation.
"""
from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.optimize import brentq

N_GAN = 2.40
EPS_GAN = N_GAN ** 2
N_AIR = 1.00
EPS_AIR = 1.00
N_SIO2 = 1.46
N_SAPPHIRE = 1.78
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
    sac_t_nm: float | None = None
    q_sub_est: float = 1.0e9


def resolve_regime(
    regime: str | None = None,
    *,
    n_clad_top: float | None = None,
    n_clad_bot: float | None = None,
    sac_t_nm: float | None = None,
) -> tuple[str, float, float, float | None]:
    """Resolve physical cladding regime (`A_airbridge`, `A_sac350`, `B_sio2`, `B_sapphire`)."""
    reg = (regime or os.environ.get("EAT_REGIME", "A_airbridge")).strip()
    reg_lo = reg.lower()
    nt = N_AIR
    nb = N_AIR
    st: float | None = None

    if reg_lo in ("b_sio2", "sio2"):
        reg = "B_sio2"
        nb = N_SIO2
    elif reg_lo in ("b_sapphire", "sapphire"):
        reg = "B_sapphire"
        nb = N_SAPPHIRE
    else:
        m = re.search(r"sac[_-]?(\d+(?:\.\d+)?)", reg_lo)
        if m:
            st = float(m.group(1))
            reg = f"A_sac{int(round(st))}"
        else:
            reg = "A_airbridge"

    if n_clad_top is not None:
        nt = float(n_clad_top)
    if n_clad_bot is not None:
        nb = float(n_clad_bot)
    if sac_t_nm is not None:
        st = float(sac_t_nm)
    return reg, nt, nb, st


def estimate_pitch_and_fill(
    holes_nm: np.ndarray,
    r0_nm: float,
    outer_boundary: dict[str, Any] | None = None,
) -> tuple[float, float]:
    """Geometry-intrinsic estimate of median pitch & PC air filling fraction."""
    if len(holes_nm) < 4:
        return 195.0, 0.14
    diff = holes_nm[:, None, :] - holes_nm[None, :, :]
    d2 = np.sum(diff * diff, axis=-1)
    np.fill_diagonal(d2, 1.0e18)
    nn_dist = np.sqrt(np.min(d2, axis=1))
    a_est = float(np.median(nn_dist))

    shape = (outer_boundary or {}).get("slab_shape", "infinite_slab")
    if shape == "disk":
        r_disk = max(float(outer_boundary["outer_radius_nm"]), 1.0)
        area = math.pi * (r_disk ** 2)
        f_air = min(max((len(holes_nm) * math.pi * (r0_nm ** 2)) / area, 0.01), 0.70)
        return a_est, f_air
    if shape == "nanobeam":
        area = max(float(outer_boundary["beam_length_nm"]) * float(outer_boundary["beam_width_nm"]), 1.0)
        f_air = min(max((len(holes_nm) * math.pi * (r0_nm ** 2)) / area, 0.01), 0.70)
        return a_est, f_air

    f_air = min(max(2.0 * math.pi * (r0_nm ** 2) / (math.sqrt(3.0) * (a_est ** 2)), 0.01), 0.70)
    return a_est, f_air


def _solve_te0_slab(
    lam_um: float,
    t_um: float,
    n_core: float,
    n_clad_top: float = N_AIR,
    n_clad_bot: float = N_AIR,
) -> tuple[float, float, float, float, float, float, float]:
    """Pole-free exact symmetric/asymmetric 3-layer TE0 eigenvalue solver.

    Returns: (n_eff, kz, gamma_I, gamma_U, L_eff_I_um, g_bot, u_bot)
    """
    k0 = 2.0 * math.pi / lam_um
    n_max_clad = max(n_clad_top, n_clad_bot)
    if n_core <= n_max_clad + 1.0e-5:
        return n_core, 0.1 / t_um, 0.5, 0.5, t_um, 0.1 / t_um, 0.5

    def _disp(neff: float) -> float:
        kz = k0 * math.sqrt(max(n_core * n_core - neff * neff, 1.0e-12))
        gt = k0 * math.sqrt(max(neff * neff - n_clad_top * n_clad_top, 0.0))
        gb = k0 * math.sqrt(max(neff * neff - n_clad_bot * n_clad_bot, 0.0))
        return kz * t_um - (math.atan2(gt, kz) + math.atan2(gb, kz))

    lo = n_max_clad + 1.0e-8
    hi = n_core - 1.0e-8
    if _disp(lo) * _disp(hi) > 0.0:
        n_eff = lo
    else:
        n_eff = float(brentq(_disp, lo, hi, xtol=1.0e-11))

    kz = k0 * math.sqrt(max(n_core * n_core - n_eff * n_eff, 1.0e-12))
    gt = k0 * math.sqrt(max(n_eff * n_eff - n_clad_top * n_clad_top, 1.0e-12))
    gb = k0 * math.sqrt(max(n_eff * n_eff - n_clad_bot * n_clad_bot, 1.0e-12))

    phi_top = math.atan2(gt, kz)
    phi_bot = math.atan2(gb, kz)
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

    return n_eff, kz, gamma_i, gamma_u, i_tot, gb, u_bot


def solve_slab3d(
    t_nm: float,
    f_air: float,
    lam_nm: float = LAMBDA_REF_NM,
    n_clad_top: float = N_AIR,
    n_clad_bot: float = N_AIR,
    c_eps_eff: float = 1.0,
    sac_t_nm: float | None = None,
) -> SlabModel:
    """Compute exact TE0 slab confinement, perturbation-matched permittivity, and optional Sac_t leakage."""
    t_um = t_nm / UM_SCALE
    lam_um = lam_nm / UM_SCALE
    k0 = 2.0 * math.pi / lam_um
    eps_clad_avg = 0.5 * (n_clad_top * n_clad_top + n_clad_bot * n_clad_bot)
    eps_bar = (1.0 - f_air) * EPS_GAN + f_air * eps_clad_avg
    n_bar = math.sqrt(max(eps_bar, 1.0))

    n_eff_bar, _kz_bar, gamma_i_bar, gamma_u_bar, l_eff_bar, gb_bar, ub_bar = _solve_te0_slab(
        lam_um, t_um, n_bar, n_clad_top, n_clad_bot
    )
    n_eff_core, kz_core, gamma_i_core, gamma_u_slab, l_eff_i, _gb_core, _ub_core = _solve_te0_slab(
        lam_um, t_um, N_GAN, n_clad_top, n_clad_bot
    )

    l_eff_e = l_eff_i * gamma_i_core / max(gamma_u_slab, 1.0e-6)

    # Evanescent tunneling loss Q_sub into lower GaN substrate across sacrificial air gap Sac_t
    q_sub_est = 1.0e9
    if sac_t_nm is not None and sac_t_nm > 0.0 and n_clad_bot < N_GAN - 0.1:
        sac_um = sac_t_nm / UM_SCALE
        kz_sub = k0 * math.sqrt(max(EPS_GAN - n_eff_bar * n_eff_bar, 1.0e-6))
        # WKB evanescent coupling power rate into high-index GaN substrate
        t_tunnel = (4.0 * gb_bar * kz_sub / max(gb_bar * gb_bar + kz_sub * kz_sub, 1.0e-12)) * math.exp(
            -min(80.0, 2.0 * gb_bar * sac_um)
        )
        # Flux / stored-energy rate: (c / 2) * |psi(t/2)|^2 * (kz_sub / k0) * t_tunnel / (k0 * L_eff)
        decay_rate_over_k0 = (0.5 * (math.cos(ub_bar) ** 2) * (kz_sub / k0) * t_tunnel) / max(k0 * l_eff_bar, 1.0e-6)
        q_sub_est = min(1.0e9, 0.5 / max(decay_rate_over_k0, 1.0e-12))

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
        sac_t_nm=sac_t_nm,
        q_sub_est=q_sub_est,
    )
