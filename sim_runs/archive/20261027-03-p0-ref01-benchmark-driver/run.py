#!/usr/bin/env python3
"""P0-3 Benchmark Driver: REF-01 (Nature 2024) vs Lab Baseline & Commensurate Angles.

Compares resonant wavelength (lambda), quality factor (Q), and in-plane (z=0)
mode field distributions across four preset conditions on an identical Meep harness.
Expected cold-cavity range: lambda ~ 1500-1650 nm, Q ~ 1,000-10,000 [E3:未検算].
"""

import os

for _env_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_env_var] = "1"

import argparse
import csv
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import meep as mp
import numpy as np

RESULTS_DIR = Path(__file__).resolve().parent / "results"
RES_HARMINV = 65

# REF-01 (Ouyang et al., Nature 2024) cold-cavity reference values
REF01_WAVELENGTH_NM = 1580.0
REF01_FREQ_UM_INV = 1000.0 / REF01_WAVELENGTH_NM  # ~0.632911 um^-1
REF01_Q = 5700.0

# Benchmark preset definitions (length unit in Meep: 1 um)
BENCHMARK_CASES = {
    "CASE_1_REF01_EXACT": {
        "a": 0.465,
        "n": 3.43,
        "slab_t": 0.200,
        "r_ratio": 85.0 / 465.0,
        "twist_deg": 3.89,
        "gap_nm": 20.0,
        "N_ring": 8,
        "core_r_ratio": 0.55,
        "bowtie_angle": 60.0,
        "desc": "REF-01 Exact As-Etched Cold Cavity (m=8, g=20nm)",
    },
    "CASE_2_LAB_BASELINE": {
        "a": 0.450,
        "n": 3.40,
        "slab_t": 0.225,
        "r_ratio": 0.26,
        "twist_deg": 3.50,
        "gap_nm": 9.0,
        "N_ring": 8,
        "core_r_ratio": 0.55,
        "bowtie_angle": 60.0,
        "desc": "Lab Baseline run_sim.py (theta=3.50deg, g=9nm)",
    },
    "CASE_3_LAB_COMMENSURATE_M8": {
        "a": 0.450,
        "n": 3.40,
        "slab_t": 0.225,
        "r_ratio": 0.26,
        "twist_deg": 3.89,
        "gap_nm": 9.0,
        "N_ring": 8,
        "core_r_ratio": 0.55,
        "bowtie_angle": 60.0,
        "desc": "Lab Geometry with Commensurate Angle m=8 (theta=3.89deg)",
    },
    "CASE_4_LAB_COMMENSURATE_M9": {
        "a": 0.450,
        "n": 3.40,
        "slab_t": 0.225,
        "r_ratio": 0.26,
        "twist_deg": 3.48,
        "gap_nm": 9.0,
        "N_ring": 8,
        "core_r_ratio": 0.55,
        "bowtie_angle": 60.0,
        "desc": "Lab Geometry with Commensurate Angle m=9 (theta=3.48deg)",
    },
}


def log_master(msg: str) -> None:
    if mp.am_master():
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def cleanup_temp_h5() -> None:
    if mp.am_master():
        for folder in ( Path(__file__).resolve().parent, RESULTS_DIR, Path.cwd() ):
            if folder.exists():
                for h5_file in folder.glob("*.h5"):
                    try:
                        h5_file.unlink()
                    except OSError:
                        pass


def build_bowtie_phc_geometry(cfg: dict):
    period = float(cfg["a"])
    n_slab = float(cfg["n"])
    slab_t = float(cfg["slab_t"])
    r_ratio = float(cfg["r_ratio"])
    twist_deg = float(cfg["twist_deg"])
    gap_um = float(cfg["gap_nm"]) * 1e-3
    n_ring = int(cfg["N_ring"])
    core_r_ratio = float(cfg.get("core_r_ratio", 0.55))
    bowtie_angle = float(cfg.get("bowtie_angle", 60.0))

    r = r_ratio * period
    core_r = core_r_ratio * period
    half_gap = gap_um / 2.0
    half_theta = math.radians(twist_deg / 2.0)
    half_apex = math.radians(bowtie_angle / 2.0)

    medium = mp.Medium(epsilon=n_slab**2)
    air = mp.Medium(epsilon=1.0)

    geometry = [
        mp.Block(
            center=mp.Vector3(0, 0, 0),
            size=mp.Vector3(mp.inf, mp.inf, slab_t),
            material=medium,
        )
    ]

    a1 = np.array([period, 0.0])
    a2 = np.array([0.5 * period, (math.sqrt(3.0) / 2.0) * period])
    sub_offset = np.array([0.0, period / math.sqrt(3.0)])

    def rot_vec(vec, rad):
        c, s = math.cos(rad), math.sin(rad)
        return np.array([vec[0] * c - vec[1] * s, vec[0] * s + vec[1] * c])

    for i in range(-n_ring, n_ring + 1):
        for j in range(-n_ring, n_ring + 1):
            base_pos = i * a1 + j * a2
            pos_a = rot_vec(base_pos - 0.5 * sub_offset, -half_theta)
            pos_b = rot_vec(base_pos + 0.5 * sub_offset, +half_theta)
            for p_xy in (pos_a, pos_b):
                dist = math.hypot(float(p_xy[0]), float(p_xy[1]))
                if core_r + r < dist <= n_ring * period:
                    geometry.append(
                        mp.Cylinder(
                            radius=r,
                            height=slab_t,
                            center=mp.Vector3(float(p_xy[0]), float(p_xy[1]), 0.0),
                            material=air,
                        )
                    )

    geometry.append(
        mp.Cylinder(radius=core_r, height=slab_t, center=mp.Vector3(0, 0, 0), material=air)
    )

    x_outer = core_r * 1.1
    y_outer = (x_outer - half_gap) * math.tan(half_apex)
    right_vertices = [
        mp.Vector3(half_gap, 0.0, -slab_t / 2.0),
        mp.Vector3(x_outer, y_outer, -slab_t / 2.0),
        mp.Vector3(x_outer, -y_outer, -slab_t / 2.0),
    ]
    left_vertices = [
        mp.Vector3(-half_gap, 0.0, -slab_t / 2.0),
        mp.Vector3(-x_outer, -y_outer, -slab_t / 2.0),
        mp.Vector3(-x_outer, y_outer, -slab_t / 2.0),
    ]
    geometry.append(mp.Prism(right_vertices, height=slab_t, material=medium))
    geometry.append(mp.Prism(left_vertices, height=slab_t, material=medium))

    pad_xy, pad_z, pml_w = 0.35, 0.55, 0.35
    xy_span = 2.0 * n_ring * period + 2.0 * (pad_xy + pml_w)
    z_span = slab_t + 2.0 * (pad_z + pml_w)
    cell_size = mp.Vector3(xy_span, xy_span, z_span)
    pml_layers = [mp.PML(thickness=pml_w)]
    return geometry, cell_size, pml_layers


def run_harminv_for_case(case_name: str, cfg: dict, res: int, tmax: float) -> dict:
    t0 = time.time()
    a = float(cfg["a"])
    log_master(
        f"=== Starting Harminv: {case_name} (a={a:.3f}um, n={cfg['n']:.2f}, "
        f"t={cfg['slab_t']:.3f}um, theta={cfg['twist_deg']:.2f}deg, g={cfg['gap_nm']:.1f}nm, res={res}) ==="
    )
    geometry, cell_size, pml_layers = build_bowtie_phc_geometry(cfg)
    fcen, df = 0.64, 0.20  # Expected resonant band around 0.55-0.75 um^-1 [E3:未検算]
    pt_center = mp.Vector3(0.0, 0.0, 0.0)
    pt_off = mp.Vector3(0.05 * a, 0.05 * a, 0.0)

    sources = [
        mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Ex, center=pt_center),
        mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Ey, center=pt_center),
        mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Hz, center=pt_off),
    ]
    sim = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources,
        boundary_layers=pml_layers,
        symmetries=[mp.Mirror(mp.Z, phase=1)],
        resolution=res,
        eps_averaging=True,
        subpixel_tol=1e-2,
        subpixel_maxeval=1000,
    )

    h_ex = mp.Harminv(mp.Ex, pt_center, fcen, df)
    h_ey = mp.Harminv(mp.Ey, pt_center, fcen, df)
    h_hz = mp.Harminv(mp.Hz, pt_off, fcen, df)
    sim.run(mp.after_sources(h_ex, h_ey, h_hz), until_after_sources=tmax)

    candidates = []
    for comp_label, h_obj in (("Ex", h_ex), ("Ey", h_ey), ("Hz", h_hz)):
        for m in h_obj.modes:
            freq_val = float(m.freq)
            q_val = float(m.Q)
            amp_val = float(abs(m.amp))
            err_val = float(abs(getattr(m, "err", getattr(m, "error", 0.0))))
            if 0.50 <= freq_val <= 0.78 and q_val > 30.0:
                score = q_val / max(err_val, 1e-9)
                candidates.append((score, q_val, freq_val, amp_val, err_val, comp_label))

    if candidates:
        candidates.sort(key=lambda x: (x[1], x[0]), reverse=True)
        _, best_q, best_f, best_amp, best_err, best_comp = candidates[0]
        wl_nm = 1000.0 / best_f
    else:
        best_f, wl_nm, best_q, best_amp, best_err, best_comp = (
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
            float("nan"),
            "None",
        )

    sim.reset_meep()
    cleanup_temp_h5()
    elapsed = time.time() - t0
    log_master(
        f"=== Finished {case_name} in {elapsed:.1f}s: f={best_f:.5f} um^-1, "
        f"lambda={wl_nm:.2f} nm, Q={best_q:.1f}, |A|={best_amp:.3e}, err={best_err:.2e} ({best_comp}) ==="
    )

    slab_ratio = cfg["slab_t"] / a
    gap_ratio = (cfg["gap_nm"] * 1e-3) / a
    r_nm = cfg["r_ratio"] * a * 1000.0
    diff_wl = wl_nm - REF01_WAVELENGTH_NM if not math.isnan(wl_nm) else float("nan")
    rel_wl_pct = (diff_wl / REF01_WAVELENGTH_NM) * 100.0 if not math.isnan(diff_wl) else float("nan")
    diff_q = best_q - REF01_Q if not math.isnan(best_q) else float("nan")
    rel_q_pct = (diff_q / REF01_Q) * 100.0 if not math.isnan(diff_q) else float("nan")

    return {
        "case_name": case_name,
        "description": cfg["desc"],
        "a_um": a,
        "n_slab": cfg["n"],
        "slab_t_um": cfg["slab_t"],
        "slab_ratio": slab_ratio,
        "r_nm": r_nm,
        "r_ratio": cfg["r_ratio"],
        "twist_deg": cfg["twist_deg"],
        "gap_nm": cfg["gap_nm"],
        "gap_ratio": gap_ratio,
        "N_ring": cfg["N_ring"],
        "res_harminv": res,
        "freq_um_inv": best_f,
        "wavelength_nm": wl_nm,
        "Q": best_q,
        "abs_amp": best_amp,
        "harminv_error": best_err,
        "dom_component": best_comp,
        "diff_wavelength_nm": diff_wl,
        "rel_diff_wavelength_pct": rel_wl_pct,
        "diff_Q": diff_q,
        "rel_diff_Q_pct": rel_q_pct,
        "elapsed_sec": elapsed,
    }


def extract_z0_slice(case_name: str, cfg: dict, res: int, fcen_mode: float, tmax_slice: float) -> dict:
    a = float(cfg["a"])
    fcen = fcen_mode if (not math.isnan(fcen_mode) and 0.45 <= fcen_mode <= 0.85) else 0.635
    df = 0.025
    log_master(f"--- Extracting z=0 2D mode slice for {case_name} at f={fcen:.5f} um^-1 ---")

    geometry, cell_size, pml_layers = build_bowtie_phc_geometry(cfg)
    pt_center = mp.Vector3(0.0, 0.0, 0.0)
    pt_off = mp.Vector3(0.05 * a, 0.05 * a, 0.0)
    sources = [
        mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Ex, center=pt_center),
        mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Ey, center=pt_center),
        mp.Source(mp.GaussianSource(fcen, fwidth=df), component=mp.Hz, center=pt_off),
    ]
    sim = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources,
        boundary_layers=pml_layers,
        symmetries=[mp.Mirror(mp.Z, phase=1)],
        resolution=res,
        eps_averaging=True,
        subpixel_tol=1e-2,
        subpixel_maxeval=1000,
    )
    sim.run(until_after_sources=tmax_slice)

    span_plot = min(6.0 * a, cell_size.x - 1.0)
    slice_vol = mp.Volume(center=mp.Vector3(0, 0, 0), size=mp.Vector3(span_plot, span_plot, 0))
    eps_arr = np.array(sim.get_array(vol=slice_vol, component=mp.Dielectric), dtype=float)
    edens_arr = np.array(sim.get_array(vol=slice_vol, component=mp.D_EnergyDensity), dtype=float)

    nx = min(eps_arr.shape[0], edens_arr.shape[0])
    ny = min(eps_arr.shape[1], edens_arr.shape[1])
    eps_arr = eps_arr[:nx, :ny]
    edens_arr = edens_arr[:nx, :ny] * 2.0  # 2 * (1/2 * eps * |E|^2) = eps * |E|^2

    sim.reset_meep()
    cleanup_temp_h5()
    return {
        "case_name": case_name,
        "span_um": span_plot,
        "eps": eps_arr,
        "eps_E2": edens_arr,
        "fcen": fcen,
    }


def save_summary_csv(results: list, out_csv: Path) -> None:
    if not mp.am_master() or not results:
        return
    fieldnames = list(results[0].keys())
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    log_master(f"Saved summary CSV: {out_csv}")


def plot_benchmark_comparison(results: list, out_png: Path) -> None:
    if not mp.am_master() or not results:
        return
    labels = [r["case_name"].replace("CASE_", "C") for r in results]
    wls = [r["wavelength_nm"] for r in results]
    qs = [r["Q"] for r in results]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    x = np.arange(len(labels))
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"][: len(labels)]

    # (a) Wavelength comparison
    axes[0].bar(x, wls, color=colors, alpha=0.85, edgecolor="black")
    axes[0].axhline(REF01_WAVELENGTH_NM, color="crimson", linestyle="--", lw=1.5, label="REF-01 (1580 nm)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
    axes[0].set_ylabel("Resonant Wavelength (nm)")
    axes[0].set_title("(a) Resonant Wavelength Comparison")
    axes[0].legend(loc="best", fontsize=8)
    axes[0].grid(axis="y", linestyle=":", alpha=0.6)

    # (b) Quality factor Q comparison
    axes[1].bar(x, qs, color=colors, alpha=0.85, edgecolor="black")
    axes[1].axhline(REF01_Q, color="crimson", linestyle="--", lw=1.5, label="REF-01 (Q = 5,700)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
    axes[1].set_ylabel("Quality Factor Q")
    axes[1].set_title("(b) Cold-Cavity Q Comparison")
    axes[1].legend(loc="best", fontsize=8)
    axes[1].grid(axis="y", linestyle=":", alpha=0.6)

    # (c) Scatter in (Wavelength, Q) space
    for idx, r in enumerate(results):
        axes[2].scatter(r["wavelength_nm"], r["Q"], color=colors[idx], s=90, edgecolor="black", label=labels[idx], zorder=4)
    axes[2].scatter(REF01_WAVELENGTH_NM, REF01_Q, color="crimson", marker="*", s=180, label="REF-01 Paper [E1]", zorder=5)
    axes[2].set_xlabel("Resonant Wavelength (nm)")
    axes[2].set_ylabel("Quality Factor Q")
    axes[2].set_title("(c) Wavelength vs Q Benchmark Map")
    axes[2].legend(loc="best", fontsize=8)
    axes[2].grid(True, linestyle=":", alpha=0.6)

    fig.tight_layout()
    fig.savefig(out_png, dpi=180, bbox_inches="tight")
    plt.close(fig)
    log_master(f"Saved benchmark comparison plot: {out_png}")


def plot_mode_slice_comparison(slices: list, results_map: dict, best_q_case: str, out_png: Path) -> None:
    if not mp.am_master() or not slices:
        return
    n_rows = len(slices)
    fig, axes = plt.subplots(n_rows, 2, figsize=(11, 4.4 * n_rows), squeeze=False)

    for row_idx, sdata in enumerate(slices):
        cname = sdata["case_name"]
        half_s = sdata["span_um"] / 2.0
        extent = [-half_s, half_s, -half_s, half_s]
        eps_xy = sdata["eps"].T
        u_xy = sdata["eps_E2"].T
        u_max = float(np.nanmax(u_xy)) if np.nanmax(u_xy) > 0 else 1.0
        u_norm = u_xy / u_max

        rmeta = results_map.get(cname, {})
        wl_val = rmeta.get("wavelength_nm", float("nan"))
        q_val = rmeta.get("Q", float("nan"))
        badge = " [BEST Q]" if cname == best_q_case else ""

        ax_eps = axes[row_idx, 0]
        im0 = ax_eps.imshow(eps_xy, origin="lower", extent=extent, cmap="Greys", interpolation="bilinear")
        ax_eps.set_title(f"{cname}{badge}\nPermittivity eps(x, y) at z=0", fontsize=10)
        ax_eps.set_xlabel("x (um)")
        ax_eps.set_ylabel("y (um)")
        fig.colorbar(im0, ax=ax_eps, fraction=0.046, pad=0.04, label="eps")

        ax_u = axes[row_idx, 1]
        im1 = ax_u.imshow(u_norm, origin="lower", extent=extent, cmap="inferno", vmin=0.0, vmax=1.0, interpolation="bilinear")
        ax_u.contour(eps_xy, levels=[(np.nanmin(eps_xy) + np.nanmax(eps_xy)) * 0.5], extent=extent, colors="cyan", linewidths=0.5, alpha=0.6)
        ax_u.set_title(
            f"{cname}{badge} (lambda={wl_val:.1f}nm, Q={q_val:.0f})\nNormalized eps(x,y)|E(x,y)|^2 at z=0",
            fontsize=10,
        )
        ax_u.set_xlabel("x (um)")
        ax_u.set_ylabel("y (um)")
        fig.colorbar(im1, ax=ax_u, fraction=0.046, pad=0.04, label="Normalized eps|E|^2")

    fig.tight_layout()
    fig.savefig(out_png, dpi=180, bbox_inches="tight")
    plt.close(fig)
    log_master(f"Saved z=0 mode slice comparison plot: {out_png}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark REF-01 vs Lab Baseline Bowtie PhC Cavities")
    parser.add_argument("--res", type=int, default=RES_HARMINV, help="Meep grid resolution (grids/um)")
    parser.add_argument("--tmax", type=float, default=260.0, help="Harminv time after sources")
    parser.add_argument("--tmax-slice", type=float, default=140.0, help="2D slice run time after sources")
    parser.add_argument(
        "--case",
        type=str,
        default="all",
        help="Case name to run ('all' or comma-separated keys from BENCHMARK_CASES)",
    )
    args = parser.parse_args()

    if mp.am_master():
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    if args.case.strip().lower() == "all":
        selected_keys = list(BENCHMARK_CASES.keys())
    else:
        selected_keys = [k.strip() for k in args.case.split(",") if k.strip() in BENCHMARK_CASES]
        if not selected_keys:
            raise ValueError(f"Unknown --case '{args.case}'. Valid keys: {list(BENCHMARK_CASES.keys())}")

    results = []
    results_map = {}
    for ckey in selected_keys:
        res_dict = run_harminv_for_case(ckey, BENCHMARK_CASES[ckey], res=args.res, tmax=args.tmax)
        results.append(res_dict)
        results_map[ckey] = res_dict

    valid_q = [r for r in results if not math.isnan(r["Q"])]
    best_q_case = max(valid_q, key=lambda r: r["Q"])["case_name"] if valid_q else selected_keys[0]

    slice_keys = []
    for candidate_key in ("CASE_1_REF01_EXACT", "CASE_2_LAB_BASELINE", best_q_case):
        if candidate_key in selected_keys and candidate_key not in slice_keys:
            slice_keys.append(candidate_key)
    if not slice_keys:
        slice_keys = [selected_keys[0]]

    slices = []
    for skey in slice_keys:
        fcen_mode = results_map[skey]["freq_um_inv"]
        sdata = extract_z0_slice(skey, BENCHMARK_CASES[skey], res=args.res, fcen_mode=fcen_mode, tmax_slice=args.tmax_slice)
        slices.append(sdata)

    save_summary_csv(results, RESULTS_DIR / "summary.csv")
    plot_benchmark_comparison(results, RESULTS_DIR / "benchmark_comparison.png")
    plot_mode_slice_comparison(slices, results_map, best_q_case, RESULTS_DIR / "mode_slice_comparison.png")
    cleanup_temp_h5()
    log_master("All benchmark tasks completed successfully.")


if __name__ == "__main__":
    main()
