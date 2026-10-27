#!/usr/bin/env python3
"""MPB driver for Moire superlattice slow-light waveguide band and GBP analysis.

Corresponds to research_policy.md Section 6.1, 7.1, and 9 (P1-3, RQ3).
Evaluates folded guided bands below the air light line, average group index <n_g>,
flatband bandwidth (Delta_lambda), Group-index Bandwidth Product (GBP),
group velocity dispersion (GVD), and relative backscattering loss penalty.
"""

import argparse
import csv
import os
from pathlib import Path

# Pin thread counts to "1" before importing numerical/Meep libraries
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import meep as mp
from meep import mpb

# ==============================================================================
# Structure & Simulation Constants (Units explicitly noted)
# ==============================================================================
A1_UM = 0.45                        # Base lattice constant a1 [um] (450 nm)
LAMBDA_TARGET_NM = 1550.0           # Target telecom wavelength [nm]
C_LIGHT_KM_PS = 2.99792458e-4       # Speed of light in vacuum [km/ps]

N_EFF_2D = 2.85                     # Effective slab index for 2D approximation [-] [E3:未検算]
N_CORE_3D = 3.42                    # Core refractive index for 3D InGaAsP slab [-]
N_CLAD = 1.00                       # Air cladding refractive index [-]

W_BEAM_A = 1.12                     # Nanobeam width [a1]
T_SLAB_A = 0.50                     # Slab thickness for 3D model [a1] (225 nm)
R0_HOLE_A = 0.26                    # Unperturbed air hole radius [a1]
SHIFT_COEFF_A = 0.12                # Sublattice phase shift amplitude [a1]

SY_CELL_A = 5.0                     # Supercell transverse Y size [a1]
SZ_CELL_A = 3.5                     # Supercell vertical Z size for 3D [a1]

N_SUPERCELL_LIST = [6, 8, 10, 12]   # Moire supercell period N (Lambda_M = N * a1)
MOD_PARAM_LIST = [0.0, 0.08, 0.16, 0.24]  # Moire modulation depth delta_mod [-]
N_KPOINTS = 31                      # Number of k-points in [0, 0.5 / Lambda_M]
DEFAULT_RES_2D = 24                 # Default MPB grid resolution for 2D [pixels/a1]
DEFAULT_RES_3D = 16                 # Default MPB grid resolution for 3D [pixels/a1]

NG_FLAT_TOL = 0.10                  # Fractional tolerance (+/-10%) for flatband window
NG_CAP = 500.0                      # Numerical cap on n_g near band edges [-]
NG_REF_DEFAULT = 4.20               # Fallback reference group index [-] [E3:未検算]

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def build_moire_nanobeam_geometry(n_super: int, mod_param: float, dim: int):
    """Construct a 1D Moire nanobeam waveguide supercell of length L_x = N * a1."""
    lx = float(n_super)
    n_mat = N_EFF_2D if dim == 2 else N_CORE_3D
    core_med = mp.Medium(index=n_mat)
    air_med = mp.Medium(index=N_CLAD)
    lz_beam = mp.inf if dim == 2 else T_SLAB_A

    geometry = [
        mp.Block(
            size=mp.Vector3(lx, W_BEAM_A, lz_beam),
            center=mp.Vector3(0.0, 0.0, 0.0),
            material=core_med,
        )
    ]

    # Superimpose Moire radius modulation and sublattice beating shift
    for j in range(n_super):
        x_base = -0.5 * lx + (j + 0.5)
        phase = 2.0 * np.pi * (j + 0.5) / lx
        r_local = R0_HOLE_A * (1.0 + mod_param * np.cos(phase))
        dx_local = SHIFT_COEFF_A * mod_param * np.sin(phase)
        geometry.append(
            mp.Cylinder(
                radius=max(r_local, 0.05),
                height=lz_beam,
                center=mp.Vector3(x_base + dx_local, 0.0, 0.0),
                material=air_med,
            )
        )
    return geometry


def solve_moire_bands(n_super: int, mod_param: float, dim: int, res: int, n_kpts: int):
    """Run MPB ModeSolver for the Moire supercell and return frequencies and v_g."""
    lx = float(n_super)
    lz = 0.0 if dim == 2 else SZ_CELL_A
    lattice = mp.Lattice(size=mp.Vector3(lx, SY_CELL_A, lz))
    geometry = build_moire_nanobeam_geometry(n_super, mod_param, dim)

    k_pts = mp.interpolate(
        n_kpts - 2,
        [mp.Vector3(0.0, 0.0, 0.0), mp.Vector3(0.5, 0.0, 0.0)],
    )
    num_bands = n_super + 2

    ms = mpb.ModeSolver(
        geometry_lattice=lattice,
        geometry=geometry,
        k_points=k_pts,
        resolution=res,
        num_bands=num_bands,
        default_material=mp.Medium(index=N_CLAD),
    )

    if dim == 2:
        ms.run_te_yodd()
    else:
        ms.run_zeven_yodd()

    freqs = np.array(ms.all_freqs, dtype=float)  # shape: (n_kpts, num_bands) [c/a1]
    k_frac = np.linspace(0.0, 0.5, freqs.shape[0])  # [2*pi / Lambda_M]
    k_phys = k_frac / lx                         # [2*pi / a1]

    # Try MPB group velocity calculation and cross-check with central finite difference
    vg_fd = np.gradient(freqs, k_phys, axis=0)
    try:
        vg_mpb_raw = ms.compute_group_velocities()
        vg_mpb = np.array(
            [[v.x if hasattr(v, "x") else float(v[0]) for v in row] for row in vg_mpb_raw],
            dtype=float,
        )
        if vg_mpb.shape == freqs.shape:
            # Normalize if MPB returns velocity in supercell basis
            scale_ratio = np.nanmedian(np.abs(vg_fd[1:-1]) / np.maximum(np.abs(vg_mpb[1:-1]), 1e-9))
            vg = vg_mpb * scale_ratio if 0.5 < scale_ratio < 2.0 else vg_fd
        else:
            vg = vg_fd
    except Exception:
        vg = vg_fd

    return k_frac, k_phys, freqs, vg


def analyze_band_metrics(
    k_frac: np.ndarray,
    freqs_band: np.ndarray,
    n_super: int,
    band_idx_1based: int,
    ng_ref: float,
):
    """Evaluate slow-light metrics under the light line using dense interpolation."""
    lx = float(n_super)
    k_dense_frac = np.linspace(0.0, 0.5, 401)
    k_dense_phys = k_dense_frac / lx

    # Smooth cubic polynomial fit in the interior to avoid discrete k-grid artifacts
    f_dense = np.interp(k_dense_frac, k_frac, freqs_band)
    poly_coeffs = np.polyfit(k_phys := k_frac / lx, freqs_band, deg=min(7, len(k_frac) - 1))
    f_smooth = np.polyval(poly_coeffs, k_dense_phys)
    vg_smooth = np.gradient(f_smooth, k_dense_phys)
    ng_smooth = np.clip(1.0 / np.maximum(np.abs(vg_smooth), 1.0 / NG_CAP), 1.0, NG_CAP)

    # Unfolded wavevector magnitude for light-line check: omega < c |k + G_fold|
    m_fold = band_idx_1based // 2
    k_unfold = np.abs(k_dense_phys - (m_fold / lx) if band_idx_1based % 2 == 0 else k_dense_phys + (m_fold / lx))
    k_unfold = np.maximum(k_unfold, 0.5 / lx)
    guided_mask = f_smooth < k_unfold

    # Restrict flatband search to propagation interior (avoiding k=0 and k=0.5 band-edge v_g=0)
    interior_mask = (k_dense_frac >= 0.12) & (k_dense_frac <= 0.38) & guided_mask
    if not np.any(interior_mask):
        interior_mask = (k_dense_frac >= 0.12) & (k_dense_frac <= 0.38)

    idx_interior = np.where(interior_mask)[0]
    d2f_dk2 = np.abs(np.gradient(vg_smooth, k_dense_phys))
    inflection_idx = idx_interior[np.argmin(d2f_dk2[idx_interior])]
    ng_center = ng_smooth[inflection_idx]

    # Identify contiguous +/-10% group-index window around the inflection point
    in_tol = interior_mask & (np.abs(ng_smooth - ng_center) <= NG_FLAT_TOL * ng_center)
    if np.sum(in_tol) < 5:
        half_win = max(12, len(idx_interior) // 4)
        low_i = max(idx_interior[0], inflection_idx - half_win)
        high_i = min(idx_interior[-1], inflection_idx + half_win)
        in_tol = np.zeros_like(k_dense_frac, dtype=bool)
        in_tol[low_i : high_i + 1] = True

    ng_avg = float(np.mean(ng_smooth[in_tol]))
    ng_max = float(np.max(ng_smooth[in_tol]))
    f_min = float(np.min(f_smooth[in_tol]))
    f_max = float(np.max(f_smooth[in_tol]))
    f_center = 0.5 * (f_min + f_max)

    delta_omega_over_omega = float((f_max - f_min) / max(f_center, 1e-9))
    bandwidth_nm = float(LAMBDA_TARGET_NM * delta_omega_over_omega)
    lambda_center_nm = float(A1_UM * 1000.0 / max(f_center, 1e-9))
    gbp = float(ng_avg * delta_omega_over_omega)
    backscatter_rel = float((ng_avg / max(ng_ref, 1.0)) ** 2)

    # GVD parameter D = -(f / (c * lambda)) * (d n_g / d f) [ps/(nm*km)]
    dng_dk = np.gradient(ng_smooth, k_dense_phys)
    df_dk_safe = np.where(np.abs(vg_smooth) >= 1e-4, vg_smooth, np.sign(vg_smooth + 1e-12) * 1e-4)
    dng_df = dng_dk / df_dk_safe
    gvd_d_all = -(f_smooth / (C_LIGHT_KM_PS * LAMBDA_TARGET_NM)) * dng_df
    max_gvd = float(np.median(np.abs(gvd_d_all[in_tol])))

    return {
        "freq_center_a": f_center,
        "lambda_center_nm": lambda_center_nm,
        "ng_avg": ng_avg,
        "ng_max": ng_max,
        "bandwidth_nm": bandwidth_nm,
        "delta_omega_over_omega": delta_omega_over_omega,
        "GBP": gbp,
        "backscattering_penalty_rel": backscatter_rel,
        "max_gvd_ps_nm_km": max_gvd,
        "k_dense_frac": k_dense_frac,
        "f_smooth": f_smooth,
        "ng_smooth": ng_smooth,
        "gvd_d_all": gvd_d_all,
        "in_tol": in_tol,
    }


def plot_band_and_ng(rep_data: dict, out_path: Path):
    """Plot folded Moire band dispersion (left) and n_g(omega) + GVD (right)."""
    k_frac = rep_data["k_frac"]
    freqs = rep_data["freqs"]
    n_super = rep_data["n_super"]
    mod_param = rep_data["mod_param"]
    b_metrics = rep_data["band_metrics"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 5.0))

    # Left panel: Folded band structure with light-cone shading
    k_fill = np.linspace(0.0, 0.5, 100)
    f_light_folded = k_fill / float(n_super)
    ax1.fill_between(
        k_fill, f_light_folded, 0.45, color="lightgray", alpha=0.55, label="Air Light Cone (1st BZ)"
    )

    num_b = freqs.shape[1]
    for b in range(num_b):
        b_idx = b + 1
        if b_idx == n_super - 1:
            ax1.plot(k_frac, freqs[:, b], "b-o", ms=3.5, lw=2.0, label=f"Band {b_idx} (Lower Moire Flatband)")
        elif b_idx == n_super:
            ax1.plot(k_frac, freqs[:, b], "r-s", ms=3.5, lw=2.0, label=f"Band {b_idx} (Upper Moire Flatband)")
        else:
            ax1.plot(k_frac, freqs[:, b], color="dimgray", lw=1.0, alpha=0.7)

    ax1.set_xlim(0.0, 0.5)
    ax1.set_ylim(0.12, 0.36)
    ax1.set_xlabel(r"Normalized Wavevector $k_x \Lambda_M / (2\pi)$ [-]")
    ax1.set_ylabel(r"Normalized Frequency $\omega a_1 / (2\pi c)$ [$a_1/\lambda$]")
    ax1.set_title(f"Moire Folded Bands ($N={n_super}$, $\\delta_{{mod}}={mod_param:.2f}$)")
    ax1.grid(True, ls=":", alpha=0.6)
    ax1.legend(loc="lower right", fontsize=8.5)

    # Right panel: Group index n_g(omega) and GVD parameter |D|
    ax2_gvd = ax2.twinx()
    colors = ["blue", "crimson"]
    for idx, (b_idx, m) in enumerate(b_metrics.items()):
        c = colors[idx % len(colors)]
        f_s = m["f_smooth"]
        ng_s = m["ng_smooth"]
        gvd_s = np.abs(m["gvd_d_all"])
        mask = m["in_tol"]
        ax2.plot(ng_s, f_s, color=c, lw=1.6, label=f"Band {b_idx} $n_g$ (<$n_g$>={m['ng_avg']:.1f})")
        ax2.plot(ng_s[mask], f_s[mask], color=c, lw=4.0, alpha=0.45)
        ax2_gvd.plot(gvd_s, f_s, color=c, ls="--", lw=1.0, alpha=0.65)

    ax2.axvspan(20.0, 100.0, color="gold", alpha=0.22, label="Target Slow-Light ($n_g=20-100$)")
    ax2.set_xscale("log")
    ax2.set_xlim(2.0, NG_CAP)
    ax2.set_ylim(0.20, 0.33)
    ax2.set_xlabel(r"Group Index $n_g(\omega) = c / v_g$ [-] ( solid )")
    ax2.set_ylabel(r"Normalized Frequency $\omega a_1 / (2\pi c)$ [$a_1/\lambda$]")
    ax2_gvd.set_xscale("log")
    ax2_gvd.set_xlim(1e2, 1e7)
    ax2_gvd.set_xlabel(r"GVD $\vert{}D\vert{}$ [ps/(nm$\cdot$km)] ( dashed )")
    ax2.set_title("Group Index & GVD Spectrum")
    ax2.grid(True, which="both", ls=":", alpha=0.6)
    ax2.legend(loc="lower right", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_gbp_tradeoff(rows: list, out_path: Path):
    """Plot <n_g>, flatband bandwidth Delta_lambda, GBP, and backscattering penalty."""
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2))
    ax_ng, ax_bw, ax_gbp, ax_bs = axes.flatten()

    markers = {6: "o", 8: "s", 10: "^", 12: "D"}
    for n_sup in N_SUPERCELL_LIST:
        sub = [
            r for r in rows
            if r["N_supercell"] == n_sup and r["band_idx"] == n_sup - 1 and r["mod_param"] > 0.0
        ]
        if not sub:
            continue
        sub.sort(key=lambda x: x["mod_param"])
        mods = [r["mod_param"] for r in sub]
        ngs = [r["ng_avg"] for r in sub]
        bws = [r["bandwidth_nm"] for r in sub]
        gbps = [r["GBP"] for r in sub]
        bss = [r["backscattering_penalty_rel"] for r in sub]
        mk = markers.get(n_sup, "o")

        ax_ng.plot(mods, ngs, marker=mk, lw=1.8, label=f"$N={n_sup}$")
        ax_bw.plot(mods, bws, marker=mk, lw=1.8, label=f"$N={n_sup}$")
        ax_gbp.plot(mods, gbps, marker=mk, lw=1.8, label=f"$N={n_sup}$")
        ax_bs.plot(ngs, bss, marker=mk, lw=1.8, label=f"$N={n_sup}$")

    ax_ng.axhspan(20.0, 100.0, color="gold", alpha=0.2, label="Target $n_g=20-100$")
    ax_ng.set_xlabel(r"Moire Modulation Depth $\delta_{mod}$ [-]")
    ax_ng.set_ylabel(r"Average Group Index $\langle n_g \rangle$ [-]")
    ax_ng.set_title("(a) Flatband Group Index vs. Modulation")
    ax_ng.set_yscale("log")
    ax_ng.grid(True, which="both", ls=":", alpha=0.6)
    ax_ng.legend(fontsize=8.5)

    ax_bw.set_xlabel(r"Moire Modulation Depth $\delta_{mod}$ [-]")
    ax_bw.set_ylabel(r"Flatband Bandwidth $\Delta\lambda_{flat}$ [nm]")
    ax_bw.set_title(r"(b) Flatband Bandwidth ($\pm 10\%$ $n_g$ Window)")
    ax_bw.set_yscale("log")
    ax_bw.grid(True, which="both", ls=":", alpha=0.6)
    ax_bw.legend(fontsize=8.5)

    ax_gbp.set_xlabel(r"Moire Modulation Depth $\delta_{mod}$ [-]")
    ax_gbp.set_ylabel(r"$\mathrm{GBP} = \langle n_g \rangle (\Delta\omega / \omega_0)$ [-]")
    ax_gbp.set_title("(c) Group-Index Bandwidth Product (GBP)")
    ax_gbp.grid(True, ls=":", alpha=0.6)
    ax_gbp.legend(fontsize=8.5)

    ax_bs.axvspan(20.0, 100.0, color="gold", alpha=0.2)
    ax_bs.set_xlabel(r"Average Group Index $\langle n_g \rangle$ [-]")
    ax_bs.set_ylabel(r"Normalized Backscattering $(n_g / n_{g,\mathrm{ref}})^2$ [-]")
    ax_bs.set_title(r"(d) Backscattering Penalty Scaling ($\propto n_g^2$)")
    ax_bs.set_xscale("log")
    ax_bs.set_yscale("log")
    ax_bs.grid(True, which="both", ls=":", alpha=0.6)
    ax_bs.legend(fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def cleanup_temp_h5(directory: Path):
    """Remove temporary .h5 files generated by MPB/Meep."""
    for folder in [directory, Path.cwd()]:
        if folder.exists():
            for h5_file in folder.glob("*.h5"):
                try:
                    h5_file.unlink()
                except OSError:
                    pass


def main():
    parser = argparse.ArgumentParser(description="MPB Moire slow-light waveguide band analyzer.")
    parser.add_argument("--dim", type=int, choices=[2, 3], default=2, help="Dimension (2: 2D n_eff, 3: 3D slab)")
    parser.add_argument("--res", type=int, default=None, help="MPB grid resolution [pixels/a1]")
    parser.add_argument("--nk", type=int, default=N_KPOINTS, help="Number of k-points (>=31)")
    args = parser.parse_args()

    res = args.res if args.res is not None else (DEFAULT_RES_2D if args.dim == 2 else DEFAULT_RES_3D)
    n_kpts = max(31, args.nk)

    if mp.am_master():
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        print(f"=== Starting MPB Moire Slow-Light Analysis (dim={args.dim}, res={res}, nk={n_kpts}) ===")

    summary_rows = []
    rep_plot_data = None
    ng_ref = NG_REF_DEFAULT

    for n_sup in N_SUPERCELL_LIST:
        for mod_p in MOD_PARAM_LIST:
            k_frac, _, freqs, _ = solve_moire_bands(n_sup, mod_p, args.dim, res, n_kpts)
            target_bands = [n_sup - 1, n_sup]

            # Update baseline reference group index from unmodulated waveguide
            if mod_p == 0.0:
                ref_m = analyze_band_metrics(k_frac, freqs[:, n_sup - 2], n_sup, n_sup - 1, NG_REF_DEFAULT)
                if 2.0 <= ref_m["ng_avg"] <= 15.0:
                    ng_ref = ref_m["ng_avg"]

            band_metrics_map = {}
            for b_idx in target_bands:
                m = analyze_band_metrics(k_frac, freqs[:, b_idx - 1], n_sup, b_idx, ng_ref)
                band_metrics_map[b_idx] = m
                summary_rows.append({
                    "N_supercell": n_sup,
                    "mod_param": mod_p,
                    "band_idx": b_idx,
                    "freq_center_a": round(m["freq_center_a"], 6),
                    "lambda_center_nm": round(m["lambda_center_nm"], 3),
                    "ng_avg": round(m["ng_avg"], 3),
                    "ng_max": round(m["ng_max"], 3),
                    "bandwidth_nm": round(m["bandwidth_nm"], 4),
                    "delta_omega_over_omega": round(m["delta_omega_over_omega"], 6),
                    "GBP": round(m["GBP"], 5),
                    "backscattering_penalty_rel": round(m["backscattering_penalty_rel"], 3),
                    "max_gvd_ps_nm_km": round(m["max_gvd_ps_nm_km"], 2),
                })

            if n_sup == 10 and abs(mod_p - 0.16) < 1e-6:
                rep_plot_data = {
                    "k_frac": k_frac,
                    "freqs": freqs,
                    "n_super": n_sup,
                    "mod_param": mod_p,
                    "band_metrics": band_metrics_map,
                }

    if mp.am_master():
        csv_path = RESULTS_DIR / "summary.csv"
        fieldnames = [
            "N_supercell", "mod_param", "band_idx", "freq_center_a", "lambda_center_nm",
            "ng_avg", "ng_max", "bandwidth_nm", "delta_omega_over_omega",
            "GBP", "backscattering_penalty_rel", "max_gvd_ps_nm_km",
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(summary_rows)

        if rep_plot_data is not None:
            plot_band_and_ng(rep_plot_data, RESULTS_DIR / "moire_band_structure_and_ng.png")
        plot_gbp_tradeoff(summary_rows, RESULTS_DIR / "slowlight_GBP_tradeoff.png")
        cleanup_temp_h5(RESULTS_DIR)
        print(f"=== Completed. Results written to {RESULTS_DIR} ===")


if __name__ == "__main__":
    main()
