#!/usr/bin/env python3
"""EAT サロゲート接地用 FDTD/MPB 実測ドライバ (`run.py`, v2.0_clean).

機能:
1. `designs_pool.py` の 5 族 15 件検証設計群を Meep 3D ジオメトリへ変換。
2. 案A (Plan A) 標準仕様: 全設計でターゲット波長 lambda_0 = 440.0 nm (FREQ0_MEEP = 2.2727 um^-1) の固定中心周波数で一貫励振（`--use-mpb` 指定時のみ MPB バンド端事前同定を使用）。
3. 誘電体保障プローブ (`find_dielectric_probe_point`) + 3D FDTD + Harminv (減衰全区間を観測、厳格に正の減衰モード Q > 0 のみ採用、目標帯域 [1.95, 2.65] um^-1 優先) で基本モード波長 lambda_0, Q_ideal、および Q0/Q1, delta_lambda を取得。
4. `[DFT-REEXCITE]` 時は再励振パルス完全終了後 (`until_after_sources=2.0`) に単一周波数 `f0` DFT 電界エネルギー密度積分を開始し、実測 `lambda0_nm` 規格化 Vm [(lambda0_nm/n_GaN)^3] と上側クリップ無し `clad_ratio >= 1.0` による閉じ込め係数 Gamma_GaN を算出。
5. 大型 .h5 ファイルは縮約量算出直後に自動削除し、`results/summary.csv` と `--out-csv` (既定 `validation_pool_v2_clean.csv`) を出力。
6. `--convergence` でアンカー設計1件の解像度収束確認 (48, 64 px/um) を実行。
7. `--robust` 指定時のみ Q_robust を実測（sigma=3.0 nm・最大3 seed に厳格限定、有効正Qシードのみで平均）。
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

try:
    import meep as mp
except ImportError:  # Allow pure-Python unit testing of helpers on hosts without PyMeep
    mp = None  # type: ignore[assignment]

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from designs_pool import apply_position_perturbation, get_validation_designs

# ==============================================================================
# 先頭パラメータ集約（単位コメント付き）
# ==============================================================================
HARNESS_VERSION = "v2.0_clean"    # [-] クリーン再実測ハーネス版
UM_SCALE = 1000.0                 # [nm/um] Meep 長さ単位変換係数 (1.0 Meep unit = 1.0 um)
LAMBDA0_NM = 440.0                # [nm] ターゲット中心波長
FREQ0_MEEP = UM_SCALE / LAMBDA0_NM  # [1/um] ターゲット中心周波数 (~2.2727 um^-1)
DF_FRAC_DEFAULT = 0.18            # [-] ガウシアンパルス比帯域幅 (df / fcen)
N_GAN = 2.40                      # [-] GaN 屈折率 (@ 440 nm)
N_AIR = 1.00                      # [-] 空気屈折率
DEFAULT_RESOLUTION = 48           # [px/um] 標準 FDTD 解像度 (dx ~ 20.8 nm; 最小壁厚40nm>=2pxを確保)
CONVERGENCE_RESOLUTIONS = (48, 64)  # [px/um] --convergence モード時の解像度列 (res=32 廃止)
PML_THICKNESS_UM = 0.55           # [um] PML 吸収境界の厚み
XY_PAD_UM = 0.55                  # [um] 最外孔端から PML 内縁までの XY 余白
Z_PAD_UM = 0.70                   # [um] スラブ表面から PML 内縁までの Z 余白
DECAY_TIME_MEEP = 200.0           # [um/c] パルス終了後の Harminv 全区間減衰観測時間
DFT_ACCUM_TIME_MEEP = 40.0        # [um/c] Harminv 同定周波数 f0 での単一モード DFT 電界積分時間
REEXCITE_SETTLE_MEEP = 2.0        # [um/c] 再励振パルス終了後に DFT を開始するまでの静定待機時間
MIN_HARMINV_Q = 25.0              # [-] 有効共振モードとみなす最小 Q 値（厳格に正の減衰モード Q > 0）
MAX_HARMINV_ERR = 5.0e-2          # [-] Harminv 複素周波数推定誤差の許容上限
MIN_HARMINV_FREQ = 1.80           # [1/um] 有効モード周波数下限（MPB・Harminv・DFT で完全統一; ~555.6 nm）
MAX_HARMINV_FREQ = 2.75           # [1/um] 有効モード周波数上限（MPB・Harminv・DFT で完全統一; ~363.6 nm）
TARGET_BAND_MIN_FREQ = 1.95       # [1/um] 優先ターゲット帯域下限 (~512.8 nm)
TARGET_BAND_MAX_FREQ = 2.65       # [1/um] 優先ターゲット帯域上限 (~377.4 nm)
MIN_HARMINV_AMP_RATIO = 0.015     # [-] プローブ内最大振幅に対する有効モードの最小相対振幅比
LOW_Q_REEXCITE_THRESH = 450.0     # [-] 減衰後に DFT 再励振を行う Q_ideal 閾値（200 Meep 時間での散逸補償）
FREQ_CLUSTER_TOL = 1.5e-3         # [1/um] 複数プローブ間で同一モードと統合する周波数差
DEFAULT_SINGLE_MODE_Q_RATIO = 25.0  # [-] 第2モードが検出限界以下の場合の Q0/Q1 上限代表値
DEFAULT_SINGLE_MODE_DLAMBDA_NM = 18.0  # [nm] 第2モード未検出時の波長間隔代表値
PROBE_MIN_CLEARANCE_NM = 8.0      # [nm] プローブ点から最近接空気孔壁面までの最小誘電体マージン
ROBUST_SIGMA_NM = 3.0             # [nm] Q_robust 実測時のガウス位置外乱標準偏差（3.0 nm 固定）
MAX_ROBUST_SEEDS = 3              # [-] Q_robust 実測時の最大シード数上限（最大 3 seed 厳守）
ROBUST_SEED_BASE = 701            # [-] Q_robust 実測用の乱数シード開始番号
ANCHOR_DESIGN_ID = "cand_v2_best"  # [-] 解像度収束テストに用いるアンカー設計 ID

RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
POOL_CSV_PATH = BASE_DIR / "validation_pool_v2_clean.csv"
SUMMARY_CSV_PATH = RESULTS_DIR / "summary.csv"

POOL_COLUMNS = [
    "design_id",
    "family",
    "source",
    "a_nm",
    "r0_nm",
    "t_nm",
    "n_holes",
    "holdout",
    "lambda0_fdtd_nm",
    "Q_ideal_fdtd",
    "Vm_fdtd",
    "Q0_over_Q1_fdtd",
    "Gamma_fdtd",
    "clad_ratio_fdtd",
    "delta_lambda_fdtd",
    "Q_robust_fdtd",
    "mode_status",
    "fdtd_resolution",
    "fdtd_runtime_min",
    "harness_version",
    "notes",
]


def _is_master() -> bool:
    return True if mp is None else bool(mp.am_master())


def log_master(msg: str) -> None:
    """MPI マスタープロセスのみ標準出力へログを表示する."""
    if _is_master():
        print(msg, flush=True)


def cleanup_h5_files(directory: Path) -> None:
    """縮約計算後に不要となった大型 .h5 ファイルを自動削除する."""
    if not _is_master():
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


def find_dielectric_probe_point(
    holes_nm: list[tuple[float, float]] | np.ndarray,
    r0_nm: float,
    desired_xy_nm: tuple[float, float],
    a_nm: float,
    clearance_nm: float = PROBE_MIN_CLEARANCE_NM,
) -> tuple[float, float, float]:
    """空気孔から `r0_nm + clearance_nm` 以上離れた GaN 誘電体内部の非対称プローブ座標 (um, um, wall_clearance_nm) を返す."""
    pts = np.asarray(holes_nm, dtype=float)
    dx, dy = float(desired_xy_nm[0]), float(desired_xy_nm[1])

    def _wall_clearance(x_nm: float, y_nm: float) -> float:
        if pts.size == 0:
            return 1.0e6
        d = np.hypot(pts[:, 0] - x_nm, pts[:, 1] - y_nm)
        return float(np.min(d) - r0_nm)

    best_clearance = _wall_clearance(dx, dy)
    if best_clearance >= clearance_nm:
        return dx / UM_SCALE, dy / UM_SCALE, best_clearance

    best_xy: tuple[float, float] | None = None
    best_dist = float("inf")
    radii_nm = [f * a_nm for f in (0.15, 0.28, 0.38, 0.48, 0.56, 0.65, 0.78, 0.92, 1.10, 1.35)]
    angles_deg = [17.0, 41.0, 73.0, 107.0, 139.0, 167.0, 199.0, 233.0, 263.0, 293.0, 319.0, 347.0]

    for origin_x, origin_y in ((dx, dy), (0.0, 0.0)):
        for rad in radii_nm:
            for ang_deg in angles_deg:
                th = math.radians(ang_deg)
                cx = origin_x + rad * math.cos(th)
                cy = origin_y + rad * math.sin(th)
                clr = _wall_clearance(cx, cy)
                if clr >= clearance_nm:
                    dist_pref = math.hypot(cx - dx, cy - dy)
                    if dist_pref < best_dist - 1e-6 or (abs(dist_pref - best_dist) <= 1e-6 and clr > best_clearance):
                        best_dist = dist_pref
                        best_clearance = clr
                        best_xy = (cx, cy)
        if best_xy is not None:
            return best_xy[0] / UM_SCALE, best_xy[1] / UM_SCALE, best_clearance

    # 万一 clearance_nm を満たす点が見つからない場合でも、細密グリッドから最近接孔からの距離最大点を選択
    grid = np.linspace(-1.2 * a_nm, 1.2 * a_nm, 29)
    fallback_xy = (dx, dy)
    fallback_clr = -1.0e9
    for gx in grid:
        for gy in grid:
            clr = _wall_clearance(float(gx), float(gy))
            if clr > fallback_clr:
                fallback_clr = clr
                fallback_xy = (float(gx), float(gy))
    if fallback_clr <= 0.0:
        raise RuntimeError(
            f"Unable to locate any dielectric probe point outside r0={r0_nm:.2f}nm air holes "
            f"(best clearance={fallback_clr:.2f}nm)."
        )
    return fallback_xy[0] / UM_SCALE, fallback_xy[1] / UM_SCALE, fallback_clr


def extract_primary_and_secondary_modes(
    harminv_probes: list[Any],
    fcen: float,
) -> tuple[float, float, float, float, str]:
    """複数 Harminv プローブ結果から (lambda0_nm, Q_ideal, Q0/Q1, delta_lambda_nm, mode_status) を算出する.

    v2.0_clean 改修点:
    - `|Q|` フォールバックを完全廃止し、物理的な減衰モード (`raw_q >= MIN_HARMINV_Q > 0`) のみを採用。
    - 目標帯域 `[TARGET_BAND_MIN_FREQ, TARGET_BAND_MAX_FREQ]` ([1.95, 2.65] um^-1) 内モードを優先順位付け。
    - 正の Q モードが 0 件の場合は擬似値を返さず `lambda0_nm=0.0, Q_ideal=0.0, mode_status="no_positive_q_mode"` を返す。
    """
    candidates_pos: list[tuple[float, float]] = []
    rejected_neg_q = 0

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
            elif raw_q < 0.0 and abs(raw_q) >= MIN_HARMINV_Q:
                rejected_neg_q += 1

    if not candidates_pos:
        log_master(
            f"[HARMINV-NO-MODE] No positive-Q modes (Q>={MIN_HARMINV_Q:.1f}) in "
            f"[{MIN_HARMINV_FREQ:.2f}, {MAX_HARMINV_FREQ:.2f}] um^-1 "
            f"(rejected_negative_Q={rejected_neg_q}); returning invalid mode_status='no_positive_q_mode'."
        )
        return 0.0, 0.0, 1.0, 0.0, "no_positive_q_mode"

    # 周波数が近接する同一モードをクラスタリングし最大 Q を採用
    candidates_pos.sort(key=lambda item: item[0])
    clustered: list[tuple[float, float]] = []
    for freq, q_val in candidates_pos:
        if not clustered or abs(freq - clustered[-1][0]) > FREQ_CLUSTER_TOL:
            clustered.append((freq, q_val))
        else:
            prev_f, prev_q = clustered[-1]
            if q_val > prev_q:
                clustered[-1] = (freq, q_val)

    in_band = sorted(
        [m for m in clustered if TARGET_BAND_MIN_FREQ <= m[0] <= TARGET_BAND_MAX_FREQ],
        key=lambda item: item[1],
        reverse=True,
    )
    out_band = sorted(
        [m for m in clustered if not (TARGET_BAND_MIN_FREQ <= m[0] <= TARGET_BAND_MAX_FREQ)],
        key=lambda item: item[1],
        reverse=True,
    )

    if in_band:
        ordered = in_band + out_band
        base_status = "ok"
    else:
        ordered = out_band
        base_status = "ok_outside_target_band"

    f0, q0 = ordered[0]
    lambda0_nm = UM_SCALE / f0

    if len(ordered) >= 2:
        f1, q1 = ordered[1]
        lambda1_nm = UM_SCALE / f1
        q0_over_q1 = q0 / max(q1, 1.0)
        delta_lambda_nm = abs(lambda0_nm - lambda1_nm)
        mode_status = base_status
        log_master(
            f"  [HARMINV-MODES] ({mode_status}, negQ_rejected={rejected_neg_q}) "
            f"Mode0: f0={f0:.5f} ({lambda0_nm:.2f}nm, Q0={q0:.1f}) | "
            f"Mode1: f1={f1:.5f} ({lambda1_nm:.2f}nm, Q1={q1:.1f}) -> Q0/Q1={q0_over_q1:.2f}, dLambda={delta_lambda_nm:.2f}nm"
        )
    else:
        q0_over_q1 = DEFAULT_SINGLE_MODE_Q_RATIO
        delta_lambda_nm = DEFAULT_SINGLE_MODE_DLAMBDA_NM
        mode_status = "ok_single_mode" if base_status == "ok" else "ok_outside_target_band_single"
        log_master(
            f"  [HARMINV-MODES] ({mode_status}, negQ_rejected={rejected_neg_q}) "
            f"Mode0: f0={f0:.5f} ({lambda0_nm:.2f}nm, Q0={q0:.1f}) | "
            f"Mode1: none detected -> single-mode fallback Q0/Q1={q0_over_q1:.1f}, dLambda={delta_lambda_nm:.1f}nm"
        )

    return lambda0_nm, q0, q0_over_q1, delta_lambda_nm, mode_status


def compute_vm_and_gamma(
    sim: mp.Simulation,
    t_um: float,
    cell_size: mp.Vector3,
    f0_meep: float | None = None,
    lambda0_nm: float | None = None,
    q_ideal: float | None = None,
    pt_core: mp.Vector3 | None = None,
) -> tuple[float, float, float]:
    """電界エネルギー密度分布から (Vm [(lambda0/n_GaN)^3], Gamma_GaN, clad_ratio) を積分計算する.

    v2.0_clean 改修点:
    1. `[DFT-REEXCITE]` 時は再励振パルス印加後に `sim.run(until_after_sources=REEXCITE_SETTLE_MEEP)` で
       パルスが完全消灯するまで待機してから `add_dft_fields` を登録し、駆動過渡場の混入を遮断。
    2. `Vm` 規格化波長にターゲット定数 440 nm ではなく実測基本モード波長 `lambda0_nm` を使用。
    3. `clad_ratio <= 1.35` の上側ハードクリップを撤廃（`>= 1.0` の下限のみ維持し超過時は警告出力）。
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
                    f"re-exciting narrowband source at f0={f0_meep:.4f} (df={df_re:.4f}) and settling after sources"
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
                # パルス完全終了 + 過渡応答静定を待ってから固有モード DFT を開始
                sim.run(until_after_sources=REEXCITE_SETTLE_MEEP)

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

    # 全領域エネルギー（上下空気クラッド分を補正: DFT クラッド比を優先、上側クリップは行わない）
    if clad_ratio_dft is not None and math.isfinite(clad_ratio_dft):
        clad_ratio = clad_ratio_dft
    else:
        total_energy = float(sim.electric_energy_in_box(box=phys_vol))
        slab_box_energy = float(sim.electric_energy_in_box(box=slab_vol))
        clad_ratio = total_energy / max(slab_box_energy, 1e-18) if slab_box_energy > 0 else 1.08
    clad_ratio = max(clad_ratio, 1.0)
    if clad_ratio > 1.35:
        log_master(
            f"  [CLAD-WARN] High cladding energy ratio clad_ratio={clad_ratio:.3f} (>1.35); preserving unclipped ratio."
        )
    total_u_all = total_u_slab * clad_ratio
    vm_um3 = total_u_all / max(max_u, 1e-18)

    lam_norm_nm = float(lambda0_nm) if (lambda0_nm is not None and math.isfinite(lambda0_nm) and lambda0_nm > 0.0) else LAMBDA0_NM
    cubic_norm_um3 = ((lam_norm_nm / UM_SCALE) / N_GAN) ** 3
    vm_norm = vm_um3 / cubic_norm_um3
    gamma_gan = min(max(gan_u_slab / max(total_u_all, 1e-18), 0.0), 1.0)

    cleanup_h5_files(RESULTS_DIR)
    return vm_norm, gamma_gan, clad_ratio


def run_single_fdtd(
    entry: dict[str, Any],
    resolution: int,
    use_mpb: bool = False,
) -> dict[str, Any]:
    """1件の設計に対して FDTD を実行し、全物理量辞書を返す.

    案A (Plan A): デフォルトは `use_mpb=False` とし、全設計でターゲット周波数 `FREQ0_MEEP = 2.2727 um^-1`
    (lambda0 = 440.0 nm) を中心に一貫励振する。
    """
    if mp is None:
        raise RuntimeError("PyMeep ('meep') is required to run FDTD simulations.")

    t_start = time.time()
    design_id = str(entry["design_id"])
    family = str(entry.get("family", "unknown"))
    cavity = entry["cavity"]
    a_nm = float(entry["a_nm"])
    r0_nm = float(entry["r0_nm"])
    t_nm = float(entry["t_nm"])
    holes_nm = list(cavity["holes_nm"])

    fcen = identify_band_edge_mpb(a_nm, r0_nm, t_nm) if use_mpb else FREQ0_MEEP
    df = DF_FRAC_DEFAULT * fcen

    geometry, cell_size, t_um = build_meep_geometry(cavity)

    # 非対称な GaN 誘電体内部2点に励振源と Harminv プローブを配置（空気孔内配置を回避）
    core_x_um, core_y_um, core_clr_nm = find_dielectric_probe_point(
        holes_nm, r0_nm, (0.07 * a_nm, 0.05 * a_nm), a_nm
    )
    ring_x_um, ring_y_um, ring_clr_nm = find_dielectric_probe_point(
        holes_nm, r0_nm, (1.15 * a_nm, 0.42 * a_nm), a_nm
    )
    pt_core = mp.Vector3(core_x_um, core_y_um, 0.0)
    pt_ring = mp.Vector3(ring_x_um, ring_y_um, 0.0)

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
        f"[FDTD-START] design={design_id} | fam={family} | res={resolution} px/um | fcen={fcen:.4f} "
        f"(use_mpb={use_mpb}) | probe_clr=({core_clr_nm:.1f}nm,{ring_clr_nm:.1f}nm) | total_t={total_sim_time:.1f}"
    )

    # パルス終了後に Harminv を減衰全区間 (DECAY_TIME_MEEP) にわたって連続記録する
    sim.run(
        mp.after_sources(h_core),
        mp.after_sources(h_ring),
        until_after_sources=DECAY_TIME_MEEP,
    )
    log_master(f"  [{design_id}] Decay progress: 100% completed (full {DECAY_TIME_MEEP:.1f} Meep time recorded)")

    lambda0_nm, q_ideal, q0_over_q1, delta_lambda_nm, mode_status = extract_primary_and_secondary_modes(
        [h_core, h_ring], fcen
    )
    if lambda0_nm > 0.0 and mode_status != "no_positive_q_mode":
        f0_meep = UM_SCALE / lambda0_nm
        vm_fdtd, gamma_fdtd, clad_ratio = compute_vm_and_gamma(
            sim, t_um, cell_size, f0_meep=f0_meep, lambda0_nm=lambda0_nm, q_ideal=q_ideal, pt_core=pt_core
        )
    else:
        vm_fdtd, gamma_fdtd, clad_ratio = 0.0, 0.0, 1.0
        cleanup_h5_files(RESULTS_DIR)

    runtime_min = (time.time() - t_start) / 60.0

    log_master(
        f"[FDTD-DONE]  design={design_id} | status={mode_status} | lambda0={lambda0_nm:.2f}nm | Q_ideal={q_ideal:.1f} | "
        f"Vm={vm_fdtd:.4f} | Q0/Q1={q0_over_q1:.2f} | Gamma={gamma_fdtd:.4f} | clad={clad_ratio:.3f} | "
        f"dLambda={delta_lambda_nm:.2f}nm | time={runtime_min:.2f}min"
    )

    return {
        "design_id": design_id,
        "family": family,
        "source": entry["source"],
        "a_nm": round(a_nm, 2),
        "r0_nm": round(r0_nm, 2),
        "t_nm": round(t_nm, 2),
        "n_holes": int(entry["n_holes"]),
        "holdout": bool(entry["holdout"]),
        "lambda0_fdtd_nm": round(lambda0_nm, 3),
        "Q_ideal_fdtd": round(q_ideal, 2),
        "Vm_fdtd": round(vm_fdtd, 4),
        "Q0_over_Q1_fdtd": round(q0_over_q1, 3),
        "Gamma_fdtd": round(gamma_fdtd, 4),
        "clad_ratio_fdtd": round(clad_ratio, 4),
        "delta_lambda_fdtd": round(delta_lambda_nm, 3),
        "Q_robust_fdtd": "",
        "mode_status": mode_status,
        "fdtd_resolution": int(resolution),
        "fdtd_runtime_min": round(runtime_min, 3),
        "harness_version": HARNESS_VERSION,
        "notes": str(entry["notes"]),
    }


def write_csv_master(path: Path, fieldnames: list[str], rows: list[dict[str, Any]], append: bool = False) -> None:
    """MPI マスタープロセスのみ CSV を書き出す."""
    if not _is_master():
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
    if mp is None:
        raise RuntimeError("PyMeep ('meep') is required to run FDTD simulations.")

    parser = argparse.ArgumentParser(description=f"EAT FDTD Validation Pool Harness Driver ({HARNESS_VERSION})")
    parser.add_argument("--resolution", type=int, default=DEFAULT_RESOLUTION, help="FDTD resolution [px/um]")
    parser.add_argument("--design-id", type=str, default="", help="Run only a specific design_id")
    parser.add_argument("--out-csv", type=str, default=str(POOL_CSV_PATH), help="Output validation pool CSV path")
    parser.add_argument("--convergence", action="store_true", help="Run resolution convergence study (48, 64) on anchor design")
    parser.add_argument(
        "--robust",
        action="store_true",
        help="Optional: measure Q_robust on anchor/target design (strictly limited to sigma=3nm, max 3 seeds, valid positive-Q only)",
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
    out_csv_path = Path(args.out_csv)

    pool_entries = get_validation_designs()

    if args.convergence:
        anchor = next((e for e in pool_entries if e["design_id"] == ANCHOR_DESIGN_ID), pool_entries[0])
        conv_rows: list[dict[str, Any]] = []
        for res in CONVERGENCE_RESOLUTIONS:
            res_dict = run_single_fdtd(anchor, resolution=res, use_mpb=use_mpb)
            res_dict["notes"] = f"convergence_study_res{res} | {res_dict['notes']}"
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
            # Q_robust の実測は任意機能とし、行う場合は sigma=3 nm・最大 3 seed に厳格限定し有効正Qのみ平均
            n_seeds = min(max(args.robust_seeds, 1), MAX_ROBUST_SEEDS)
            valid_q_list: list[float] = []
            for s_idx in range(n_seeds):
                seed_val = ROBUST_SEED_BASE + s_idx
                pert_cav = apply_position_perturbation(
                    entry["cavity"], sigma_nm=ROBUST_SIGMA_NM, seed=seed_val
                )
                pert_entry = dict(entry)
                pert_entry["design_id"] = f"{entry['design_id']}_rob_s{seed_val}"
                pert_entry["cavity"] = pert_cav
                pert_res = run_single_fdtd(pert_entry, resolution=args.resolution, use_mpb=False)
                if str(pert_res["mode_status"]).startswith("ok") and float(pert_res["Q_ideal_fdtd"]) > 0.0:
                    valid_q_list.append(float(pert_res["Q_ideal_fdtd"]))
                else:
                    log_master(
                        f"  [ROBUST-SKIP] Excluded invalid seed s={seed_val} "
                        f"(status={pert_res['mode_status']}, Q={pert_res['Q_ideal_fdtd']})"
                    )
            if valid_q_list:
                q_robust_mean = round(sum(valid_q_list) / len(valid_q_list), 2)
                row["Q_robust_fdtd"] = q_robust_mean
                row["notes"] = (
                    f"{row['notes']} | Q_robust(sigma=3nm,valid={len(valid_q_list)}/{n_seeds})={q_robust_mean:.2f}"
                )
            else:
                row["Q_robust_fdtd"] = 0.0
                row["notes"] = f"{row['notes']} | Q_robust(sigma=3nm,valid=0/{n_seeds})=FAILED"
                log_master(f"  [ROBUST-WARN] All {n_seeds} perturbed seeds failed mode extraction for {entry['design_id']}")
        results.append(row)

    write_csv_master(SUMMARY_CSV_PATH, POOL_COLUMNS, results, append=False)
    write_csv_master(out_csv_path, POOL_COLUMNS, results, append=bool(args.design_id))
    log_master(f"[COMPLETE] Wrote {len(results)} records ({HARNESS_VERSION}) to {out_csv_path} and {SUMMARY_CSV_PATH}")


if __name__ == "__main__":
    main()
