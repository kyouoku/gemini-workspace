#!/usr/bin/env python3
"""EAT サロゲート接地用 FDTD/MPB 実測ドライバ (`run.py`).

機能:
1. `designs_pool.py` の検証設計群 (11件) を Meep 3D ジオメトリへ変換。
2. 案A (Plan A) 標準仕様: 全設計でターゲット波長 lambda_0 = 440.0 nm (FREQ0_MEEP = 2.2727 um^-1) の固定中心周波数で一貫励振（`--use-mpb` 指定時のみ MPB バンド端事前同定を使用）。
3. 3D FDTD + Harminv (減衰全区間を観測、正のQ値・最小振幅フィルタ・統一周波数窓 [1.80, 2.75] um^-1) で基本モード波長 lambda_0, Q_ideal、および第2モードとの比 Q0/Q1, delta_lambda を取得。
4. 同定された基本モード周波数 f0 における単一周波数 DFT 電界エネルギー密度積分（低Q減衰時は f0 狭帯域再励振を自動適用、クラッド比も同一周波数 DFT から算出）からモード体積 Vm [(lambda_0/n_GaN)^3] と閉じ込め係数 Gamma_GaN を算出。
5. 大型 .h5 ファイルは縮約量算出直後に自動削除し、`results/summary.csv` と `validation_pool.csv` を出力。
6. `--convergence` でアンカー設計1件の解像度収束確認 (32, 48, 64 px/um) を実行。
7. `--robust` 指定時のみ Q_robust を実測（sigma=3.0 nm・最大3 seed に厳格限定）。
"""
from __future__ import annotations

import argparse
import csv
import math
import time
from pathlib import Path
from typing import Any

import meep as mp
import numpy as np

from designs_pool import apply_position_perturbation, get_validation_designs

# ==============================================================================
# 先頭パラメータ集約（単位コメント付き）
# ==============================================================================
UM_SCALE = 1000.0                 # [nm/um] Meep 長さ単位変換係数 (1.0 Meep unit = 1.0 um)
LAMBDA0_NM = 440.0                # [nm] ターゲット中心波長
FREQ0_MEEP = UM_SCALE / LAMBDA0_NM  # [1/um] ターゲット中心周波数 (~2.2727 um^-1)
DF_FRAC_DEFAULT = 0.18            # [-] ガウシアンパルス比帯域幅 (df / fcen)
N_GAN = 2.40                      # [-] GaN 屈折率 (@ 440 nm)
N_AIR = 1.00                      # [-] 空気屈折率
DEFAULT_RESOLUTION = 48           # [px/um] 標準 FDTD 解像度 (dx ~ 20.8 nm; 最小壁厚40nm>=2pxを確保)
CONVERGENCE_RESOLUTIONS = (32, 48, 64)  # [px/um] --convergence モード時の解像度列
PML_THICKNESS_UM = 0.55           # [um] PML 吸収境界の厚み
XY_PAD_UM = 0.55                  # [um] 最外孔端から PML 内縁までの XY 余白
Z_PAD_UM = 0.70                   # [um] スラブ表面から PML 内縁までの Z 余白
DECAY_TIME_MEEP = 200.0           # [um/c] パルス終了後の Harminv 全区間減衰観測時間
DFT_ACCUM_TIME_MEEP = 40.0        # [um/c] Harminv 同定周波数 f0 での単一モード DFT 電界積分時間
MIN_HARMINV_Q = 25.0              # [-] 有効共振モードとみなす最小 Q 値（正の減衰モード Q > 0）
MAX_HARMINV_ERR = 5.0e-2          # [-] Harminv 複素周波数推定誤差の許容上限
MIN_HARMINV_FREQ = 1.80           # [1/um] 有効モード周波数下限（MPB・Harminv・DFT で完全統一; ~555.6 nm）
MAX_HARMINV_FREQ = 2.75           # [1/um] 有効モード周波数上限（MPB・Harminv・DFT で完全統一; ~363.6 nm）
MIN_HARMINV_AMP_RATIO = 0.015     # [-] プローブ内最大振幅に対する有効モードの最小相対振幅比
LOW_Q_REEXCITE_THRESH = 450.0     # [-] 減衰後に DFT 再励振を行う Q_ideal 閾値（200 Meep 時間での散逸補償）
FREQ_CLUSTER_TOL = 1.5e-3         # [1/um] 複数プローブ間で同一モードと統合する周波数差
DEFAULT_SINGLE_MODE_Q_RATIO = 25.0  # [-] 第2モードが検出限界以下の場合の Q0/Q1 上限代表値
DEFAULT_SINGLE_MODE_DLAMBDA_NM = 18.0  # [nm] 第2モード未検出時の波長間隔代表値
ROBUST_SIGMA_NM = 3.0             # [nm] Q_robust 実測時のガウス位置外乱標準偏差（3.0 nm 固定）
MAX_ROBUST_SEEDS = 3              # [-] Q_robust 実測時の最大シード数上限（最大 3 seed 厳守）
ROBUST_SEED_BASE = 701            # [-] Q_robust 実測用の乱数シード開始番号
ANCHOR_DESIGN_ID = "cand_v2_best"  # [-] 解像度収束テストに用いるアンカー設計 ID

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
POOL_CSV_PATH = BASE_DIR / "validation_pool.csv"
SUMMARY_CSV_PATH = RESULTS_DIR / "summary.csv"

POOL_COLUMNS = [
    "design_id",
    "source",
    "a_nm",
    "r0_nm",
    "t_nm",
    "n_holes",
    "holdout",
    "Q_ideal_fdtd",
    "Vm_fdtd",
    "Q0_over_Q1_fdtd",
    "Gamma_fdtd",
    "delta_lambda_fdtd",
    "fdtd_resolution",
    "fdtd_runtime_min",
    "notes",
]


def log_master(msg: str) -> None:
    """MPI マスタープロセスのみ標準出力へログを表示する."""
    if mp.am_master():
        print(msg, flush=True)


def cleanup_h5_files(directory: Path) -> None:
    """縮約計算後に不要となった大型 .h5 ファイルを自動削除する."""
    if not mp.am_master():
        return
    for h5_path in directory.glob("*.h5"):
        try:
            h5_path.unlink()
        except OSError:
            pass


def identify_band_edge_mpb(a_nm: float, r0_nm: float, t_nm: float) -> float:
    """MPB を用いて三角格子スラブの K 点付近の TE モード周波数を同定する (`--use-mpb` 指定時のみ使用)."""
    try:
        from meep import mpb

        a_um = a_nm / UM_SCALE
        r_over_a = r0_nm / a_nm
        t_over_a = t_nm / a_nm
        geometry_lattice = mp.Lattice(
            size=mp.Vector3(1.0, 1.0, 4.0),
            basis1=mp.Vector3(0.5, math.sqrt(3.0) / 2.0, 0.0),
            basis2=mp.Vector3(0.5, -math.sqrt(3.0) / 2.0, 0.0),
        )
        slab = mp.Block(
            size=mp.Vector3(mp.inf, mp.inf, t_over_a),
            material=mp.Medium(index=N_GAN),
        )
        hole = mp.Cylinder(
            radius=r_over_a,
            height=t_over_a,
            material=mp.Medium(index=N_AIR),
        )
        ms = mpb.ModeSolver(
            geometry_lattice=geometry_lattice,
            geometry=[slab, hole],
            k_points=[mp.Vector3(1.0 / 3.0, 1.0 / 3.0, 0.0)],
            resolution=24,
            num_bands=4,
        )
        ms.run_zeven()
        freqs_norm = list(ms.all_freqs[0])
        if len(freqs_norm) >= 2:
            f_mid_norm = 0.5 * (float(freqs_norm[0]) + float(freqs_norm[1]))
            fcen_meep = f_mid_norm / a_um
            if MIN_HARMINV_FREQ <= fcen_meep <= MAX_HARMINV_FREQ:
                log_master(
                    f"[MPB-OK] a={a_nm:.1f}nm -> f_mid_norm={f_mid_norm:.4f}, "
                    f"fcen={fcen_meep:.4f} um^-1 (lambda={UM_SCALE / fcen_meep:.1f}nm)"
                )
                return fcen_meep
            log_master(
                f"[MPB-WARN] MPB K-point fcen={fcen_meep:.4f} um^-1 (lambda={UM_SCALE / fcen_meep:.1f}nm) "
                f"outside [{MIN_HARMINV_FREQ:.2f}, {MAX_HARMINV_FREQ:.2f}]; "
                f"falling back to target FREQ0_MEEP={FREQ0_MEEP:.4f} um^-1 ({LAMBDA0_NM:.1f}nm)"
            )
    except Exception as exc:
        log_master(f"[MPB-INFO] Fallback to target f0={FREQ0_MEEP:.4f} (reason: {exc})")
    return FREQ0_MEEP


def build_meep_geometry(
    cavity: dict[str, Any],
) -> tuple[list[mp.GeometricObject], mp.Vector3, float]:
    """設計辞書から Meep ジオメトリ配列・3Dセル寸法・スラブ厚 [um] を構築する."""
    t_um = float(cavity["slab_thickness_nm"]) / UM_SCALE
    r0_um = float(cavity["hole_radius_nm"]) / UM_SCALE
    holes_nm: list[tuple[float, float]] = list(cavity["holes_nm"])

    max_r_um = 2.0
    if holes_nm:
        max_r_um = max(math.hypot(x, y) for x, y in holes_nm) / UM_SCALE + r0_um

    sx = 2.0 * (max_r_um + XY_PAD_UM + PML_THICKNESS_UM)
    sy = sx
    sz = t_um + 2.0 * (Z_PAD_UM + PML_THICKNESS_UM)
    cell_size = mp.Vector3(sx, sy, sz)

    gan_medium = mp.Medium(index=N_GAN)
    air_medium = mp.Medium(index=N_AIR)

    geometry: list[mp.GeometricObject] = [
        mp.Block(
            center=mp.Vector3(0.0, 0.0, 0.0),
            size=mp.Vector3(mp.inf, mp.inf, t_um),
            material=gan_medium,
        )
    ]
    for x_nm, y_nm in holes_nm:
        geometry.append(
            mp.Cylinder(
                center=mp.Vector3(x_nm / UM_SCALE, y_nm / UM_SCALE, 0.0),
                radius=r0_um,
                height=t_um,
                material=air_medium,
            )
        )
    return geometry, cell_size, t_um


def extract_primary_and_secondary_modes(
    harminv_probes: list[mp.Harminv],
    fcen: float,
) -> tuple[float, float, float, float]:
    """複数 Harminv プローブ結果から (lambda0_nm, Q_ideal, Q0/Q1, delta_lambda_nm) を算出する.

    改修点:
    - 物理的な減衰モード (raw_q >= MIN_HARMINV_Q > 0) を優先採用し、非物理な増大解 (Q < 0) の混入を防止。
    - 微小な数値ノイズピークを除外するためプローブ内最大振幅に対する相対振幅比 `MIN_HARMINV_AMP_RATIO` を適用。
    - 周波数許容窓を `[MIN_HARMINV_FREQ, MAX_HARMINV_FREQ]` ([1.80, 2.75] um^-1) に統一し、デッドゾーンを解消。
    """
    candidates_pos: list[tuple[float, float]] = []
    candidates_abs_fallback: list[tuple[float, float]] = []

    for probe in harminv_probes:
        modes = list(getattr(probe, "modes", []))
        if not modes:
            continue
        amps = [abs(getattr(m, "amp", 1.0)) for m in modes]
        max_amp = max(amps) if amps else 1.0
        amp_thresh = MIN_HARMINV_AMP_RATIO * max_amp

        for m, amp_val in zip(modes, amps):
            freq_attr = getattr(m, "freq", 0.0)
            freq = float(freq_attr.real if hasattr(freq_attr, "real") else freq_attr)
            raw_q = float(getattr(m, "Q", 0.0))
            err = float(abs(getattr(m, "err", getattr(m, "error", 0.0))))
            if not (MIN_HARMINV_FREQ <= freq <= MAX_HARMINV_FREQ and err <= MAX_HARMINV_ERR):
                continue
            if amp_val < amp_thresh:
                continue
            if raw_q >= MIN_HARMINV_Q:
                candidates_pos.append((freq, raw_q))
            elif abs(raw_q) >= MIN_HARMINV_Q:
                candidates_abs_fallback.append((freq, abs(raw_q)))

    candidates = candidates_pos
    if not candidates and candidates_abs_fallback:
        log_master("[HARMINV-WARN] No positive-Q modes above threshold; using |Q| fallback candidates.")
        candidates = candidates_abs_fallback

    if not candidates:
        log_master(
            f"[HARMINV-WARN] No valid modes in [{MIN_HARMINV_FREQ:.2f}, {MAX_HARMINV_FREQ:.2f}] um^-1; "
            f"returning floor Q={MIN_HARMINV_Q:.1f} at lambda0={LAMBDA0_NM:.1f}nm."
        )
        return LAMBDA0_NM, MIN_HARMINV_Q, 1.0, DEFAULT_SINGLE_MODE_DLAMBDA_NM

    # 周波数が近接する同一モードをクラスタリングし最大 Q を採用
    candidates.sort(key=lambda item: item[0])
    clustered: list[tuple[float, float]] = []
    for freq, q_val in candidates:
        if not clustered or abs(freq - clustered[-1][0]) > FREQ_CLUSTER_TOL:
            clustered.append((freq, q_val))
        else:
            prev_f, prev_q = clustered[-1]
            if q_val > prev_q:
                clustered[-1] = (freq, q_val)

    # Q 値の降順でソート（第1モード = 最大Q、第2モード = 次点Q）
    clustered.sort(key=lambda item: item[1], reverse=True)
    f0, q0 = clustered[0]
    lambda0_nm = UM_SCALE / f0

    if len(clustered) >= 2:
        f1, q1 = clustered[1]
        lambda1_nm = UM_SCALE / f1
        q0_over_q1 = q0 / max(q1, 1.0)
        delta_lambda_nm = abs(lambda0_nm - lambda1_nm)
        log_master(
            f"  [HARMINV-MODES] Mode0: f0={f0:.5f} ({lambda0_nm:.2f}nm, Q0={q0:.1f}) | "
            f"Mode1: f1={f1:.5f} ({lambda1_nm:.2f}nm, Q1={q1:.1f}) -> Q0/Q1={q0_over_q1:.2f}, dLambda={delta_lambda_nm:.2f}nm"
        )
    else:
        q0_over_q1 = DEFAULT_SINGLE_MODE_Q_RATIO
        delta_lambda_nm = DEFAULT_SINGLE_MODE_DLAMBDA_NM
        log_master(
            f"  [HARMINV-MODES] Mode0: f0={f0:.5f} ({lambda0_nm:.2f}nm, Q0={q0:.1f}) | "
            f"Mode1: none detected -> single-mode fallback Q0/Q1={q0_over_q1:.1f}, dLambda={delta_lambda_nm:.1f}nm"
        )

    return lambda0_nm, q0, q0_over_q1, delta_lambda_nm


def compute_vm_and_gamma(
    sim: mp.Simulation,
    t_um: float,
    cell_size: mp.Vector3,
    f0_meep: float | None = None,
    q_ideal: float | None = None,
    pt_core: mp.Vector3 | None = None,
) -> tuple[float, float]:
    """電界エネルギー密度分布から Vm [(lambda0/n_GaN)^3] と Gamma_GaN を積分計算する.

    改修点:
    1. 低Qモード (Q_ideal < LOW_Q_REEXCITE_THRESH) または減衰後のスラブ内残存エネルギーが枯渇している場合、
       同定された基本モード周波数 `f0_meep` の狭帯域パルスで短時間再励振してから DFT を蓄積し、
       200 Meep 時間減衰後の数値ノイズ支配を防止する。
    2. スラブ領域 (`slab_vol`) と全物理領域 (`phys_vol`) の双方で `f0_meep` の単一周波数 DFT 電界を積分し、
       クラッドエネルギー比 `clad_ratio` も同一周波数 `f0_meep` の DFT 場から一貫算出する。
    """
    phys_vol = mp.Volume(
        center=mp.Vector3(0.0, 0.0, 0.0),
        size=mp.Vector3(
            cell_size.x - 2.0 * PML_THICKNESS_UM,
            cell_size.y - 2.0 * PML_THICKNESS_UM,
            cell_size.z - 2.0 * PML_THICKNESS_UM,
        ),
    )
    slab_vol = mp.Volume(
        center=mp.Vector3(0.0, 0.0, 0.0),
        size=mp.Vector3(
            cell_size.x - 2.0 * PML_THICKNESS_UM,
            cell_size.y - 2.0 * PML_THICKNESS_UM,
            t_um,
        ),
    )

    eps_arr = np.asarray(sim.get_array(vol=slab_vol, component=mp.Dielectric))

    ex_arr = None
    ey_arr = None
    ez_arr = None
    clad_ratio_dft: float | None = None

    if f0_meep is not None and MIN_HARMINV_FREQ <= f0_meep <= MAX_HARMINV_FREQ:
        try:
            slab_e_now = float(sim.electric_energy_in_box(box=slab_vol))
            need_reexcite = (q_ideal is not None and q_ideal < LOW_Q_REEXCITE_THRESH) or (slab_e_now < 1e-10)
            if need_reexcite and pt_core is not None:
                df_re = max(0.04 * f0_meep, f0_meep / max(q_ideal or 50.0, MIN_HARMINV_Q))
                log_master(
                    f"  [DFT-REEXCITE] Low residual field (Q0={q_ideal or 0.0:.1f}, E_slab={slab_e_now:.2e}); "
                    f"re-exciting narrowband source at f0={f0_meep:.4f} (df={df_re:.4f})"
                )
                sim.change_sources(
                    [
                        mp.Source(
                            mp.GaussianSource(frequency=f0_meep, fwidth=df_re, start_time=sim.meep_time()),
                            component=mp.Hz,
                            center=pt_core,
                            amplitude=1.0,
                        )
                    ]
                )

            dft_slab = sim.add_dft_fields([mp.Ex, mp.Ey, mp.Ez], f0_meep, 0.0, 1, where=slab_vol)
            dft_phys = sim.add_dft_fields([mp.Ex, mp.Ey, mp.Ez], f0_meep, 0.0, 1, where=phys_vol)
            sim.run(until=DFT_ACCUM_TIME_MEEP)

            ex_arr = np.asarray(sim.get_dft_array(dft_slab, mp.Ex, 0))
            ey_arr = np.asarray(sim.get_dft_array(dft_slab, mp.Ey, 0))
            ez_arr = np.asarray(sim.get_dft_array(dft_slab, mp.Ez, 0))

            # 全物理領域の単一周波数 DFT から上下空気クラッドを含むエネルギー比 clad_ratio を一貫算出
            eps_phys = np.asarray(sim.get_array(vol=phys_vol, component=mp.Dielectric))
            ex_p = np.asarray(sim.get_dft_array(dft_phys, mp.Ex, 0))
            ey_p = np.asarray(sim.get_dft_array(dft_phys, mp.Ey, 0))
            ez_p = np.asarray(sim.get_dft_array(dft_phys, mp.Ez, 0))
            if eps_phys.shape == ex_p.shape and eps_arr.shape == ex_arr.shape:
                u_slab_raw = float(
                    np.sum(0.5 * eps_arr * (np.abs(ex_arr) ** 2 + np.abs(ey_arr) ** 2 + np.abs(ez_arr) ** 2))
                )
                u_phys_raw = float(
                    np.sum(0.5 * eps_phys * (np.abs(ex_p) ** 2 + np.abs(ey_p) ** 2 + np.abs(ez_p) ** 2))
                )
                dv_slab = (
                    (slab_vol.size.x / max(eps_arr.shape[0], 1))
                    * (slab_vol.size.y / max(eps_arr.shape[1], 1))
                    * (slab_vol.size.z / max(eps_arr.shape[2], 1))
                )
                dv_phys = (
                    (phys_vol.size.x / max(eps_phys.shape[0], 1))
                    * (phys_vol.size.y / max(eps_phys.shape[1], 1))
                    * (phys_vol.size.z / max(eps_phys.shape[2], 1))
                )
                if u_slab_raw * dv_slab > 1e-18:
                    clad_ratio_dft = (u_phys_raw * dv_phys) / (u_slab_raw * dv_slab)
        except Exception as exc:
            log_master(f"[DFT-INFO] Fallback to instantaneous fields (reason: {exc})")
            ex_arr = None

    if ex_arr is None or ey_arr is None or ez_arr is None or ex_arr.shape != eps_arr.shape:
        ex_arr = np.asarray(sim.get_array(vol=slab_vol, component=mp.Ex))
        ey_arr = np.asarray(sim.get_array(vol=slab_vol, component=mp.Ey))
        ez_arr = np.asarray(sim.get_array(vol=slab_vol, component=mp.Ez))

    e_sq = np.abs(ex_arr) ** 2 + np.abs(ey_arr) ** 2 + np.abs(ez_arr) ** 2
    u_density = 0.5 * eps_arr * e_sq

    # スラブ領域内のボクセル体積要素 dV [um^3]
    nx, ny, nz = max(u_density.shape[0], 1), max(u_density.shape[1], 1), max(u_density.shape[2], 1)
    dv_um3 = (slab_vol.size.x / nx) * (slab_vol.size.y / ny) * (slab_vol.size.z / nz)

    max_u = float(np.max(u_density)) if u_density.size > 0 else 0.0
    total_u_slab = float(np.sum(u_density)) * dv_um3
    gan_mask = eps_arr > 0.5 * (N_GAN**2 + N_AIR**2)
    gan_u_slab = float(np.sum(u_density[gan_mask])) * dv_um3

    # 全領域エネルギー（上下空気クラッド分を補正: DFT クラッド比を優先し、未取得時のみ瞬間場ボックス比へフォールバック）
    if clad_ratio_dft is not None and math.isfinite(clad_ratio_dft):
        clad_ratio = clad_ratio_dft
    else:
        total_energy = float(sim.electric_energy_in_box(box=phys_vol))
        slab_box_energy = float(sim.electric_energy_in_box(box=slab_vol))
        clad_ratio = total_energy / max(slab_box_energy, 1e-18) if slab_box_energy > 0 else 1.08
    clad_ratio = min(max(clad_ratio, 1.0), 1.35)
    total_u_all = total_u_slab * clad_ratio
    vm_um3 = total_u_all / max(max_u, 1e-18)

    cubic_norm_um3 = ((LAMBDA0_NM / UM_SCALE) / N_GAN) ** 3
    vm_norm = vm_um3 / cubic_norm_um3
    gamma_gan = min(max(gan_u_slab / max(total_u_all, 1e-18), 0.0), 1.0)

    cleanup_h5_files(RESULTS_DIR)
    return vm_norm, gamma_gan


def run_single_fdtd(
    entry: dict[str, Any],
    resolution: int,
    use_mpb: bool = False,
) -> dict[str, Any]:
    """1件の設計に対して FDTD を実行し、全物理量辞書を返す.

    案A (Plan A): デフォルトは `use_mpb=False` とし、全設計でターゲット周波数 `FREQ0_MEEP = 2.2727 um^-1`
    (lambda0 = 440.0 nm) を中心に一貫励振する。
    """
    t_start = time.time()
    design_id = str(entry["design_id"])
    cavity = entry["cavity"]
    a_nm = float(entry["a_nm"])
    r0_nm = float(entry["r0_nm"])
    t_nm = float(entry["t_nm"])

    fcen = identify_band_edge_mpb(a_nm, r0_nm, t_nm) if use_mpb else FREQ0_MEEP
    df = DF_FRAC_DEFAULT * fcen

    geometry, cell_size, t_um = build_meep_geometry(cavity)

    # 非対称な2点に励振源と Harminv プローブを配置し基本・高次モードを漏れなく捕捉
    pt_core = mp.Vector3(0.07 * (a_nm / UM_SCALE), 0.05 * (a_nm / UM_SCALE), 0.0)
    pt_ring = mp.Vector3(1.15 * (a_nm / UM_SCALE), 0.42 * (a_nm / UM_SCALE), 0.0)

    sources = [
        mp.Source(
            mp.GaussianSource(frequency=fcen, fwidth=df),
            component=mp.Hz,
            center=pt_core,
            amplitude=1.0,
        ),
        mp.Source(
            mp.GaussianSource(frequency=fcen, fwidth=df),
            component=mp.Hz,
            center=pt_ring,
            amplitude=0.45,
        ),
    ]

    # Z 方向偶対称（TE-like モード）を利用して計算量を半減
    symmetries = [mp.Mirror(mp.Z, phase=1)]

    sim = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources,
        boundary_layers=[mp.PML(PML_THICKNESS_UM)],
        symmetries=symmetries,
        resolution=resolution,
    )

    h_core = mp.Harminv(mp.Hz, pt_core, fcen, df)
    h_ring = mp.Harminv(mp.Hz, pt_ring, fcen, df)

    src_cutoff = float(sim.sources[0].src.cutoff) / df if df > 0 else 30.0
    total_sim_time = src_cutoff + DECAY_TIME_MEEP

    log_master(
        f"[FDTD-START] design={design_id} | res={resolution} px/um | fcen={fcen:.4f} "
        f"(use_mpb={use_mpb}) | total_t={total_sim_time:.1f}"
    )

    # パルス終了後に Harminv を減衰全区間 (DECAY_TIME_MEEP) にわたって連続記録する
    sim.run(
        mp.after_sources(h_core),
        mp.after_sources(h_ring),
        until_after_sources=DECAY_TIME_MEEP,
    )
    log_master(f"  [{design_id}] Decay progress: 100% completed (full {DECAY_TIME_MEEP:.1f} Meep time recorded)")

    lambda0_nm, q_ideal, q0_over_q1, delta_lambda_nm = extract_primary_and_secondary_modes(
        [h_core, h_ring], fcen
    )
    f0_meep = UM_SCALE / lambda0_nm if lambda0_nm > 0 else fcen
    vm_fdtd, gamma_fdtd = compute_vm_and_gamma(
        sim, t_um, cell_size, f0_meep=f0_meep, q_ideal=q_ideal, pt_core=pt_core
    )
    runtime_min = (time.time() - t_start) / 60.0

    log_master(
        f"[FDTD-DONE]  design={design_id} | Q_ideal={q_ideal:.1f} | Vm={vm_fdtd:.4f} "
        f"| Q0/Q1={q0_over_q1:.2f} | Gamma={gamma_fdtd:.4f} | dLambda={delta_lambda_nm:.2f}nm "
        f"| time={runtime_min:.2f}min"
    )

    return {
        "design_id": design_id,
        "source": entry["source"],
        "a_nm": round(a_nm, 2),
        "r0_nm": round(r0_nm, 2),
        "t_nm": round(t_nm, 2),
        "n_holes": int(entry["n_holes"]),
        "holdout": bool(entry["holdout"]),
        "Q_ideal_fdtd": round(q_ideal, 2),
        "Vm_fdtd": round(vm_fdtd, 4),
        "Q0_over_Q1_fdtd": round(q0_over_q1, 3),
        "Gamma_fdtd": round(gamma_fdtd, 4),
        "delta_lambda_fdtd": round(delta_lambda_nm, 3),
        "fdtd_resolution": int(resolution),
        "fdtd_runtime_min": round(runtime_min, 3),
        "notes": str(entry["notes"]),
    }


def write_csv_master(path: Path, fieldnames: list[str], rows: list[dict[str, Any]], append: bool = False) -> None:
    """MPI マスタープロセスのみ CSV を書き出す."""
    if not mp.am_master():
        return
    mode = "a" if (append and path.is_file()) else "w"
    write_header = mode == "w"
    with path.open(mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in fieldnames})


def main() -> None:
    parser = argparse.ArgumentParser(description="EAT FDTD Validation Pool Harness Driver")
    parser.add_argument("--resolution", type=int, default=DEFAULT_RESOLUTION, help="FDTD resolution [px/um]")
    parser.add_argument("--design-id", type=str, default="", help="Run only a specific design_id")
    parser.add_argument("--convergence", action="store_true", help="Run resolution convergence study on anchor design")
    parser.add_argument(
        "--robust",
        action="store_true",
        help="Optional: measure Q_robust on anchor/target design (strictly limited to sigma=3nm, max 3 seeds)",
    )
    parser.add_argument("--robust-seeds", type=int, default=MAX_ROBUST_SEEDS, help="Number of seeds for --robust (<=3)")
    parser.add_argument(
        "--use-mpb",
        action="store_true",
        help="Optional: use MPB K-point band-edge pre-identification instead of fixed target FREQ0_MEEP=2.2727 um^-1",
    )
    parser.add_argument(
        "--skip-mpb",
        action="store_true",
        help="Backwards-compatible flag: keep fixed target frequency FREQ0_MEEP=2.2727 um^-1 (default under Plan A)",
    )
    args = parser.parse_args()
    use_mpb = bool(args.use_mpb and not args.skip_mpb)

    pool_entries = get_validation_designs()

    if args.convergence:
        anchor = next((e for e in pool_entries if e["design_id"] == ANCHOR_DESIGN_ID), pool_entries[0])
        conv_rows: list[dict[str, Any]] = []
        for res in CONVERGENCE_RESOLUTIONS:
            res_dict = run_single_fdtd(anchor, resolution=res, use_mpb=use_mpb)
            res_dict["notes"] = f"convergence_study_res{res}"
            conv_rows.append(res_dict)
        write_csv_master(SUMMARY_CSV_PATH, POOL_COLUMNS, conv_rows, append=False)
        log_master(f"[CONVERGENCE] Saved {len(conv_rows)} rows to {SUMMARY_CSV_PATH}")
        return

    if args.design_id:
        pool_entries = [e for e in pool_entries if e["design_id"] == args.design_id]
        if not pool_entries:
            raise ValueError(f"Specified design_id '{args.design_id}' not found in validation pool.")

    results: list[dict[str, Any]] = []
    for entry in pool_entries:
        row = run_single_fdtd(entry, resolution=args.resolution, use_mpb=use_mpb)
        if args.robust:
            # Q_robust の実測は任意機能とし、行う場合は sigma=3 nm・最大 3 seed に厳格限定する
            n_seeds = min(max(args.robust_seeds, 1), MAX_ROBUST_SEEDS)
            q_pert_list: list[float] = []
            for s_idx in range(n_seeds):
                seed_val = ROBUST_SEED_BASE + s_idx
                pert_cav = apply_position_perturbation(
                    entry["cavity"], sigma_nm=ROBUST_SIGMA_NM, seed=seed_val
                )
                pert_entry = dict(entry)
                pert_entry["design_id"] = f"{entry['design_id']}_rob_s{seed_val}"
                pert_entry["cavity"] = pert_cav
                pert_res = run_single_fdtd(pert_entry, resolution=args.resolution, use_mpb=False)
                q_pert_list.append(float(pert_res["Q_ideal_fdtd"]))
            q_robust_mean = sum(q_pert_list) / len(q_pert_list)
            row["notes"] = f"{row['notes']} | Q_robust(sigma=3nm,n={n_seeds})={q_robust_mean:.1f}"
        results.append(row)

    write_csv_master(SUMMARY_CSV_PATH, POOL_COLUMNS, results, append=False)
    write_csv_master(POOL_CSV_PATH, POOL_COLUMNS, results, append=bool(args.design_id))
    log_master(f"[COMPLETE] Wrote {len(results)} records to {POOL_CSV_PATH} and {SUMMARY_CSV_PATH}")


if __name__ == "__main__":
    main()
