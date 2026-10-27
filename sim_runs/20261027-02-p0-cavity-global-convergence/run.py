
#!/usr/bin/env python3
"""P0-02: 全体共振器モデルの3軸（解像度・N_ring・PML距離）収束確認スクリプト.

research_policy.md §4.1, §7.2-2, §7.2-5 に対応し、基準条件の周囲で
1) 解像度 (resolution), 2) 格子領域サイズ (N_ring), 3) PML距離 (dist_to_pml)
をそれぞれ3水準スイープして共振周波数 f と品質係数 Q の収束を確認する。
"""

import os

# MPI並列時のスレッド競合防止（numpy / meep import 前に必ず設定）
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
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import meep as mp
import numpy as np

# ==============================================================================
# 1. 単位系・定数定義（Meep基本長さ単位: 1 [um]）
# ==============================================================================
A_PERIOD = 0.45           # 格子周期 a [um] (450 [nm])
N_SLAB = 3.40             # スラブ屈折率 n_slab [-] (InGaAsP系)
SLAB_RATIO = 0.50         # スラブ厚比 t / a [-] (t = 0.225 [um] = 225 [nm])
R_RATIO = 0.26            # 空気孔半径比 r / a [-] (r = 0.117 [um] = 117 [nm])
TWIST_DEG = 3.48          # ツイスト角 theta [deg] (整合角 m=9; 3.5 や 3.89 [deg] にも変更可)
CORE_R_RATIO = 0.55       # 中心欠陥半径比 core_r / a [-] (core_r = 0.2475 [um])
GAP_RATIO = 0.02          # ボウタイ中心ギャップ比 g / a [-] (g = 0.009 [um] = 9.0 [nm])
BOWTIE_ANGLE_DEG = 60.0   # ボウタイ頂角 [deg]

PML_W_UM = 0.35           # PML吸収層厚 [um]
FCEN = 0.65               # ガウシアン波源の中心周波数 [um^-1] (波長 約1538.5 [nm] [E3:未検算])
DF = 0.15                 # ガウシアン波源の周波数幅 [um^-1]
TMAX = 300.0              # 波源減衰後の追加時間ステップ [Meep time = um/c]

SUBPIXEL_TOL = 1.0e-2     # subpixel smoothing 許容誤差 [-]
SUBPIXEL_MAXEVAL = 1000   # subpixel smoothing 最大評価回数 [-]
HARMINV_ERR_MAX = 1.0e-3  # Harminv モード抽出の誤差上限 [-]
CONV_TOL_FREQ = 5.0e-3    # 収束判定基準: 周波数相対変動率 delta_f < 5e-3 [-]
CONV_TOL_Q = 0.15         # 収束判定基準: Q値相対変動率 delta_Q < 0.15 [-]

# 3軸×3水準の収束スイープ定義
SWEEP_RES = [55, 70, 85]  # 1. 解像度スイープ [pixels/um] (固定: N_ring=8, dist_xy=0.35 [um], dist_z=0.55 [um])
FIXED_RES = {"N_ring": 8, "dist_xy": 0.35, "dist_z": 0.55}

SWEEP_NRING = [6, 8, 10]  # 2. 格子領域サイズスイープ [-] (固定: res=65 [pixels/um], dist_xy=0.35 [um], dist_z=0.55 [um])
FIXED_NRING = {"res": 65, "dist_xy": 0.35, "dist_z": 0.55}

SWEEP_PML_DIST = [        # 3. PML距離スイープ (dist_xy, dist_z) [um] (固定: res=65 [pixels/um], N_ring=8)
    (0.35, 0.55),
    (0.55, 0.75),
    (0.75, 0.95),
]
FIXED_PML = {"res": 65, "N_ring": 8}

SCRIPT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = SCRIPT_DIR / "results"
REPO_ROOT = SCRIPT_DIR.parents[1]
SIM_DIR = REPO_ROOT / "simulation"
if SIM_DIR.is_dir():
    sys.path.insert(0, str(SIM_DIR))

CSV_COLUMNS = [
    "sweep_type",
    "param_name",
    "param_value",
    "res",
    "N_ring",
    "dist_xy_um",
    "dist_z_um",
    "freq_um_inv",
    "wavelength_nm",
    "Q",
    "harminv_error",
    "rel_diff_freq",
    "rel_diff_Q",
    "runtime_sec",
]


def build_bowtie_phc_geometry(n_ring: int, twist_deg: float) -> list:
    """simulation/my_geometry.py を呼び出すか、等価な内蔵関数でジオメトリを生成する。"""
    try:
        import my_geometry as mg  # type: ignore
        builder = mg.my_geometry(period=A_PERIOD, n=N_SLAB)
        geometry, _ = builder.set_structure(
            6,
            R_RATIO,
            SLAB_RATIO,
            n_ring,
            twist_deg,
            CORE_R_RATIO,
            GAP_RATIO,
            BOWTIE_ANGLE_DEG,
        )
        if geometry:
            return geometry
    except Exception:
        pass

    # フォールバック: my_geometry.singular_bowtie_phc と完全等価なジオメトリ構築
    r = R_RATIO * A_PERIOD
    slab_t = round(SLAB_RATIO * A_PERIOD, 3)
    core_r = CORE_R_RATIO * A_PERIOD
    half_gap = 0.5 * GAP_RATIO * A_PERIOD
    half_theta = math.radians(twist_deg / 2.0)
    half_apex = math.radians(BOWTIE_ANGLE_DEG / 2.0)

    medium = mp.Medium(epsilon=N_SLAB**2)
    air = mp.Medium(epsilon=1.0)

    geometry = [
        mp.Block(
            center=mp.Vector3(0, 0, 0),
            size=mp.Vector3(mp.inf, mp.inf, slab_t),
            material=medium,
        )
    ]

    a1 = np.array([A_PERIOD, 0.0])
    a2 = np.array([0.5 * A_PERIOD, (math.sqrt(3.0) / 2.0) * A_PERIOD])
    sub_offset = np.array([0.0, A_PERIOD / math.sqrt(3.0)])

    def _rot(vec: np.ndarray, rad: float) -> np.ndarray:
        c, s = math.cos(rad), math.sin(rad)
        return np.array([vec[0] * c - vec[1] * s, vec[0] * s + vec[1] * c])

    for i in range(-n_ring, n_ring + 1):
        for j in range(-n_ring, n_ring + 1):
            base_pos = i * a1 + j * a2
            pos_a = _rot(base_pos - 0.5 * sub_offset, -half_theta)
            pos_b = _rot(base_pos + 0.5 * sub_offset, +half_theta)
            for p_xy in (pos_a, pos_b):
                dist = math.hypot(float(p_xy[0]), float(p_xy[1]))
                if core_r + r < dist <= n_ring * A_PERIOD:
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
    right_verts = [
        mp.Vector3(half_gap, 0.0, -slab_t / 2.0),
        mp.Vector3(x_outer, y_outer, -slab_t / 2.0),
        mp.Vector3(x_outer, -y_outer, -slab_t / 2.0),
    ]
    left_verts = [
        mp.Vector3(-half_gap, 0.0, -slab_t / 2.0),
        mp.Vector3(-x_outer, -y_outer, -slab_t / 2.0),
        mp.Vector3(-x_outer, y_outer, -slab_t / 2.0),
    ]
    geometry.append(mp.Prism(right_verts, height=slab_t, material=medium))
    geometry.append(mp.Prism(left_verts, height=slab_t, material=medium))
    return geometry


def cleanup_temp_h5() -> None:
    """一時生成された .h5 ファイルを自動削除する。"""
    if not mp.am_master():
        return
    for target_dir in (SCRIPT_DIR, RESULTS_DIR, Path.cwd()):
        if target_dir.is_dir():
            for h5_file in target_dir.glob("*.h5"):
                try:
                    h5_file.unlink()
                except OSError:
                    pass


def run_single_sim(
    res: int,
    n_ring: int,
    dist_xy: float,
    dist_z: float,
    twist_deg: float,
    label: str,
) -> dict:
    """単一パラメータ条件で3D FDTD + Harminvを実行し、基本共振モードを抽出する。"""
    t0 = time.perf_counter()
    slab_t = round(SLAB_RATIO * A_PERIOD, 3)
    xy_span = 2.0 * n_ring * A_PERIOD + 2.0 * dist_xy
    z_span = slab_t + 2.0 * dist_z

    cell_size = mp.Vector3(
        xy_span + 2.0 * PML_W_UM,
        xy_span + 2.0 * PML_W_UM,
        z_span + 2.0 * PML_W_UM,
    )
    geometry = build_bowtie_phc_geometry(n_ring=n_ring, twist_deg=twist_deg)

    g_src = mp.GaussianSource(frequency=FCEN, fwidth=DF)
    pt_center = mp.Vector3(0.0, 0.0, 0.0)
    pt_off1 = mp.Vector3(0.05 * A_PERIOD, 0.05 * A_PERIOD, 0.0)
    pt_off2 = mp.Vector3(0.12 * A_PERIOD, 0.08 * A_PERIOD, 0.0)

    # TE様偶対称モード (pz=+1) のボウタイ先端局在電界および周囲磁界を確実に励起
    sources = [
        mp.Source(g_src, component=mp.Ex, center=pt_center),
        mp.Source(g_src, component=mp.Ey, center=pt_center),
        mp.Source(g_src, component=mp.Ex, center=pt_off1),
        mp.Source(g_src, component=mp.Ey, center=pt_off1),
        mp.Source(g_src, component=mp.Hz, center=pt_off1),
    ]

    sim = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources,
        resolution=res,
        boundary_layers=[mp.PML(PML_W_UM)],
        symmetries=[mp.Mirror(mp.Z, phase=+1)],
        eps_averaging=True,
        subpixel_tol=SUBPIXEL_TOL,
        subpixel_maxeval=SUBPIXEL_MAXEVAL,
    )

    harminv_monitors = [
        mp.Harminv(mp.Ex, pt_center, FCEN, DF),
        mp.Harminv(mp.Ey, pt_center, FCEN, DF),
        mp.Harminv(mp.Ex, pt_off1, FCEN, DF),
        mp.Harminv(mp.Ey, pt_off1, FCEN, DF),
        mp.Harminv(mp.Hz, pt_off1, FCEN, DF),
        mp.Harminv(mp.Hz, pt_off2, FCEN, DF),
    ]

    src_cutoff = 5.0  # GaussianSource default cutoff
    total_meep_time = float((2.0 * src_cutoff / DF) + TMAX)
    step_dt = max(1.0, total_meep_time / 10.0)
    if mp.am_master():
        print(
            f"\n--- [{label}] Start: res={res}, N_ring={n_ring}, "
            f"dist=({dist_xy:.2f}, {dist_z:.2f}) um, cell=({cell_size.x:.2f}, "
            f"{cell_size.y:.2f}, {cell_size.z:.2f}) um ---",
            flush=True,
        )

    def _progress_cb(sim_obj: mp.Simulation) -> None:
        if mp.am_master():
            cur_t = float(sim_obj.meep_time())
            pct = min(100.0, 100.0 * cur_t / total_meep_time)
            elapsed = time.perf_counter() - t0
            print(
                f"  [{label}] progress: {pct:5.1f}% (meep_t={cur_t:6.1f}/{total_meep_time:.1f}, "
                f"elapsed={elapsed:6.1f}s)",
                flush=True,
            )

    sim.run(mp.at_every(step_dt, _progress_cb), mp.after_sources(*harminv_monitors), until_after_sources=TMAX)
    runtime_sec = time.perf_counter() - t0

    # 複数モニタ点から基本共振モード（帯域内・|error| < 1e-3・最大Q）を抽出
    f_min, f_max = FCEN - 0.5 * DF, FCEN + 0.5 * DF
    strict_candidates = []
    all_candidates = []
    for h_mon in harminv_monitors:
        for m in h_mon.modes:
            freq = float(m.freq)
            q_val = float(m.Q)
            err = float(abs(getattr(m, "err", getattr(m, "error", 0.0))))
            if f_min <= freq <= f_max and 50.0 < q_val < 1.0e8:
                item = (q_val, freq, err)
                all_candidates.append(item)
                if err < HARMINV_ERR_MAX:
                    strict_candidates.append(item)

    if strict_candidates:
        best_q, best_f, best_err = max(strict_candidates, key=lambda x: x[0])
    elif all_candidates:
        best_q, best_f, best_err = min(all_candidates, key=lambda x: x[2])
        if mp.am_master():
            print(f"  [WARN] [{label}] No mode with |error| < 1e-3; fallback err={best_err:.2e}")
    else:
        best_q, best_f, best_err = float("nan"), float("nan"), float("nan")

    wl_nm = 1000.0 / best_f if (best_f and not math.isnan(best_f)) else float("nan")
    if mp.am_master():
        print(
            f"--- [{label}] Done in {runtime_sec:.1f}s: f={best_f:.6f} um^-1 "
            f"(lambda={wl_nm:.3f} nm), Q={best_q:.2f}, err={best_err:.2e} ---",
            flush=True,
        )

    sim.reset_meep()
    cleanup_temp_h5()
    return {
        "freq_um_inv": best_f,
        "wavelength_nm": wl_nm,
        "Q": best_q,
        "harminv_error": best_err,
        "runtime_sec": runtime_sec,
    }


def attach_convergence_metrics(rows: list, sweep_label: str) -> None:
    """スイープ内の隣接点相対変動率と3点目収束判定フラグを計算・出力する。"""
    for idx, row in enumerate(rows):
        if idx == 0:
            row["rel_diff_freq"] = 0.0
            row["rel_diff_Q"] = 0.0
        else:
            f_prev = float(rows[idx - 1]["freq_um_inv"])
            f_curr = float(row["freq_um_inv"])
            q_prev = float(rows[idx - 1]["Q"])
            q_curr = float(row["Q"])
            row["rel_diff_freq"] = abs(f_curr - f_prev) / abs(f_curr) if f_curr else float("nan")
            row["rel_diff_Q"] = abs(q_curr - q_prev) / abs(q_curr) if q_curr else float("nan")

    if len(rows) >= 2 and mp.am_master():
        df_32 = float(rows[-1]["rel_diff_freq"])
        dq_32 = float(rows[-1]["rel_diff_Q"])
        ok_f = df_32 < CONV_TOL_FREQ
        ok_q = dq_32 < CONV_TOL_Q
        status = "PASS [E2収束達成]" if (ok_f and ok_q) else "CHECK [要追加確認]"
        print(
            f"\n=== [{sweep_label}] 3点収束判定: delta_f={df_32:.3e} (<{CONV_TOL_FREQ:.1e}: {ok_f}), "
            f"delta_Q={dq_32:.3e} (<{CONV_TOL_Q:.2f}: {ok_q}) => {status} ===",
            flush=True,
        )


def save_and_merge_csv(new_rows: list, csv_path: Path) -> list:
    """既存CSVの他スイープ結果を保持しつつ更新し、全行リストを返す。"""
    if not mp.am_master():
        return new_rows
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    new_types = {r["sweep_type"] for r in new_rows}
    existing_rows = []
    if csv_path.is_file():
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                if r.get("sweep_type") not in new_types:
                    existing_rows.append(r)

    merged = existing_rows + new_rows
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for r in merged:
            out_row = {}
            for k in CSV_COLUMNS:
                val = r[k]
                if isinstance(val, float):
                    out_row[k] = f"{val:.8g}"
                else:
                    out_row[k] = val
            writer.writerow(out_row)
    return merged


def plot_convergence_3panels(all_rows: list, png_path: Path) -> None:
    """3パネル横並びで共振波長 lambda [nm] (左軸) と log10(Q) (右軸) をプロットする。"""
    if not mp.am_master():
        return
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.8))
    panel_configs = [
        ("res", "Resolution [pixels/um]", "(1) Resolution Convergence"),
        ("nring", "Number of Rings N_ring [-]", "(2) Domain Size (N_ring) Convergence"),
        ("pml", "PML Distance dist_xy [um]", "(3) PML Distance Convergence"),
    ]

    for ax, (stype, xlabel, title) in zip(axes, panel_configs):
        sub = [r for r in all_rows if str(r.get("sweep_type")) == stype]
        if not sub:
            ax.set_title(f"{title}\n(No data yet)")
            ax.set_xlabel(xlabel)
            ax.grid(True, linestyle=":", alpha=0.6)
            continue

        if stype == "res":
            x_vals = [float(r["res"]) for r in sub]
            x_labels = [str(int(float(r["res"]))) for r in sub]
        elif stype == "nring":
            x_vals = [float(r["N_ring"]) for r in sub]
            x_labels = [str(int(float(r["N_ring"]))) for r in sub]
        else:
            x_vals = [float(r["dist_xy_um"]) for r in sub]
            x_labels = [f"({float(r['dist_xy_um']):.2f},{float(r['dist_z_um']):.2f})" for r in sub]

        wl_vals = [float(r["wavelength_nm"]) for r in sub]
        logq_vals = [
            math.log10(max(1.0, float(r["Q"]))) if float(r["Q"]) > 0 else float("nan")
            for r in sub
        ]
        df_last = float(sub[-1]["rel_diff_freq"])
        dq_last = float(sub[-1]["rel_diff_Q"])
        flag = "OK" if (df_last < CONV_TOL_FREQ and dq_last < CONV_TOL_Q) else "CHK"

        color_wl = "#1f77b4"
        color_q = "#d62728"
        ax.plot(x_vals, wl_vals, "o-", color=color_wl, lw=2.0, ms=7, label=r"$\lambda$ [nm]")
        ax.set_xlabel(xlabel, fontsize=10)
        ax.set_ylabel("Resonant Wavelength [nm]", color=color_wl, fontsize=10)
        ax.tick_params(axis="y", labelcolor=color_wl)
        ax.set_xticks(x_vals)
        ax.set_xticklabels(x_labels)
        ax.grid(True, linestyle="--", alpha=0.5)

        ax2 = ax.twinx()
        ax2.plot(x_vals, logq_vals, "s--", color=color_q, lw=2.0, ms=7, label=r"$\log_{10} Q$")
        ax2.set_ylabel(r"$\log_{10}(Q)$ [-]", color=color_q, fontsize=10)
        ax2.tick_params(axis="y", labelcolor=color_q)

        ax.set_title(
            f"{title}\n"
            f"$\\delta_f={df_last:.2e}, \\delta_Q={dq_last:.2e}$ [{flag}]",
            fontsize=10.5,
        )

    fig.tight_layout()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(png_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved plot: {png_path}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="P0-02 Global Cavity 3-Axis Convergence Sweep")
    parser.add_argument(
        "--sweep",
        choices=["all", "res", "nring", "pml"],
        default="all",
        help="実行対象のスイープ軸を指定 (all / res / nring / pml)",
    )
    parser.add_argument(
        "--twist",
        type=float,
        default=TWIST_DEG,
        help="モアレツイスト角 [deg] (デフォルト: 3.48; 3.50 や 3.89 も指定可)",
    )
    args = parser.parse_args()

    collected_rows = []

    if args.sweep in ("all", "res"):
        res_rows = []
        for r_val in SWEEP_RES:
            metrics = run_single_sim(
                res=r_val,
                n_ring=FIXED_RES["N_ring"],
                dist_xy=FIXED_RES["dist_xy"],
                dist_z=FIXED_RES["dist_z"],
                twist_deg=args.twist,
                label=f"RES-{r_val}",
            )
            res_rows.append(
                {
                    "sweep_type": "res",
                    "param_name": "resolution",
                    "param_value": str(r_val),
                    "res": r_val,
                    "N_ring": FIXED_RES["N_ring"],
                    "dist_xy_um": FIXED_RES["dist_xy"],
                    "dist_z_um": FIXED_RES["dist_z"],
                    **metrics,
                }
            )
        attach_convergence_metrics(res_rows, "1. Resolution Sweep")
        collected_rows.extend(res_rows)

    if args.sweep in ("all", "nring"):
        nring_rows = []
        for nr_val in SWEEP_NRING:
            metrics = run_single_sim(
                res=FIXED_NRING["res"],
                n_ring=nr_val,
                dist_xy=FIXED_NRING["dist_xy"],
                dist_z=FIXED_NRING["dist_z"],
                twist_deg=args.twist,
                label=f"NRING-{nr_val}",
            )
            nring_rows.append(
                {
                    "sweep_type": "nring",
                    "param_name": "N_ring",
                    "param_value": str(nr_val),
                    "res": FIXED_NRING["res"],
                    "N_ring": nr_val,
                    "dist_xy_um": FIXED_NRING["dist_xy"],
                    "dist_z_um": FIXED_NRING["dist_z"],
                    **metrics,
                }
            )
        attach_convergence_metrics(nring_rows, "2. N_ring Sweep")
        collected_rows.extend(nring_rows)

    if args.sweep in ("all", "pml"):
        pml_rows = []
        for d_xy, d_z in SWEEP_PML_DIST:
            metrics = run_single_sim(
                res=FIXED_PML["res"],
                n_ring=FIXED_PML["N_ring"],
                dist_xy=d_xy,
                dist_z=d_z,
                twist_deg=args.twist,
                label=f"PML-{d_xy:.2f}-{d_z:.2f}",
            )
            pml_rows.append(
                {
                    "sweep_type": "pml",
                    "param_name": "dist_to_pml",
                    "param_value": f"{d_xy:.2f}_{d_z:.2f}",
                    "res": FIXED_PML["res"],
                    "N_ring": FIXED_PML["N_ring"],
                    "dist_xy_um": d_xy,
                    "dist_z_um": d_z,
                    **metrics,
                }
            )
        attach_convergence_metrics(pml_rows, "3. PML Distance Sweep")
        collected_rows.extend(pml_rows)

    csv_path = RESULTS_DIR / "summary.csv"
    png_path = RESULTS_DIR / "convergence_3panels.png"
    merged_rows = save_and_merge_csv(collected_rows, csv_path)
    plot_convergence_3panels(merged_rows, png_path)


if __name__ == "__main__":
    main()
