#!/usr/bin/env python3
"""
P0-1: ボウタイ中心ギャップ局所高解像度収束テスト (research_policy.md §4.2, §7.2-3, §7.2-4)
Meep 長さ単位: 1.0 [um]
"""
import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_var] = "1"

import csv
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import meep as mp
import numpy as np

# ==============================================================================
# 物理・数値パラメータ定数定義 (単位系: Meep base unit = 1.0 [um])
# ==============================================================================
SIM_DIM_MODE = "2D_TE"          # "2D_TE" (高速高解像度スイープ) または "3D_LOCAL" (縮小3Dセル)
A_PERIOD = 0.45                 # 格子周期 a [um] (450 [nm])
N_SLAB = 3.40                   # スラブ屈折率 [-] (InGaAsP 等)
SLAB_RATIO = 0.50               # スラブ厚比 t / a [-] -> t = 0.225 [um]
R_RATIO = 0.26                  # 空気孔半径比 r / a [-]
CORE_R_RATIO = 0.55             # 中心欠陥円柱半径比 core_r / a [-]
TWIST_DEG = 3.50                # モアレツイスト角 [deg]
BOWTIE_ANGLE_DEG = 60.0         # ボウタイ頂角 [deg]
N_RING = 3                      # 局所モデルで配置する周囲格子リング数 [-]

GAP_NM_LIST = [9.0, 4.5]        # ボウタイ中心ギャップ g [nm] (gap_ratio = 0.02, 0.01)
RES_LIST = [80, 120, 160, 200, 250]  # 解像度 [grid/um] (dx = 12.5, 8.33, 6.25, 5.0, 4.0 [nm])
EPS_AVG_LIST = [True, False]    # サブピクセル誘電率平均化の有無

PML_W_UM = 0.35                 # PML層厚 [um]
PAD_XY_UM = 0.30                # XY方向パディング距離 [um]
PAD_Z_UM = 0.45                 # Z方向パディング距離 [um] (3D_LOCAL時のみ使用)
EVAL_SPAN_XY_UM = 0.80          # モード体積積分領域のXY幅 [um]

FCEN_UM_INV = 0.65              # 励起中心周波数 [1/um] (波長 ~1.54 [um]) [E3:未検算]
DF_UM_INV = 0.25                # 励起周波数帯域幅 [1/um]
RUN_AFTER_SRC_T = 100.0         # 波源終了後の発展時間 [um/c]

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def calc_analytical_l(bowtie_angle_deg: float, n_core: float, n_clad: float = 1.0) -> float:
    """くさび頂角と屈折率比から理論特異性指数 l を二分法で算出 (research_policy.md §3.2)"""
    theta = math.radians(bowtie_angle_deg)
    rhs = (n_clad / n_core) ** 2
    low, high = 1e-6, 0.999999
    for _ in range(60):
        mid = 0.5 * (low + high)
        lhs = math.tan((1.0 - mid) * (math.pi - theta) / 2.0) * math.tan((1.0 - mid) * theta / 2.0)
        if lhs > rhs:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def build_local_bowtie_geometry(
    period: float,
    n_slab: float,
    r_ratio: float,
    slab_ratio: float,
    n_ring: int,
    twist_deg: float,
    core_r_ratio: float,
    gap_nm: float,
    bowtie_angle_deg: float,
    sim_dim_mode: str,
):
    """simulation/my_geometry.py の singular_bowtie_phc と同一の幾何定義で局所構造を生成"""
    r = r_ratio * period
    slab_t = round(slab_ratio * period, 3) if sim_dim_mode == "3D_LOCAL" else mp.inf
    z_bottom = -slab_t / 2.0 if sim_dim_mode == "3D_LOCAL" else -0.5
    prism_h = slab_t if sim_dim_mode == "3D_LOCAL" else mp.inf

    core_r = core_r_ratio * period
    gap_um = gap_nm * 1e-3
    half_gap = gap_um / 2.0
    half_theta = math.radians(twist_deg / 2.0)
    half_apex = math.radians(bowtie_angle_deg / 2.0)

    medium = mp.Medium(epsilon=n_slab ** 2)
    air = mp.Medium(epsilon=1.0)

    geometry = [
        mp.Block(center=mp.Vector3(0, 0, 0), size=mp.Vector3(mp.inf, mp.inf, slab_t), material=medium)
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
                dist = math.hypot(p_xy[0], p_xy[1])
                if core_r + r < dist <= n_ring * period:
                    geometry.append(
                        mp.Cylinder(
                            radius=r,
                            height=slab_t,
                            center=mp.Vector3(float(p_xy[0]), float(p_xy[1]), 0),
                            material=air,
                        )
                    )

    geometry.append(mp.Cylinder(radius=core_r, height=slab_t, center=mp.Vector3(0, 0, 0), material=air))

    x_outer = core_r * 1.1
    y_outer = (x_outer - half_gap) * math.tan(half_apex)

    right_vertices = [
        mp.Vector3(half_gap, 0.0, z_bottom),
        mp.Vector3(x_outer, y_outer, z_bottom),
        mp.Vector3(x_outer, -y_outer, z_bottom),
    ]
    left_vertices = [
        mp.Vector3(-half_gap, 0.0, z_bottom),
        mp.Vector3(-x_outer, -y_outer, z_bottom),
        mp.Vector3(-x_outer, y_outer, z_bottom),
    ]
    geometry.append(mp.Prism(right_vertices, height=prism_h, material=medium))
    geometry.append(mp.Prism(left_vertices, height=prism_h, material=medium))

    return geometry, slab_t


def evaluate_mode_volume(sim: mp.Simulation, eval_span_xy: float, gap_nm: float, res: int, freq_um_inv: float):
    """
    中心領域の誘電率と電界を取得し、固定点評価 Vm_center_lambda3 と最大値評価 Vm_max_lambda3、
    および実効特異性指数 l_eff を算出する (research_policy.md §7.2-4)
    """
    vol_2d = mp.Volume(center=mp.Vector3(0, 0, 0), size=mp.Vector3(eval_span_xy, eval_span_xy, 0))
    eps_arr = np.real(sim.get_array(vol=vol_2d, component=mp.Dielectric))
    ex_arr = sim.get_array(vol=vol_2d, component=mp.Ex)
    ey_arr = sim.get_array(vol=vol_2d, component=mp.Ey)
    nx = min(eps_arr.shape[0], ex_arr.shape[0], ey_arr.shape[0])
    ny = min(eps_arr.shape[1], ex_arr.shape[1], ey_arr.shape[1])
    eps_arr, ex_arr, ey_arr = eps_arr[:nx, :ny], ex_arr[:nx, :ny], ey_arr[:nx, :ny]

    e_sq = np.abs(ex_arr) ** 2 + np.abs(ey_arr) ** 2
    e_abs = np.sqrt(e_sq)
    u_e = eps_arr * e_sq

    nx, ny = u_e.shape
    x_coords = np.linspace(-eval_span_xy / 2.0, eval_span_xy / 2.0, nx)
    y_coords = np.linspace(-eval_span_xy / 2.0, eval_span_xy / 2.0, ny)
    dx = x_coords[1] - x_coords[0] if nx > 1 else 1.0 / res
    dy = y_coords[1] - y_coords[0] if ny > 1 else 1.0 / res

    ix0 = int(np.argmin(np.abs(x_coords)))
    iy0 = int(np.argmin(np.abs(y_coords)))

    e_center_abs = float(e_abs[ix0, iy0])
    ue_center = float(u_e[ix0, iy0])

    flat_idx = int(np.argmax(u_e))
    ix_max, iy_max = np.unravel_index(flat_idx, u_e.shape)
    ue_max = float(u_e[ix_max, iy_max])
    e_max_abs = float(np.max(e_abs))
    x_max_um = float(x_coords[ix_max])
    y_max_um = float(y_coords[iy_max])

    eff_thickness_um = round(SLAB_RATIO * A_PERIOD, 3)
    total_energy_um3 = float(np.sum(u_e)) * dx * dy * eff_thickness_um

    wavelength_um = 1.0 / freq_um_inv if freq_um_inv > 0 else (1.0 / FCEN_UM_INV)
    lambda_cubed = (wavelength_um) ** 3

    vm_center_lambda3 = (total_energy_um3 / max(ue_center, 1e-30)) / lambda_cubed
    vm_max_lambda3 = (total_energy_um3 / max(ue_max, 1e-30)) / lambda_cubed

    # y軸上 (x=0, y > half_gap) の電界減衰から実効特異性指数 l_eff を両対数フィッティング
    half_gap_um = 0.5 * gap_nm * 1e-3
    r_fit_min = max(half_gap_um + 1.2 / res, 0.008)
    r_fit_max = 0.090
    y_pos_mask = (y_coords >= r_fit_min) & (y_coords <= r_fit_max)
    if np.count_nonzero(y_pos_mask) >= 3:
        r_vals = y_coords[y_pos_mask]
        e_vals = e_abs[ix0, y_pos_mask]
        valid = e_vals > 1e-15
        if np.count_nonzero(valid) >= 3:
            slope, _ = np.polyfit(np.log(r_vals[valid]), np.log(e_vals[valid]), 1)
            l_eff_est = float(-slope)
        else:
            l_eff_est = float("nan")
    else:
        l_eff_est = float("nan")

    profile_data = {
        "x_nm": x_coords * 1e3,
        "y_nm": y_coords * 1e3,
        "eps": eps_arr,
        "u_e": u_e,
        "ex_sq_x": np.abs(ex_arr[:, iy0]) ** 2,
        "ey_sq_y": np.abs(ey_arr[ix0, :]) ** 2,
        "e_sq_x": e_sq[:, iy0],
        "e_sq_y": e_sq[ix0, :],
        "x_max_nm": x_max_um * 1e3,
        "y_max_nm": y_max_um * 1e3,
    }

    metrics = {
        "E_center_abs": e_center_abs,
        "E_max_abs": e_max_abs,
        "Vm_center_lambda3": vm_center_lambda3,
        "Vm_max_lambda3": vm_max_lambda3,
        "l_eff_est": l_eff_est,
    }
    return metrics, profile_data


def run_single_case(gap_nm: float, res: int, eps_averaging: bool):
    """単一条件 (gap_nm, res, eps_averaging) のFDTD計算とモード体積評価を実行"""
    t0 = time.time()
    geometry, slab_t = build_local_bowtie_geometry(
        period=A_PERIOD,
        n_slab=N_SLAB,
        r_ratio=R_RATIO,
        slab_ratio=SLAB_RATIO,
        n_ring=N_RING,
        twist_deg=TWIST_DEG,
        core_r_ratio=CORE_R_RATIO,
        gap_nm=gap_nm,
        bowtie_angle_deg=BOWTIE_ANGLE_DEG,
        sim_dim_mode=SIM_DIM_MODE,
    )

    xy_span = 2.0 * N_RING * A_PERIOD + 2.0 * PAD_XY_UM + 2.0 * PML_W_UM
    if SIM_DIM_MODE == "3D_LOCAL":
        z_span = slab_t + 2.0 * PAD_Z_UM + 2.0 * PML_W_UM
        cell_size = mp.Vector3(xy_span, xy_span, z_span)
        symmetries = [mp.Mirror(mp.Z, phase=1)]
    else:
        cell_size = mp.Vector3(xy_span, xy_span, 0)
        symmetries = []

    sources = [
        mp.Source(
            mp.GaussianSource(FCEN_UM_INV, fwidth=DF_UM_INV),
            component=mp.Ex,
            center=mp.Vector3(0.0, 0.0, 0.0),
        ),
        mp.Source(
            mp.GaussianSource(FCEN_UM_INV, fwidth=DF_UM_INV),
            component=mp.Hz,
            center=mp.Vector3(0.04, 0.03, 0.0),
        ),
    ]

    sim = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources,
        boundary_layers=[mp.PML(PML_W_UM)],
        resolution=res,
        symmetries=symmetries,
        eps_averaging=eps_averaging,
        subpixel_tol=1e-2,
        subpixel_maxeval=1000,
    )

    harminv_monitor = mp.Harminv(mp.Ex, mp.Vector3(0.0, 0.0, 0.0), FCEN_UM_INV, DF_UM_INV)
    sim.run(mp.after_sources(harminv_monitor), until_after_sources=RUN_AFTER_SRC_T)

    modes = harminv_monitor.modes
    if len(modes) > 0:
        best_mode = max(modes, key=lambda m: abs(m.Q))
        freq_val = float(best_mode.freq)
        q_val = float(abs(best_mode.Q))
        err_val = float(abs(getattr(best_mode, "err", getattr(best_mode, "error", 0.0))))
    else:
        freq_val = FCEN_UM_INV
        q_val = float("nan")
        err_val = float("nan")

    metrics, profile_data = evaluate_mode_volume(sim, EVAL_SPAN_XY_UM, gap_nm, res, freq_val)
    runtime_sec = time.time() - t0
    grid_dx_nm = 1000.0 / res

    row = {
        "gap_nm": gap_nm,
        "res": res,
        "grid_dx_nm": round(grid_dx_nm, 3),
        "eps_averaging": eps_averaging,
        "freq_um_inv": round(freq_val, 6),
        "wavelength_nm": round(1000.0 / freq_val, 3) if freq_val > 0 else float("nan"),
        "Q_harminv": round(q_val, 2) if not math.isnan(q_val) else float("nan"),
        "harminv_error": float(f"{err_val:.3e}") if not math.isnan(err_val) else float("nan"),
        "E_center_abs": float(f"{metrics['E_center_abs']:.5e}"),
        "E_max_abs": float(f"{metrics['E_max_abs']:.5e}"),
        "Vm_center_lambda3": float(f"{metrics['Vm_center_lambda3']:.6e}"),
        "Vm_max_lambda3": float(f"{metrics['Vm_max_lambda3']:.6e}"),
        "l_eff_est": round(metrics["l_eff_est"], 4) if not math.isnan(metrics["l_eff_est"]) else float("nan"),
        "runtime_sec": round(runtime_sec, 2),
    }
    sim.reset_meep()
    return row, profile_data


def plot_convergence(rows, l_theory: float):
    """解像度に対する Vm_center, Vm_max, 共振周波数の収束プロットを保存"""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    styles = {
        (9.0, True): ("o-", "#1f77b4", "g=9.0nm, eps_avg=True"),
        (9.0, False): ("s--", "#6baed6", "g=9.0nm, eps_avg=False"),
        (4.5, True): ("^-", "#d62728", "g=4.5nm, eps_avg=True"),
        (4.5, False): ("v--", "#fc9272", "g=4.5nm, eps_avg=False"),
    }

    for (gap_nm, eps_avg), (fmt, color, label) in styles.items():
        sub = [r for r in rows if r["gap_nm"] == gap_nm and r["eps_averaging"] == eps_avg]
        if not sub:
            continue
        sub.sort(key=lambda x: x["res"])
        res_arr = [r["res"] for r in sub]
        vm_c = [r["Vm_center_lambda3"] for r in sub]
        vm_m = [r["Vm_max_lambda3"] for r in sub]
        freq = [r["freq_um_inv"] for r in sub]

        axes[0].plot(res_arr, vm_c, fmt, color=color, label=label, lw=1.8, ms=6)
        axes[1].plot(res_arr, vm_m, fmt, color=color, label=label, lw=1.8, ms=6)
        axes[2].plot(res_arr, freq, fmt, color=color, label=label, lw=1.8, ms=6)

    axes[0].set_yscale("log")
    axes[0].set_xlabel("Resolution [grid/um]")
    axes[0].set_ylabel(r"$V_m^{(0)} / \lambda^3$ (at center r=0)")
    axes[0].set_title("Fixed-Point Mode Volume Convergence")
    axes[0].grid(True, which="both", ls=":", alpha=0.6)
    axes[0].legend(fontsize=8)

    axes[1].set_yscale("log")
    axes[1].set_xlabel("Resolution [grid/um]")
    axes[1].set_ylabel(r"$V_m^{(\max)} / \lambda^3$ (at peak U_e)")
    axes[1].set_title("Peak Mode Volume vs Resolution")
    axes[1].grid(True, which="both", ls=":", alpha=0.6)

    axes[2].set_xlabel("Resolution [grid/um]")
    axes[2].set_ylabel(r"Resonant Frequency $f$ [$\mu\mathrm{m}^{-1}$]")
    axes[2].set_title(f"Frequency Convergence (Theory l={l_theory:.3f})")
    axes[2].grid(True, ls=":", alpha=0.6)

    fig.tight_layout()
    plt.savefig(RESULTS_DIR / "convergence_Vm_vs_res.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_field_profiles(high_res_profiles, res_max: int):
    """最高解像度 (res=250) における 2D 電界エネルギー密度と 1D 断面プロファイルを保存"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    for idx, gap_nm in enumerate(GAP_NM_LIST):
        key = (gap_nm, res_max, True)
        if key not in high_res_profiles:
            continue
        prof = high_res_profiles[key]
        x_nm = prof["x_nm"]
        y_nm = prof["y_nm"]
        u_e = prof["u_e"]
        u_norm = u_e / max(float(np.max(u_e)), 1e-30)

        ax2d = axes[idx, 0]
        extent = [x_nm[0], x_nm[-1], y_nm[0], y_nm[-1]]
        im = ax2d.imshow(
            np.log10(np.clip(u_norm.T, 1e-4, 1.0)),
            extent=extent,
            origin="lower",
            cmap="inferno",
            vmin=-4.0,
            vmax=0.0,
        )
        ax2d.contour(x_nm, y_nm, prof["eps"].T, levels=[0.5 * (1.0 + N_SLAB ** 2)], colors="cyan", linewidths=0.8)
        ax2d.set_xlim(-120, 120)
        ax2d.set_ylim(-120, 120)
        ax2d.set_xlabel("x [nm]")
        ax2d.set_ylabel("y [nm]")
        ax2d.set_title(f"Log10 Normalized $U_e(x,y)$ (g={gap_nm} nm, res={res_max})")
        fig.colorbar(im, ax=ax2d, fraction=0.046, pad=0.04)

        ax1d = axes[idx, 1]
        e_x_norm = prof["e_sq_x"] / max(float(np.max(prof["e_sq_x"])), 1e-30)
        e_y_norm = prof["e_sq_y"] / max(float(np.max(prof["e_sq_y"])), 1e-30)
        ax1d.plot(x_nm, e_x_norm, "-", color="#d62728", lw=1.8, label=r"$|E(x, 0)|^2$ (across tips)")
        ax1d.plot(y_nm, e_y_norm, "--", color="#1f77b4", lw=1.8, label=r"$|E(0, y)|^2$ (along gap)")
        ax1d.axvline(-0.5 * gap_nm, color="gray", ls=":", lw=1.0)
        ax1d.axvline(0.5 * gap_nm, color="gray", ls=":", lw=1.0, label="Tip boundary")
        ax1d.set_xlim(-80, 80)
        ax1d.set_yscale("log")
        ax1d.set_ylim(1e-3, 1.5)
        ax1d.set_xlabel("Position x or y [nm]")
        ax1d.set_ylabel("Normalized $|E|^2$")
        ax1d.set_title(f"1D Field Profiles (g={gap_nm} nm, dx={1000.0/res_max:.1f} nm)")
        ax1d.grid(True, which="both", ls=":", alpha=0.6)
        ax1d.legend(fontsize=8)

    fig.tight_layout()
    plt.savefig(RESULTS_DIR / "bowtie_field_profiles.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def cleanup_temp_h5():
    """一時的な .h5 ファイルが存在する場合は自動削除する"""
    if mp.am_master():
        for h5_file in Path(__file__).resolve().parent.rglob("*.h5"):
            try:
                h5_file.unlink()
            except OSError:
                pass


def main():
    if mp.am_master():
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        l_theory = calc_analytical_l(BOWTIE_ANGLE_DEG, N_SLAB, 1.0)
        print(f"=== P0-1 Local Bowtie Convergence Test (mode={SIM_DIM_MODE}) ===")
        print(f"Analytical singularity exponent l = {l_theory:.4f} (theta={BOWTIE_ANGLE_DEG} deg, n={N_SLAB})")
    else:
        l_theory = 0.0

    tasks = [(g, r, avg) for g in GAP_NM_LIST for avg in EPS_AVG_LIST for r in RES_LIST]
    total_tasks = len(tasks)
    rows = []
    high_res_profiles = {}
    res_max = max(RES_LIST)

    for idx, (gap_nm, res, eps_avg) in enumerate(tasks, start=1):
        if mp.am_master():
            pct = int(round(100.0 * idx / total_tasks))
            print(f"[{idx}/{total_tasks} ({pct}%)] Running gap={gap_nm} nm, res={res} (dx={1000.0/res:.2f} nm), eps_avg={eps_avg} ...")
        row, prof = run_single_case(gap_nm, res, eps_avg)
        rows.append(row)
        if res == res_max and eps_avg:
            high_res_profiles[(gap_nm, res, eps_avg)] = prof

    if mp.am_master():
        csv_path = RESULTS_DIR / "summary.csv"
        fieldnames = list(rows[0].keys())
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Saved CSV summary to: {csv_path}")

        plot_convergence(rows, l_theory)
        plot_field_profiles(high_res_profiles, res_max)
        print(f"Saved plots to: {RESULTS_DIR}")

    cleanup_temp_h5()


if __name__ == "__main__":
    main()