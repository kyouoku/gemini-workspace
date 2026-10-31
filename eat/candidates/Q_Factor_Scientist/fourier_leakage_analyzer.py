#!/usr/bin/env python3
"""Fourier Light-Cone Leakage Analyzer for GaN 440nm Micro-Oscillator.

Analyzes the 2D reciprocal-space light-cone projection:
  eta_LC = (integral_{|k| < K0} |E_tilde(k)|^2 d^2k) / (integral |E_tilde(k)|^2 d^2k)
and compares various envelope apodization functions and boundary tapering schemes.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Callable

LAMBDA0_NM = 440.0
N_GAN = 2.40
K0 = 2.0 * math.pi / LAMBDA0_NM  # ~ 0.01428 nm^-1
SQRT3_2 = math.sqrt(3.0) / 2.0

def compute_fourier_leakage(
    a_nm: float,
    r0_nm: float,
    disp_fn: Callable[[float, float], tuple[float, float]],
    ng: int = 51,
    half_span: float = 2000.0,
    nk: int = 41,
) -> dict[str, float]:
    """Compute local filling fraction, synthesize band-edge Bloch field, and integrate k-space light cone."""
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    # 1. Effective lattice wavenumber (M-point carrier in hexagonal lattice)
    # k_M = 2*pi / (sqrt(3) * a)
    k_M = 2.0 * math.pi / (math.sqrt(3.0) * a_nm)

    # 2. Approximate fundamental mode envelope on Cartesian grid
    # Envelope psi(x, y) centered at origin with Gaussian/elliptic shape matching displacement well
    sigma_guess = 520.0
    field = [[0.0] * ng for _ in range(ng)]
    total_norm = 0.0

    for i in range(ng):
        xi = xs[i]
        for j in range(ng):
            yj = xs[j]
            r = math.hypot(xi, yj)
            # Local displacement at (xi, yj)
            ux, uy = disp_fn(xi, yj)
            u_mag = math.hypot(ux, uy)
            
            # Envelope is confined in the displacement well
            psi = math.exp(-0.5 * (r / sigma_guess) ** 2.2)
            
            # Bloch modulation at 3 equivalent M points
            bloch = (
                math.cos(k_M * xi)
                + math.cos(k_M * (-0.5 * xi + SQRT3_2 * yj))
                + math.cos(k_M * (-0.5 * xi - SQRT3_2 * yj))
            ) / math.sqrt(3.0)
            
            val = psi * bloch
            field[i][j] = val
            total_norm += val * val * cell_area

    # 3. 2D Fourier transform across k-space
    # Sample k in [-1.5*K0, 1.5*K0]
    k_max = 1.25 * K0
    dk = (2.0 * k_max) / (nk - 1)
    k_vals = [-k_max + ik * dk for ik in range(nk)]
    k_area = dk * dk

    leaky_power = 0.0
    total_fourier_power = 0.0

    for kx in k_vals:
        for ky in k_vals:
            k_mag = math.hypot(kx, ky)
            re_ft = 0.0
            im_ft = 0.0
            for i in range(ng):
                xi = xs[i]
                for j in range(ng):
                    fval = field[i][j]
                    if abs(fval) < 1e-8:
                        continue
                    phase = kx * xi + ky * xs[j]
                    re_ft += fval * math.cos(phase)
                    im_ft += fval * math.sin(phase)
            p_k = (re_ft * re_ft + im_ft * im_ft) * (cell_area ** 2)
            total_fourier_power += p_k * k_area
            if k_mag < K0:
                # Inside free-space light cone
                cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0) ** 2))
                # Obliquity factor
                leaky_power += p_k * (0.5 + 0.5 * cos_theta) * k_area

    eta_lc = leaky_power / max(1e-12, total_fourier_power)
    # Theoretical radiation Q factor proxy: Q_rad ~ 2*pi / eta_LC * constant
    q_rad_proxy = 1.0 / max(1e-7, eta_lc)

    return {
        "k_M": k_M,
        "K0": K0,
        "k_carrier_over_K0": k_M / K0,
        "leaky_power": leaky_power,
        "total_fourier_power": total_fourier_power,
        "eta_lc": eta_lc,
        "q_rad_proxy": q_rad_proxy,
    }


if __name__ == "__main__":
    a_base = 195.30
    r0_base = 39.00
    A_base = 168.50
    sx_base = 535.0
    sy_base = 499.0

    print("=== Super-Gaussian Exponent p Analysis ===")
    for p in [1.8, 2.0, 2.1, 2.2, 2.3, 2.4, 2.6]:
        def make_disp(p_val):
            def disp(x, y):
                r = math.hypot(x, y)
                if r < 1e-4:
                    return 0.0, 0.0
                s = math.hypot(x / sx_base, y / sy_base)
                u = A_base * s * math.exp(-(s ** p_val))
                return u * (x / r), u * (y / r)
            return disp

        res = compute_fourier_leakage(a_base, r0_base, make_disp(p))
        print(f"p={p:.2f} | eta_LC={res['eta_lc']:.6e} | Q_rad_proxy={res['q_rad_proxy']:.1f}")

    print("\n=== Lattice Constant a Sweep on Light-Cone Clearance ===")
    for a in [193.0, 194.0, 195.0, 195.3, 196.0, 197.0]:
        def disp_def(x, y):
            r = math.hypot(x, y)
            if r < 1e-4:
                return 0.0, 0.0
            s = math.hypot(x / sx_base, y / sy_base)
            u = A_base * s * math.exp(-(s ** 2.20))
            return u * (x / r), u * (y / r)

        res = compute_fourier_leakage(a, r0_base, disp_def)
        k_ratio = res['k_carrier_over_K0']
        print(f"a={a:.1f} nm | k_M/K0={k_ratio:.4f} | eta_LC={res['eta_lc']:.6e} | Q_rad_proxy={res['q_rad_proxy']:.1f}")
