
#!/usr/bin/env python3
"""
SPEC-02 (案2): 1次元モアレ超格子ナノビーム共振器 + 中心BHボウタイ 3D-FDTD 検証ドライバ
対応方針書: research_policy.md §5.2, §7.1, §9 (P2, RQ2) / SPEC-02_AML-EB-MPhC.summary.md §1.2
注記: 仕様書上の目標値 (Q=5e4~1e7 [E3:未検算], Vm=2.5e-5 lambda^3 [E3:未検算]) の段階的検証用。
"""

import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import argparse
import csv
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import meep as mp
import numpy as np

# ==============================================================================
# 1. 単位系・物理/幾何定数定義 (Meep長さ単位 = 1.0 [um])
# ==============================================================================
RESULTS_DIR = Path(__file__).resolve().parent / "results"

# 材料屈折率 (@ lambda_0 = 1550 [nm])
N_CORE = 3.550          # InGaAsP 活性コア屈折率 [-]
N_CLAD_INP = 3.170      # InP 横方向埋め込みクラッド屈折率 [-]
N_WEDGE_AL2O3 = 1.650   # ALD Al2O3 誘電体くさび・スリット充填屈折率 [-]
N_SUB_SIO2 = 1.444      # SiO2 下部接合基板屈折率 [-]
N_AIR = 1.000           # 空気クラッド屈折率 [-]

# ナノビームおよびモアレ超格子の幾何定数 ([um] および [nm] 換算明記)
W0_UM = 0.680           # ナノビーム基準幅 w0 = 680.0 [nm]
H_SLAB_UM = 0.250       # スラブ厚 h = 250.0 [nm]
A1_UM = 0.440           # 主格子周期 a1 = 440.0 [nm]
A2_UM = 0.462           # 副格子周期 a2 = 462.0 [nm]
LAMBDA_M_UM = 9.240     # モアレ超格子周期 Lambda_M = 9240.0 [nm] (9.24 [um])
G_M_UM_INV = 2.0 * math.pi / LAMBDA_M_UM

# 断熱ガウシアンアポダイゼーション & 等開口スリット・SSHピン留め定数
L_APO_UM = 1.800        # 断熱遷移長 L_apo = 1800.0 [nm] (1.80 [um])
DELTA_INF = 0.04878     # 漸近不整合度 delta_inf [-]
DELTA_0 = 0.08250       # 中心不整合度 delta_0 [-]
DW_MAX_UM = 0.024       # ビーム幅変調振幅 Delta_w_max = 24.0 [nm]
TRENCH_LX_UM = 0.120    # 等開口スリット x方向長 lx = 120.0 [nm]
TRENCH_LY_UM = 0.3167   # 等開口スリット y方向長 ly = 316.7 [nm] (面積 38,000 [nm^2])
DX_SYNC_RATIO = 0.120   # 副スリット運動量同期シフト比 Delta_x_sync / a1 [-]
ETA_SSH = 0.080         # SSH二量化コントラスト eta_ssh [-]

# 中心埋め込みヘテロ (BH) ボウタイ特異点コア定数
BH_LX_UM = 0.480        # MOVPE再成長ボックス長 Lx = 480.0 [nm]
BH_LY_UM = 0.140        # MOVPE再成長ボックス幅 Ly = 140.0 [nm]
BT_TIP_GAP_UM = 0.005   # ボウタイ先端ギャップ g = 5.0 [nm]
BT_ANGLE_DEG = 95.0     # ボウタイくさび開き角 theta_bt = 95.0 [deg]

# 光源・計算セル定数
WL0_UM = 1.550          # 目標中心波長 1550.0 [nm]
FCEN_UM_INV = 1.0 / WL0_UM  # 中心無次元周波数 f_cen ≈ 0.64516 [um^-1]
DF_HARMINV = 0.040      # Harminv 探索用パルス幅 [um^-1]
DF_MODE = 0.008         # モード抽出用狭帯域パルス幅 [um^-1]
PML_UM = 1.000          # PML吸収層厚 [um]
PAD_X_UM = 1.200        # x方向余白長 [um]
PAD_Y_UM = 1.400        # y方向余白長 [um]
PAD_Z_UM = 1.200        # z方向余白長 [um]

# 比較検証する4つの構成プリセット
CONFIG_PRESETS = {
    "CFG1_UNAPODIZED_N10": {
        "N_cells": 10,
        "apodized": False,
        "has_bowtie": False,
        "desc": "Unapodized uniform moire (N=10)",
    },
    "CFG2_APODIZED_N10": {
        "N_cells": 10,
        "apodized": True,
        "has_bowtie": False,
        "desc": "Apodized + SSH pinned (N=10, high-speed mod)",
    },
    "CFG3_APODIZED_N20": {
        "N_cells": 20,
        "apodized": True,
        "has_bowtie": False,
        "desc": "Apodized + SSH pinned (N=20, high-Q)",
    },
    "CFG4_APODIZED_N20_WITH_BH_BOWTIE": {
        "N_cells": 20,
        "apodized": True,
        "has_bowtie": True,
        "desc": "Apodized + SSH + Center BH Bowtie (N=20)",
    },
}


def log_master(msg: str) -> None:
    if mp.am_master():
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ==============================================================================
# 2. 幾何構造構築関数
# ==============================================================================
def build_nanobeam_geometry(
    n_cells: int,
    apodized: bool,
    has_bowtie: bool,
    use_substrate: bool,
    cell_x: float,
    cell_y: float,
    cell_z: float,
):
    mat_core = mp.Medium(index=N_CORE)
    mat_inp = mp.Medium(index=N_CLAD_INP)
    mat_al2o3 = mp.Medium(index=N_WEDGE_AL2O3)
    mat_sio2 = mp.Medium(index=N_SUB_SIO2)

    geometry = []

    # 1. 下部 SiO2 基板 (オプション指定時のみ配置)
    if use_substrate:
        sub_h = 0.5 * cell_z - 0.5 * H_SLAB_UM
        sub_zc = -0.5 * H_SLAB_UM - 0.5 * sub_h
        geometry.append(
            mp.Block(
                size=mp.Vector3(mp.inf, mp.inf, sub_h),
                center=mp.Vector3(0.0, 0.0, sub_zc),
                material=mat_sio2,
            )
        )

    # 2. ナノビーム導波路本体 (アポダイズ時は幅変調 w(x) を多角形角柱で表現)
    beam_len = n_cells * A1_UM + 2.0 * PAD_X_UM
    if not apodized:
        geometry.append(
            mp.Block(
                size=mp.Vector3(beam_len, W0_UM, H_SLAB_UM),
                center=mp.Vector3(0.0, 0.0, 0.0),
                material=mat_core,
            )
        )
    else:
        xs = np.linspace(-0.5 * beam_len, 0.5 * beam_len, 121)
        verts_top = []
        verts_bot = []
        for x_val in xs:
            env = math.exp(-(x_val ** 2) / (2.0 * (L_APO_UM ** 2)))
            w_local = W0_UM - DW_MAX_UM * env * math.cos(G_M_UM_INV * x_val)
            verts_top.append(mp.Vector3(x_val, 0.5 * w_local, -0.5 * H_SLAB_UM))
            verts_bot.append(mp.Vector3(x_val, -0.5 * w_local, -0.5 * H_SLAB_UM))
        vertices = verts_top + list(reversed(verts_bot))
        geometry.append(
            mp.Prism(
                vertices=vertices,
                height=H_SLAB_UM,
                axis=mp.Vector3(0, 0, 1),
                material=mat_core,
            )
        )

    # 3. 1次元モアレ二重周期スリット (Iso-Area Al2O3 トレンチ + SSH反転 + 運動量同期)
    n_half = n_cells // 2
    eta = ETA_SSH if apodized else 0.0
    dx_sync = DX_SYNC_RATIO * A1_UM if apodized else 0.0
    x_min_trench = (0.5 * BH_LX_UM + 0.6 * TRENCH_LX_UM) if has_bowtie else (0.55 * TRENCH_LX_UM)

    for m in range(n_half):
        x_cell = (m + 0.5) * A1_UM
        if apodized:
            env = math.exp(-(x_cell ** 2) / (2.0 * (L_APO_UM ** 2)))
            delta_loc = DELTA_INF + (DELTA_0 - DELTA_INF) * env
        else:
            delta_loc = DELTA_INF

        # 主格子スリット位置 x1 と 副格子スリット位置 x2 (x > 0 側)
        x1 = (m + 0.5 - 0.25 * (1.0 - eta)) * A1_UM
        x2 = x1 + 0.5 * (1.0 - eta) * A1_UM + delta_loc * x_cell + dx_sync

        for x_pos in (x1, x2):
            x_eff = max(x_pos, x_min_trench)
            # x > 0 と x < 0 に鏡映対称配置 (x=0 でSSH二量化位相が反転)
            for sign in (+1.0, -1.0):
                geometry.append(
                    mp.Block(
                        size=mp.Vector3(TRENCH_LX_UM, TRENCH_LY_UM, H_SLAB_UM),
                        center=mp.Vector3(sign * x_eff, 0.0, 0.0),
                        material=mat_al2o3,
                    )
                )

    # 4. 中心埋め込みヘテロ (BH) ボウタイ特異点コア
    if has_bowtie:
        # 横方向 InP 埋め込みクラッド領域 (|x| <= BH_LX_UM/2)
        geometry.append(
            mp.Block(
                size=mp.Vector3(BH_LX_UM, W0_UM, H_SLAB_UM),
                center=mp.Vector3(0.0, 0.0, 0.0),
                material=mat_inp,
            )
        )
        # MOVPE 再成長 InGaAsP 活性コアボックス (BH_LX_UM x BH_LY_UM)
        geometry.append(
            mp.Block(
                size=mp.Vector3(BH_LX_UM, BH_LY_UM, H_SLAB_UM),
                center=mp.Vector3(0.0, 0.0, 0.0),
                material=mat_core,
            )
        )
        # Al2O3 誘電体ボウタイくさび (y方向から対向、先端ギャップ BT_TIP_GAP_UM)
        half_angle_rad = math.radians(0.5 * BT_ANGLE_DEG)
        y_outer = 0.5 * W0_UM
        y_tip = 0.5 * BT_TIP_GAP_UM
        dx_wedge = (y_outer - y_tip) * math.tan(half_angle_rad)
        dx_wedge = min(dx_wedge, 0.45 * BH_LX_UM)
        for y_sign in (+1.0, -1.0):
            wedge_verts = [
                mp.Vector3(0.0, y_sign * y_tip, -0.5 * H_SLAB_UM),
                mp.Vector3(dx_wedge, y_sign * y_outer, -0.5 * H_SLAB_UM),
                mp.Vector3(-dx_wedge, y_sign * y_outer, -0.5 * H_SLAB_UM),
            ]
            geometry.append(
                mp.Prism(
                    vertices=wedge_verts,
                    height=H_SLAB_UM,
                    axis=mp.Vector3(0, 0, 1),
                    material=mat_al2o3,
                )
            )

    return geometry


# ==============================================================================
# 3. 波数空間 (kx, ky) スペクトルおよびライトコーン内漏れ率 eta_LC 計算
# ==============================================================================
def compute_kspace_and_lightcone(
    ey_2d: np.ndarray,
    dx: float,
    dy: float,
    freq_res: float,
    n_bg: float,
):
    nx, ny = ey_2d.shape
    win_x = np.hanning(nx)
    win_y = np.hanning(ny)
    window_2d = np.outer(win_x, win_y)

    # ゼロパディング 2D FFT で波数分解能を向上
    pad_nx = max(512, 2 ** int(math.ceil(math.log2(nx * 2))))
    pad_ny = max(256, 2 ** int(math.ceil(math.log2(ny * 2))))
    ey_win = ey_2d * window_2d
    fft_ey = np.fft.fftshift(np.fft.fft2(ey_win, s=(pad_nx, pad_ny)))
    k_power = np.abs(fft_ey) ** 2

    kx_axis = 2.0 * math.pi * np.fft.fftshift(np.fft.fftfreq(pad_nx, d=dx))
    ky_axis = 2.0 * math.pi * np.fft.fftshift(np.fft.fftfreq(pad_ny, d=dy))
    kx_grid, ky_grid = np.meshgrid(kx_axis, ky_axis, indexing="ij")
    k_mag = np.sqrt(kx_grid ** 2 + ky_grid ** 2)

    # ライトコーン波数半径 k_LC = n_bg * omega_0 / c = 2 * pi * n_bg * freq_res
    k_lc = 2.0 * math.pi * n_bg * freq_res
    lc_mask = k_mag < k_lc

    total_power = float(np.sum(k_power)) + 1e-30
    lc_power = float(np.sum(k_power[lc_mask]))
    eta_lc = lc_power / total_power

    return kx_axis, ky_axis, k_power / np.max(k_power + 1e-30), eta_lc, k_lc


# ==============================================================================
# 4. 単一構成の FDTD 実行・ポストプロセス
# ==============================================================================
def run_single_config(
    cfg_name: str,
    cfg: dict,
    resolution: int,
    use_substrate: bool,
    harminv_time: float,
    mode_time: float,
):
    t0 = time.time()
    n_cells = cfg["N_cells"]
    apodized = cfg["apodized"]
    has_bowtie = cfg["has_bowtie"]

    cell_x = n_cells * A1_UM + 2.0 * PAD_X_UM + 2.0 * PML_UM
    cell_y = W0_UM + 2.0 * PAD_Y_UM + 2.0 * PML_UM
    cell_z = H_SLAB_UM + 2.0 * PAD_Z_UM + 2.0 * PML_UM
    cell_size = mp.Vector3(cell_x, cell_y, cell_z)

    geometry = build_nanobeam_geometry(
        n_cells=n_cells,
        apodized=apodized,
        has_bowtie=has_bowtie,
        use_substrate=use_substrate,
        cell_x=cell_x,
        cell_y=cell_y,
        cell_z=cell_z,
    )

    # 鏡映対称性 (Ey主偏光: X偶対称 +1, Y奇対称 -1, Z偶対称 +1 で最大1/8削減)
    symmetries = [
        mp.Mirror(mp.X, phase=+1),
        mp.Mirror(mp.Y, phase=-1),
    ]
    if not use_substrate:
        symmetries.append(mp.Mirror(mp.Z, phase=+1))

    pml_layers = [mp.PML(thickness=PML_UM)]

    # --- Step 1: Harminv 共振探索 ---
    log_master(f"=== [{cfg_name}] Step 1: Harminv Search (N={n_cells}, res={resolution}) ===")
    sources_h = [
        mp.Source(
            mp.GaussianSource(FCEN_UM_INV, fwidth=DF_HARMINV),
            component=mp.Ey,
            center=mp.Vector3(0.0, 0.0, 0.0),
        )
    ]
    sim_h = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources_h,
        boundary_layers=pml_layers,
        symmetries=symmetries,
        resolution=resolution,
        eps_averaging=True,
    )
    h_mon = mp.Harminv(mp.Ey, mp.Vector3(0.0, 0.0, 0.0), FCEN_UM_INV, DF_HARMINV)
    sim_h.run(mp.after_sources(h_mon), until_after_sources=harminv_time)

    modes = h_mon.modes
    if modes:
        # 目標帯域内で Q が最大かつ誤差の小さい主共振モードを選択
        valid_modes = [m for m in modes if m.Q > 20.0 and abs(m.freq - FCEN_UM_INV) < 0.035]
        best_m = max(valid_modes if valid_modes else modes, key=lambda m: abs(m.Q))
        freq_res = float(best_m.freq)
        q_total = float(abs(best_m.Q))
        h_err = float(abs(best_m.error))
    else:
        freq_res = FCEN_UM_INV
        q_total = float("nan")
        h_err = float("nan")

    wl_nm = (1.0 / freq_res) * 1000.0
    log_master(f"[{cfg_name}] Harminv result: f={freq_res:.5f} um^-1 ({wl_nm:.2f} nm), Q={q_total:.1f}")
    sim_h.reset_meep()

    # --- Step 2: 狭帯域励起によるモード分布・Vm・Gamma_g・波数スペクトル取得 ---
    log_master(f"=== [{cfg_name}] Step 2: Mode & k-Space Analysis at f={freq_res:.5f} ===")
    sources_m = [
        mp.Source(
            mp.GaussianSource(freq_res, fwidth=DF_MODE),
            component=mp.Ey,
            center=mp.Vector3(0.0, 0.0, 0.0),
        )
    ]
    sim_m = mp.Simulation(
        cell_size=cell_size,
        geometry=geometry,
        sources=sources_m,
        boundary_layers=pml_layers,
        symmetries=symmetries,
        resolution=resolution,
        eps_averaging=True,
    )
    sim_m.run(until_after_sources=mode_time)

    # 非PML領域の 2D 面 (z=0) および 3D スラブ近傍ボリューム取得
    phys_x = cell_x - 2.0 * PML_UM
    phys_y = cell_y - 2.0 * PML_UM
    phys_z = min(cell_z - 2.0 * PML_UM, 3.0 * H_SLAB_UM)

    vol_2d = mp.Volume(center=mp.Vector3(0, 0, 0), size=mp.Vector3(phys_x, phys_y, 0.0))
    ey_2d = np.real(sim_m.get_array(vol=vol_2d, component=mp.Ey))

    vol_3d = mp.Volume(center=mp.Vector3(0, 0, 0), size=mp.Vector3(phys_x, phys_y, phys_z))
    eps_3d = np.real(sim_m.get_array(vol=vol_3d, component=mp.Dielectric))
    ex_3d = np.real(sim_m.get_array(vol=vol_3d, component=mp.Ex))
    ey_3d = np.real(sim_m.get_array(vol=vol_3d, component=mp.Ey))
    ez_3d = np.real(sim_m.get_array(vol=vol_3d, component=mp.Ez))

    u_e = eps_3d * (ex_3d ** 2 + ey_3d ** 2 + ez_3d ** 2)
    nx3, ny3, nz3 = u_e.shape
    dx3 = phys_x / max(nx3 - 1, 1)
    dy3 = phys_y / max(ny3 - 1, 1)
    dz3 = phys_z / max(nz3 - 1, 1)
    d_vol = dx3 * dy3 * dz3

    total_u = float(np.sum(u_e)) * d_vol
    max_u = float(np.max(u_e)) + 1e-30
    vm_um3 = total_u / max_u
    lambda_res_um = 1.0 / freq_res
    vm_lambda3 = vm_um3 / (lambda_res_um ** 3)

    # 活性コア領域のエネルギー重なり率 Gamma_g [%]
    x3_ax = np.linspace(-0.5 * phys_x, 0.5 * phys_x, nx3)
    y3_ax = np.linspace(-0.5 * phys_y, 0.5 * phys_y, ny3)
    z3_ax = np.linspace(-0.5 * phys_z, 0.5 * phys_z, nz3)
    xx, yy, zz = np.meshgrid(x3_ax, y3_ax, z3_ax, indexing="ij")
    core_w = BH_LY_UM if has_bowtie else W0_UM
    active_mask = (np.abs(yy) <= 0.5 * core_w) & (np.abs(zz) <= 0.5 * H_SLAB_UM) & (eps_3d > 10.5)
    gamma_g_pct = 100.0 * float(np.sum(u_e[active_mask])) / (float(np.sum(u_e)) + 1e-30)

    # 波数空間スペクトルとライトコーン内漏れ率 eta_LC の計算
    nx2, ny2 = ey_2d.shape
    dx2 = phys_x / max(nx2 - 1, 1)
    dy2 = phys_y / max(ny2 - 1, 1)
    n_bg = N_SUB_SIO2 if use_substrate else N_AIR
    kx_ax, ky_ax, k_spec_norm, eta_lc, k_lc = compute_kspace_and_lightcone(
        ey_2d=ey_2d, dx=dx2, dy=dy2, freq_res=freq_res, n_bg=n_bg
    )

    x_1d = np.linspace(-0.5 * phys_x, 0.5 * phys_x, nx2)
    ey_1d_sq = ey_2d[:, ny2 // 2] ** 2
    ey_1d_norm = ey_1d_sq / (np.max(ey_1d_sq) + 1e-30)

    sim_m.reset_meep()
    runtime_sec = time.time() - t0
    log_master(
        f"[{cfg_name}] Done in {runtime_sec:.1f}s | Vm={vm_lambda3:.4e} lam^3, "
        f"Gamma_g={gamma_g_pct:.1f}%, eta_LC={eta_lc:.4e}"
    )

    row = {
        "config_name": cfg_name,
        "N_cells": n_cells,
        "apodized": int(apodized),
        "has_bowtie": int(has_bowtie),
        "freq_um_inv": f"{freq_res:.6f}",
        "wavelength_nm": f"{wl_nm:.3f}",
        "Q_total": f"{q_total:.2f}",
        "harminv_error": f"{h_err:.3e}",
        "Vm_lambda3": f"{vm_lambda3:.5e}",
        "Gamma_g_pct": f"{gamma_g_pct:.2f}",
        "eta_lightcone_fraction": f"{eta_lc:.5e}",
        "runtime_sec": f"{runtime_sec:.2f}",
    }
    profile_data = {
        "x_1d": x_1d,
        "ey_1d_norm": ey_1d_norm,
        "kx_ax": kx_ax,
        "ky_ax": ky_ax,
        "k_spec_norm": k_spec_norm,
        "k_lc": k_lc,
        "eta_lc": eta_lc,
        "Q_total": q_total,
        "Vm_lambda3": vm_lambda3,
    }
    return row, profile_data


# ==============================================================================
# 5. プロット出力・一時ファイルクリーンアップ
# ==============================================================================
def save_plots(rows: list, profiles: dict) -> None:
    if not mp.am_master() or not rows:
        return

    # 図1: 実空間包絡線 |Ey(x,0)|^2 と 波数空間スペクトル |E_tilde(kx,ky)|^2 の比較
    keys = list(profiles.keys())
    k_unapo = "CFG1_UNAPODIZED_N10" if "CFG1_UNAPODIZED_N10" in profiles else keys[0]
    k_apo = "CFG2_APODIZED_N10" if "CFG2_APODIZED_N10" in profiles else keys[-1]

    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
    for idx, k_name in enumerate([k_unapo, k_apo]):
        p = profiles[k_name]
        ax_r = axes[0, idx]
        ax_r.plot(p["x_1d"], p["ey_1d_norm"], color="#1f77b4", lw=1.2, label=r"$\vert{}E_y(x,0)\vert{}^2$")
        env_g = np.exp(-(p["x_1d"] ** 2) / (L_APO_UM ** 2))
        ax_r.plot(p["x_1d"], env_g, "--", color="#d62728", lw=1.2, label="Gaussian Env.")
        ax_r.set_title(f"{k_name}: Real-Space Envelope")
        ax_r.set_xlabel(r"Position $x$ [$\mu\mathrm{m}$]")
        ax_r.set_ylabel("Normalized Intensity")
        ax_r.set_ylim(0.0, 1.08)
        ax_r.grid(True, alpha=0.3)
        ax_r.legend(loc="upper right", fontsize=8)

        ax_k = axes[1, idx]
        k_lim = 3.2 * p["k_lc"]
        log_spec = np.log10(p["k_spec_norm"].T + 1e-6)
        im = ax_k.imshow(
            log_spec,
            extent=[p["kx_ax"][0], p["kx_ax"][-1], p["ky_ax"][0], p["ky_ax"][-1]],
            origin="lower",
            cmap="inferno",
            vmin=-5.0,
            vmax=0.0,
            aspect="auto",
        )
        lc_circle = Circle(
            (0.0, 0.0),
            radius=p["k_lc"],
            edgecolor="cyan",
            facecolor="none",
            lw=1.8,
            ls="--",
            label=r"Light Cone $\vert{}k\vert{}=\omega_0/c$",
        )
        ax_k.add_patch(lc_circle)
        ax_k.set_xlim(-k_lim, k_lim)
        ax_k.set_ylim(-k_lim, k_lim)
        ax_k.set_title(f"{k_name}: k-Space ($\eta_{{\mathrm{{LC}}}}={p['eta_lc']:.2e}$)")
        ax_k.set_xlabel(r"$k_x$ [$\mu\mathrm{m}^{-1}$]")
        ax_k.set_ylabel(r"$k_y$ [$\mu\mathrm{m}^{-1}$]")
        ax_k.legend(loc="upper right", fontsize=8)
        fig.colorbar(im, ax=ax_k, label=r"$\log_{10}\vert{}\tilde{E}_y(k_x,k_y)\vert{}^2$")

    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "nanobeam_real_and_kspace_profiles.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # 図2: 4構成の Q値・ライトコーン漏れ率 eta_LC・モード体積 Vm の比較棒グラフ
    names = [r["config_name"].replace("CFG", "C") for r in rows]
    q_vals = [max(float(r["Q_total"]), 1.0) if not math.isnan(float(r["Q_total"])) else 1.0 for r in rows]
    eta_vals = [float(r["eta_lightcone_fraction"]) for r in rows]
    vm_vals = [float(r["Vm_lambda3"]) for r in rows]

    fig2, axes2 = plt.subplots(1, 3, figsize=(13.5, 4.2))
    x_pos = np.arange(len(names))

    axes2[0].bar(x_pos, q_vals, color="#2b5c8f", width=0.55)
    axes2[0].set_yscale("log")
    axes2[0].set_xticks(x_pos)
    axes2[0].set_xticklabels(names, rotation=20, ha="right", fontsize=8)
    axes2[0].set_ylabel("Quality Factor $Q$ (log scale)")
    axes2[0].set_title("Resonator Quality Factor $Q$")
    axes2[0].grid(True, which="both", axis="y", alpha=0.3)

    axes2[1].bar(x_pos, eta_vals, color="#c94a29", width=0.55)
    axes2[1].set_xticks(x_pos)
    axes2[1].set_xticklabels(names, rotation=20, ha="right", fontsize=8)
    axes2[1].set_ylabel(r"Light-Cone Leakage Fraction $\eta_{\mathrm{LC}}$")
    axes2[1].set_title(r"k-Space Light-Cone Fraction $\eta_{\mathrm{LC}}$")
    axes2[1].grid(True, axis="y", alpha=0.3)

    axes2[2].bar(x_pos, vm_vals, color="#2e8b57", width=0.55)
    axes2[2].set_yscale("log")
    axes2[2].set_xticks(x_pos)
    axes2[2].set_xticklabels(names, rotation=20, ha="right", fontsize=8)
    axes2[2].set_ylabel(r"Mode Volume $V_m / \lambda^3$ (log scale)")
    axes2[2].set_title(r"Normalized Mode Volume $V_m / \lambda^3$")
    axes2[2].grid(True, which="both", axis="y", alpha=0.3)

    fig2.tight_layout()
    fig2.savefig(RESULTS_DIR / "nanobeam_config_comparison.png", dpi=180, bbox_inches="tight")
    plt.close(fig2)


def cleanup_temp_files() -> None:
    if not mp.am_master():
        return
    for folder in ( Path(__file__).resolve().parent, RESULTS_DIR ):
        for h5_file in folder.glob("*.h5"):
            try:
                h5_file.unlink()
            except OSError:
                pass


def main() -> None:
    parser = argparse.ArgumentParser(description="SPEC-02 1D Moire Nanobeam FDTD Driver")
    parser.add_argument(
        "--config",
        type=str,
        default="ALL",
        choices=["ALL"] + list(CONFIG_PRESETS.keys()),
        help="Target configuration preset name or ALL",
    )
    parser.add_argument("--res", type=int, default=40, help="FDTD grid resolution [pixels/um]")
    parser.add_argument("--substrate", action="store_true", help="Include bottom SiO2 substrate")
    parser.add_argument("--harminv-time", type=float, default=180.0, help="Harminv run time [Meep units]")
    parser.add_argument("--mode-time", type=float, default=90.0, help="Mode extraction run time [Meep units]")
    args = parser.parse_args()

    if mp.am_master():
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    mp. quietly(True)

    target_keys = list(CONFIG_PRESETS.keys()) if args.config == "ALL" else [args.config]
    rows = []
    profiles = {}

    for cfg_name in target_keys:
        row, prof = run_single_config(
            cfg_name=cfg_name,
            cfg=CONFIG_PRESETS[cfg_name],
            resolution=args.res,
            use_substrate=args.substrate,
            harminv_time=args.harminv_time,
            mode_time=args.mode_time,
        )
        rows.append(row)
        profiles[cfg_name] = prof

    if mp.am_master():
        csv_path = RESULTS_DIR / "summary.csv"
        fieldnames = list(rows[0].keys())
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        log_master(f"Saved summary CSV to {csv_path}")

    save_plots(rows, profiles)
    cleanup_temp_files()
    log_master("All tasks completed successfully.")


if __name__ == "__main__":
    main()

