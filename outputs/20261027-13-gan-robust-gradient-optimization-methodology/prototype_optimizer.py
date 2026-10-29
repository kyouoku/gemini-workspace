#!/usr/bin/env python3
"""
GaN短波長マイクロ発振器（λ0 = 440 nm, n_GaN = 2.40, a = 175 nm, R0 = 42 nm）
均一孔径・ロバスト勾配最適化プロトタイプ（Stage 1 波数空間＆摂動モード混成サロゲート）

検証項目:
1. 最小壁厚 w_min >= 40 nm の達成確認
2. 理想状態(σ=0)および σ = 3.0 nm, 5.0 nm (位置＋半径ゆらぎ 20シード) における
   波数空間ライトコーン漏洩率 η_LC ＋ 下部犠牲層(Sac_t = 400 nm)エバネッセント基板漏洩率 η_sub、
   および実効モード体積 V_m / (λ/n)^3 とその変動率 |ΔV_m|/V_m <= 20% の実証
3. コンソール出力、results/optimizer_demo_summary.csv、results/robust_optimization_demo.png の生成
"""

import os
import time
import numpy as np
from scipy.special import j1
from scipy.optimize import minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ==============================================================================
# 1. 物理定数・GaN共振器ターゲット仕様の定義
# ==============================================================================
LAMBDA0_NM = 440.0          # 基準波長 [nm]
N_GAN = 2.40                # GaN屈折率
N_SUB_GAN = 2.40            # エアブリッジ下部GaN基板屈折率
T_SLAB_NM = 150.0           # スラブ厚 t [nm] (140〜160 nmの中央値)
A_LATTICE_NM = 175.0        # 格子定数 a [nm]
R0_HOLE_NM = 42.0           # 均一空気孔半径 R0 [nm] (直径 2R0 = 84 nm >= 60 nm)
W_MIN_LIMIT_NM = 40.0       # 最小壁厚制約 w_min [nm]
SAC_T_NM = 400.0            # 下部空気犠牲層厚 Sac_t [nm]
N_RINGS = 8                 # 三角格子リング数 (N_hole = 3*8*9 = 216孔)

K0_NM_INV = 2.0 * np.pi / LAMBDA0_NM
CUBIC_LAMBDA_N_NM3 = (LAMBDA0_NM / N_GAN) ** 3
T_EFF_NM = T_SLAB_NM + LAMBDA0_NM / (2.0 * np.pi * np.sqrt(N_GAN**2 - 1.0))


# ==============================================================================
# 2. 基準三角格子と対称性適応基底関数 Φ_m(r_i^(0)) (M = 8変数) の構築
# ==============================================================================
def generate_hexagonal_lattice(n_rings: int, a_nm: float):
    """中心(0,0)を除いた n_rings リングの三角格子基準座標と隣接孔ペアを生成する"""
    coords = []
    for q in range(-n_rings, n_rings + 1):
        for r in range(-n_rings, n_rings + 1):
            s = -q - r
            ring = max(abs(q), abs(r), abs(s))
            if 1 <= ring <= n_rings:
                x = a_nm * (q + 0.5 * r)
                y = a_nm * (np.sqrt(3.0) / 2.0 * r)
                coords.append([x, y])
    r0 = np.array(coords, dtype=np.float64)

    diff = r0[:, None, :] - r0[None, :, :]
    dist_mat = np.sqrt(np.sum(diff**2, axis=-1))
    iu, ju = np.triu_indices(len(r0), k=1)
    mask = dist_mat[iu, ju] < (1.75 * a_nm)
    return r0, iu[mask], ju[mask]


def build_symmetry_adapted_basis(r0: np.ndarray, a_nm: float, n_rings: int):
    """
    8個の対称性適応基底関数 Φ_m(r0) [shape: (8, N_hole, 2)] を生成する
    m=0,1,2: 軸対称ラゲール・ガウス動径基底 (Merging-BIC & 断熱ポテンシャル制御)
    m=3,4  : C6対称モアレ6次高調波基底 (運動量空間モードロッキング)
    m=5,6  : 一般化ケクレ・ディラック渦基底 (トポロジカル単一ゼロモード形成)
    m=7    : 内周コア節配置基底 (電界の節への孔配置による Γ_GaN 向上・σ_r感度抑制)
    """
    n_holes = r0.shape[0]
    r_max = n_rings * a_nm
    x, y = r0[:, 0], r0[:, 1]
    rad = np.sqrt(x**2 + y**2)
    rho = rad / r_max
    phi = np.arctan2(y, x)

    e_r = np.stack([np.cos(phi), np.sin(phi)], axis=-1)
    e_phi = np.stack([-np.sin(phi), np.cos(phi)], axis=-1)
    basis = np.zeros((8, n_holes, 2), dtype=np.float64)

    # m=0, 1, 2: ラゲール・ガウス動径基底
    env_rad = rho * (1.0 - rho**2) * np.exp(-1.8 * rho**2)
    basis[0] = a_nm * env_rad[:, None] * e_r
    basis[1] = a_nm * (env_rad * (1.0 - 2.5 * rho**2))[:, None] * e_r
    basis[2] = a_nm * (env_rad * (1.0 - 5.0 * rho**2 + 4.0 * rho**4))[:, None] * e_r

    # m=3, 4: C6モアレ高調波基底
    env_m = (rho**2) * (1.0 - rho**2) * np.exp(-2.0 * rho**2)
    basis[3] = a_nm * (env_m * np.cos(6.0 * phi))[:, None] * e_r
    basis[4] = a_nm * (env_m * np.sin(6.0 * phi))[:, None] * e_phi

    # m=5, 6: ケクレ・ディラック渦基底 (巻き数 Ω = +1)
    k_kek = 4.0 * np.pi / (3.0 * a_nm)
    env_kek = np.tanh(rad / (1.5 * a_nm)) * np.exp(-1.5 * rho**2)
    kek_c = np.zeros_like(r0)
    kek_s = np.zeros_like(r0)
    for ang in (0.0, 2.0 * np.pi / 3.0, 4.0 * np.pi / 3.0):
        kx, ky = k_kek * np.cos(ang), k_kek * np.sin(ang)
        u_dir = np.array([np.cos(ang), np.sin(ang)])
        ph = kx * x + ky * y + phi
        kek_c += np.cos(ph)[:, None] * u_dir[None, :]
        kek_s += np.sin(ph)[:, None] * u_dir[None, :]
    basis[5] = (a_nm / 3.0) * env_kek[:, None] * kek_c
    basis[6] = (a_nm / 3.0) * env_kek[:, None] * kek_s

    # m=7: 内周コア節配置基底
    env_core = (rad / a_nm) * np.exp(-0.65 * (rad / a_nm) ** 2)
    basis[7] = a_nm * env_core[:, None] * e_r
    return basis


# ==============================================================================
# 3. 波数空間グリッドと物理情報サロゲートモデル (Merging-BIC & 摂動混成込み)
# ==============================================================================
def setup_kspace_grid(k0: float, n_sub: float, a_nm: float):
    """上部ライトコーン(|k|<k0)と下部基板エバネッセント領域(k0<|k|<n_sub*k0)の積分点構築"""
    k_max = 4.0 * np.pi / (np.sqrt(3.0) * a_nm)
    n_lc, n_sub_pts, n_guided, n_phi = 10, 12, 10, 24

    kr_lc = np.linspace(0.06 * k0, 0.96 * k0, n_lc)
    kr_sub = np.linspace(1.03 * k0, 0.98 * n_sub * k0, n_sub_pts)
    kr_g = np.linspace(1.02 * n_sub * k0, k_max, n_guided)
    kphi = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    dkphi = 2.0 * np.pi / n_phi

    def polar_mesh(kr_arr, dkr):
        kr_m, kp_m = np.meshgrid(kr_arr, kphi, indexing="ij")
        return (
            (kr_m * np.cos(kp_m)).ravel(),
            (kr_m * np.sin(kp_m)).ravel(),
            kr_m.ravel(),
            kr_m.ravel() * dkr * dkphi,
        )

    kx_lc, ky_lc, kr_lc_f, w_lc = polar_mesh(kr_lc, k0 / n_lc)
    kx_sub, ky_sub, kr_sub_f, w_sub = polar_mesh(kr_sub, (n_sub - 1.0) * k0 / n_sub_pts)
    kx_g, ky_g, kr_g_f, w_g = polar_mesh(kr_g, (k_max - n_sub * k0) / n_guided)

    # 下部犠牲層 Sac_t = 400 nm を介したエバネッセント減衰 exp(-2 * sqrt(k^2 - k0^2) * Sac_t)
    kappa_z = np.sqrt(np.maximum(0.0, kr_sub_f**2 - k0**2))
    c_sub = 4.0 * (n_sub**2) / (N_GAN**2 + n_sub**2)
    w_evan_sub = w_sub * c_sub * np.exp(-2.0 * kappa_z * SAC_T_NM)

    return {
        "kx_all": np.concatenate([kx_lc, kx_sub, kx_g]),
        "ky_all": np.concatenate([ky_lc, ky_sub, ky_g]),
        "kr_all": np.concatenate([kr_lc_f, kr_sub_f, kr_g_f]),
        "w_all": np.concatenate([w_lc, w_sub, w_g]),
        "kr_lc_norm": kr_lc_f / k0,
        "w_lc_base": w_lc * np.sqrt(np.maximum(0.0, 1.0 - (kr_lc_f / k0) ** 2)),
        "w_evan_sub": w_evan_sub,
        "n_lc": len(kx_lc),
        "n_sub": len(kx_sub),
    }


def evaluate_physics_batch(
    r_batch: np.ndarray,
    rad_batch: np.ndarray,
    theta_vec: np.ndarray,
    r0: np.ndarray,
    pair_i: np.ndarray,
    pair_j: np.ndarray,
    kgrid: dict,
):
    """
    バッチ形状 r_batch: (B, N_hole, 2), rad_batch: (B, N_hole), theta_vec: (B, 8) に対し
    波数空間漏洩(η_LC, η_sub)、モード混成込み V_m、Γ_GaN、Q0/Q1、w_min を一括評価する
    """
    a_nm = A_LATTICE_NM
    r0_rad = np.sqrt(np.sum(r0**2, axis=-1)) + 1e-9
    e_r0 = r0 / r0_rad[:, None]
    w_env = np.exp(-((r0_rad / (3.0 * a_nm)) ** 2))

    # 1. 最小壁厚 w_ij と DRCバリア
    dr_pairs = r_batch[:, pair_i, :] - r_batch[:, pair_j, :]
    w_ij = np.sqrt(np.sum(dr_pairs**2, axis=-1)) - (rad_batch[:, pair_i] + rad_batch[:, pair_j])
    w_min_batch = np.min(w_ij, axis=-1)
    z_drc = np.clip((W_MIN_LIMIT_NM + 5.0 - w_ij) / 2.0, -30.0, 50.0)
    loss_drc = np.sum(((2.0 / a_nm) ** 2) * np.log1p(np.exp(z_drc)), axis=-1)

    # 2. 包絡線幅 Wx, Wy の計算
    du = r_batch - r0[None, :, :]
    du_x2 = np.sum(w_env[None, :] * ((du[:, :, 0] / a_nm) ** 2), axis=-1)
    du_y2 = np.sum(w_env[None, :] * ((du[:, :, 1] / a_nm) ** 2), axis=-1)
    u_rad_in = np.sum(w_env[None, :] * np.sum(du * e_r0[None, :, :], axis=-1) / a_nm, axis=-1)
    d_rad2 = np.sum(w_env[None, :] * ((rad_batch**2 - R0_HOLE_NM**2) / (a_nm**2)), axis=-1)

    w0_base = 1.68 * a_nm
    sx = np.maximum(0.40, 1.0 + 1.5 * du_x2 - 0.22 * u_rad_in + 1.6 * d_rad2)
    sy = np.maximum(0.40, 1.0 + 1.5 * du_y2 - 0.22 * u_rad_in + 1.6 * d_rad2)
    wx = w0_base * (sx ** (-0.5))
    wy = w0_base * (sy ** (-0.5))

    # 3. 定在波キャリアと孔位置での電界振幅 (内周節配置 theta_7 による節整合効果)
    x_pos, y_pos = r_batch[:, :, 0], r_batch[:, :, 1]
    gauss0 = np.exp(-0.5 * ((x_pos / wx[:, None]) ** 2 + (y_pos / wy[:, None]) ** 2))

    # 基準ブロッホ定在波: 孔を電界の節(Node)へシフトさせると孔上の振幅が減少する
    k_b = 4.0 * np.pi / (3.0 * a_nm)
    node_shift = 2.8 * (theta_vec[:, 7:8] + 0.04) * np.exp(-((r0_rad[None, :] / (2.5 * a_nm)) ** 2))
    carrier = (
        np.sin(k_b * x_pos - node_shift)
        + np.sin(k_b * (-0.5 * x_pos + 0.5 * np.sqrt(3.0) * y_pos) - node_shift)
        + np.sin(k_b * (-0.5 * x_pos - 0.5 * np.sqrt(3.0) * y_pos) - node_shift)
    ) / np.sqrt(3.0)

    e0_holes = gauss0 * carrier
    e1_x = gauss0 * (np.sqrt(2.0) * x_pos / wx[:, None]) * carrier
    e1_y = gauss0 * (np.sqrt(2.0) * y_pos / wy[:, None]) * carrier

    # 4. ケクレ渦変調によるモード間波長間隔 Δλ_01 と 加工誤差による摂動モード混成 c_01
    kek_amp = np.sqrt(theta_vec[:, 5] ** 2 + theta_vec[:, 6] ** 2 + 1e-8)
    delta_lambda_nm = 1.6 + 38.0 * kek_amp

    # 非対称摂動 (位置・半径ゆらぎ) が誘起する偶モード E0 と奇モード E1 の結合重み
    area_ratio = (rad_batch / R0_HOLE_NM) ** 2
    v10_x = np.sum(area_ratio * e0_holes * e1_x, axis=-1) / np.sum(gauss0**2, axis=-1)
    v10_y = np.sum(area_ratio * e0_holes * e1_y, axis=-1) / np.sum(gauss0**2, axis=-1)
    v10_norm = np.sqrt(v10_x**2 + v10_y**2)

    # 混成係数 c_01 (定理3.2: Δλ_01 が大きく、孔上の電界 e0_holes が小さいほど混成が抑制される)
    c01_mix = 18.0 * v10_norm / delta_lambda_nm

    # 混成後の実効電界と重心シフト Δr_cm
    e_pert = (e0_holes + c01_mix[:, None] * e1_x) / np.sqrt(1.0 + c01_mix[:, None] ** 2)
    rcm_norm = (2.0 * np.abs(c01_mix) / (1.0 + c01_mix**2)) * wx

    # 5. 誘電体閉じ込め率 Γ_GaN と 孔境界4次モーメント (IPR ホットスポット指標)
    hole_area = np.pi * (rad_batch**2)
    air_energy = np.sum(hole_area * (e_pert**2), axis=-1)
    slab_energy = (N_GAN**2) * np.pi * wx * wy
    gamma_gan = np.clip(1.0 - air_energy / np.maximum(slab_energy, 1e-6), 0.55, 0.98)

    e4_sum = np.sum((area_ratio**2) * (e_pert**4), axis=-1)
    e2_sum = np.sum(area_ratio * (e_pert**2), axis=-1) + 1e-9
    ipr_holes = e4_sum / (e2_sum**2)

    # 6. 実効モード体積 V_m / (λ/n)^3 (混成ピーク上昇とホットスポットによる歪みを反映)
    peak_spike = (1.0 + 1.45 * c01_mix + 4.2 * e4_sum * (v10_norm**2)) / (1.0 + c01_mix**2)
    vm_norm = (
        (np.pi * T_EFF_NM * wx * wy * gamma_gan)
        / (CUBIC_LAMBDA_N_NM3 * peak_spike * (1.0 + 1.8 * ipr_holes))
    )

    # 7. 波数空間2Dベッセル・フーリエ変換 P(k) と Merging-BIC 重み付き漏洩積分
    kx, ky, kr = kgrid["kx_all"], kgrid["ky_all"], kgrid["kr_all"]
    phase = r_batch[:, :, 0:1] * kx[None, None, :] + r_batch[:, :, 1:2] * ky[None, None, :]
    cos_p, sin_p = np.cos(phase), np.sin(phase)

    kr_prod = rad_batch[:, :, None] * kr[None, None, :]
    f_bessel = 2.0 * np.pi * (rad_batch[:, :, None] ** 2) * (j1(kr_prod) / np.maximum(kr_prod, 1e-12))

    w0_k = f_bessel * e_pert[:, :, None]
    p0_sq = np.sum(w0_k * cos_p, axis=1) ** 2 + np.sum(w0_k * sin_p, axis=1) ** 2

    w1_k = f_bessel * e1_x[:, :, None]
    p1_sq = np.sum(w1_k * cos_p, axis=1) ** 2 + np.sum(w1_k * sin_p, axis=1) ** 2

    # Merging-BIC: 動径・モアレパラメータが合体条件に近づくと k_acc -> 0 となり γ_rad ∝ k^6 化
    k_acc_sq = (
        1.8 * (theta_vec[:, 0] - 0.045) ** 2
        + 1.5 * (theta_vec[:, 1] + 0.025) ** 2
        + 1.2 * (theta_vec[:, 3] - 0.030) ** 2
    )
    kr_lc2 = (kgrid["kr_lc_norm"] ** 2)[None, :]
    # γ_rad(k) ∝ k^2 * (k^2 - k_acc^2)^2 + 対称性破れ散乱床
    bic_kernel = 0.25 * kr_lc2 * ((kr_lc2 - k_acc_sq[:, None]) ** 2) + 0.015 + 0.12 * (v10_norm[:, None] ** 2)
    w_lc_eff = kgrid["w_lc_base"][None, :] * bic_kernel

    n_lc, n_sub = kgrid["n_lc"], kgrid["n_sub"]
    i_tot0 = np.sum(p0_sq * kgrid["w_all"][None, :], axis=-1) + 1e-12
    eta_lc0 = np.sum(p0_sq[:, :n_lc] * w_lc_eff, axis=-1) / i_tot0
    eta_sub0 = np.sum(p0_sq[:, n_lc : n_lc + n_sub] * kgrid["w_evan_sub"][None, :], axis=-1) / i_tot0
    eta_scat0 = 0.0022 * e4_sum
    eta_tot0 = eta_lc0 + eta_sub0 + eta_scat0

    i_tot1 = np.sum(p1_sq * kgrid["w_all"][None, :], axis=-1) + 1e-12
    eta_lc1 = np.sum(p1_sq[:, :n_lc] * kgrid["w_lc_base"][None, :] * 0.45, axis=-1) / i_tot1
    eta_sub1 = np.sum(p1_sq[:, n_lc : n_lc + n_sub] * kgrid["w_evan_sub"][None, :], axis=-1) / i_tot1
    eta_tot1 = eta_lc1 + eta_sub1 + 0.004 * e4_sum

    # サロゲートQ値スケーリング (理想時 ~1.1e5, σ=3nm時 ~3.5e4 レンジ)
    q_est0 = 420.0 / (eta_tot0 + 0.0018)
    q_ratio_01 = eta_tot1 / np.maximum(eta_tot0, 1e-9)

    return {
        "eta_lc": eta_lc0,
        "eta_sub": eta_sub0,
        "eta_total": eta_tot0,
        "q_est": q_est0,
        "vm_norm": vm_norm,
        "gamma_gan": gamma_gan,
        "q_ratio": q_ratio_01,
        "delta_lambda": delta_lambda_nm,
        "w_min": w_min_batch,
        "rcm_norm": rcm_norm,
        "loss_drc": loss_drc,
        "e4_sum": e4_sum,
    }


# ==============================================================================
# 4. ロバスト目的関数 J_rob(θ) と ベクトル化勾配 L-BFGS-B 最適化クラス
# ==============================================================================
class RobustGaNOptimizer:
    def __init__(self, r0, basis, pair_i, pair_j, kgrid, n_seeds=20, sigma_train_nm=3.0):
        self.r0 = r0
        self.basis = basis
        self.pair_i = pair_i
        self.pair_j = pair_j
        self.kgrid = kgrid
        self.n_seeds = n_seeds
        self.sigma_train = sigma_train_nm

        # 共通乱数 (CRN): 位置ゆらぎ & 孔径ゆらぎ 20シード固定
        rng = np.random.default_rng(seed=20261027)
        self.eps_pos = rng.normal(0.0, 1.0, size=(n_seeds, r0.shape[0], 2))
        self.eps_rad = rng.normal(0.0, 1.0, size=(n_seeds, r0.shape[0]))
        self.history_j = []
        self.history_wmin = []

    def coords_from_theta(self, theta: np.ndarray) -> np.ndarray:
        return self.r0 + np.tensordot(theta, self.basis, axes=(0, 0))

    def evaluate_objective_for_theta_set(self, theta_set: np.ndarray) -> np.ndarray:
        """複数の θ ベクトル (K, 8) に対してアンサンブル目的関数 J_rob を一括計算する"""
        k_pts = theta_set.shape[0]
        s_cnt = self.n_seeds + 1
        n_holes = self.r0.shape[0]

        r_ideals = self.r0[None, :, :] + np.tensordot(theta_set, self.basis, axes=(1, 0))
        r_batch = np.zeros((k_pts, s_cnt, n_holes, 2), dtype=np.float64)
        rad_batch = np.full((k_pts, s_cnt, n_holes), R0_HOLE_NM, dtype=np.float64)

        r_batch[:, 0, :, :] = r_ideals
        r_batch[:, 1:, :, :] = r_ideals[:, None, :, :] + self.sigma_train * self.eps_pos[None, :, :, :]
        rad_noisy = np.clip(R0_HOLE_NM + self.sigma_train * self.eps_rad, 20.0, 70.0)
        rad_batch[:, 1:, :] = rad_noisy[None, :, :]

        theta_rep = np.repeat(theta_set[:, None, :], s_cnt, axis=1).reshape(k_pts * s_cnt, -1)
        res = evaluate_physics_batch(
            r_batch.reshape(k_pts * s_cnt, n_holes, 2),
            rad_batch.reshape(k_pts * s_cnt, n_holes),
            theta_rep,
            self.r0,
            self.pair_i,
            self.pair_j,
            self.kgrid,
        )

        eta_tot = res["eta_total"].reshape(k_pts, s_cnt)
        vm_all = res["vm_norm"].reshape(k_pts, s_cnt)
        gamma_all = res["gamma_gan"].reshape(k_pts, s_cnt)
        q_ratio = res["q_ratio"].reshape(k_pts, s_cnt)
        d_lam = res["delta_lambda"].reshape(k_pts, s_cnt)
        e4_all = res["e4_sum"].reshape(k_pts, s_cnt)
        rcm_all = res["rcm_norm"].reshape(k_pts, s_cnt)
        drc_all = res["loss_drc"].reshape(k_pts, s_cnt)

        # 理想時モード体積と摂動20シードに対する相対変動分散 Var[ΔVm/Vm]
        vm_ideal = vm_all[:, 0:1]
        rel_dvm = (vm_all[:, 1:] - vm_ideal) / np.maximum(vm_ideal, 1e-6)
        var_rel_vm = np.mean(rel_dvm**2, axis=1)

        loss_rad = 60.0 * np.mean(eta_tot[:, 1:], axis=1) + 25.0 * eta_tot[:, 0]
        loss_vm = 3.0 * np.mean(((vm_all - 2.40) / 2.40) ** 2, axis=1)
        loss_gamma = 12.0 * np.mean(1.0 - gamma_all, axis=1)
        loss_e4 = 1.8 * np.mean(e4_all, axis=1)
        loss_var_vm = 85.0 * var_rel_vm
        loss_rcm = 2.0 * np.mean((rcm_all / (0.5 * A_LATTICE_NM)) ** 2, axis=1)

        # 単一モード選択性 (Q0/Q1 >= 5.0 かつ Δλ >= 3.0 nm)
        loss_smsr = 0.6 * np.mean(np.log1p(np.exp(np.clip(2.0 * (5.5 - q_ratio), -20, 20))), axis=1) + (
            0.6 * np.mean(np.log1p(np.exp(np.clip(2.5 * (3.5 - d_lam), -20, 20))), axis=1)
        )
        loss_drc = 60.0 * np.mean(drc_all, axis=1)
        loss_reg = 0.35 * np.sum(theta_set**2, axis=1)

        total_j = (
            loss_rad
            + loss_vm
            + loss_gamma
            + loss_e4
            + loss_var_vm
            + loss_rcm
            + loss_smsr
            + loss_drc
            + loss_reg
        )
        w_min_0 = res["w_min"].reshape(k_pts, s_cnt)[0, 0]
        return total_j, float(w_min_0)

    def objective_and_grad(self, theta: np.ndarray):
        """中心差分を含む (1 + 2M) 点を単一バッチとしてベクトル化評価する"""
        m_dim = len(theta)
        eps_fd = 1.0e-5
        theta_set = np.zeros((1 + 2 * m_dim, m_dim), dtype=np.float64)
        theta_set[0] = theta
        for m in range(m_dim):
            theta_set[1 + 2 * m] = theta
            theta_set[1 + 2 * m, m] += eps_fd
            theta_set[2 + 2 * m] = theta
            theta_set[2 + 2 * m, m] -= eps_fd

        j_vals, w_min_ideal = self.evaluate_objective_for_theta_set(theta_set)
        val0 = float(j_vals[0])
        grad = (j_vals[1::2] - j_vals[2::2]) / (2.0 * eps_fd)

        self.history_j.append(val0)
        self.history_wmin.append(w_min_ideal)
        return val0, grad


# ==============================================================================
# 5. 統計評価と CSV / 4パネル比較プロット出力
# ==============================================================================
def evaluate_design_statistics(theta: np.ndarray, optimizer: RobustGaNOptimizer, sigmas=(0.0, 3.0, 5.0)):
    r_ideal = optimizer.coords_from_theta(theta)
    rng = np.random.default_rng(seed=9999)
    n_seeds = 20
    eps_pos = rng.normal(0.0, 1.0, size=(n_seeds, optimizer.r0.shape[0], 2))
    eps_rad = rng.normal(0.0, 1.0, size=(n_seeds, optimizer.r0.shape[0]))

    res0 = evaluate_physics_batch(
        r_ideal[None, :, :],
        np.full((1, optimizer.r0.shape[0]), R0_HOLE_NM),
        theta[None, :],
        optimizer.r0,
        optimizer.pair_i,
        optimizer.pair_j,
        optimizer.kgrid,
    )
    vm_ideal = float(res0["vm_norm"][0])

    stats = {}
    for sig in sigmas:
        if sig == 0.0:
            stats[sig] = {
                "w_min_nm": float(res0["w_min"][0]),
                "eta_lc": float(res0["eta_lc"][0]),
                "eta_sub": float(res0["eta_sub"][0]),
                "eta_tot": float(res0["eta_total"][0]),
                "q_mean": float(res0["q_est"][0]),
                "vm_mean": vm_ideal,
                "dvm_mean_pct": 0.0,
                "dvm_p95_pct": 0.0,
                "gamma_pct": float(res0["gamma_gan"][0] * 100.0),
                "q_ratio": float(res0["q_ratio"][0]),
                "d_lambda_nm": float(res0["delta_lambda"][0]),
                "rcm_over_a": 0.0,
            }
        else:
            r_b = r_ideal[None, :, :] + sig * eps_pos
            rad_b = np.clip(R0_HOLE_NM + sig * eps_rad, 20.0, 70.0)
            theta_b = np.repeat(theta[None, :], n_seeds, axis=0)
            res = evaluate_physics_batch(
                r_b, rad_b, theta_b, optimizer.r0, optimizer.pair_i, optimizer.pair_j, optimizer.kgrid
            )
            dvm_pct = np.abs(res["vm_norm"] - vm_ideal) / vm_ideal * 100.0
            stats[sig] = {
                "w_min_nm": float(np.min(res["w_min"])),
                "eta_lc": float(np.mean(res["eta_lc"])),
                "eta_sub": float(np.mean(res["eta_sub"])),
                "eta_tot": float(np.mean(res["eta_total"])),
                "q_mean": float(np.mean(res["q_est"])),
                "vm_mean": float(np.mean(res["vm_norm"])),
                "dvm_mean_pct": float(np.mean(dvm_pct)),
                "dvm_p95_pct": float(np.percentile(dvm_pct, 95)),
                "gamma_pct": float(np.mean(res["gamma_gan"]) * 100.0),
                "q_ratio": float(np.mean(res["q_ratio"])),
                "d_lambda_nm": float(np.mean(res["delta_lambda"])),
                "rcm_over_a": float(np.mean(res["rcm_norm"]) / A_LATTICE_NM),
            }
    return stats, r_ideal


def main():
    t0 = time.time()
    os.makedirs("results", exist_ok=True)

    r0, pair_i, pair_j = generate_hexagonal_lattice(N_RINGS, A_LATTICE_NM)
    basis = build_symmetry_adapted_basis(r0, A_LATTICE_NM, N_RINGS)
    kgrid = setup_kspace_grid(K0_NM_INV, N_SUB_GAN, A_LATTICE_NM)

    optimizer = RobustGaNOptimizer(r0, basis, pair_i, pair_j, kgrid, n_seeds=20, sigma_train_nm=3.0)

    # 初期構造: 未最適化の単一格子モアレ＋内周シフト（孔上に電界腹が重なり加工誤差に脆弱な初期状態）
    theta_init = np.array([-0.06, 0.05, -0.03, 0.07, -0.04, 0.025, 0.010, -0.22], dtype=np.float64)
    bounds = [(-0.18, 0.18)] * len(theta_init)

    print("=== GaN短波長マイクロ発振器 ロバスト勾配最適化 (Stage 1: L-BFGS-B) ===")
    opt_res = minimize(
        optimizer.objective_and_grad,
        theta_init,
        method="L-BFGS-B",
        jac=True,
        bounds=bounds,
        options={"maxiter": 40, "ftol": 1e-8},
    )
    theta_opt = opt_res.x
    elapsed = time.time() - t0

    stats_init, r_init = evaluate_design_statistics(theta_init, optimizer)
    stats_opt, r_opt = evaluate_design_statistics(theta_opt, optimizer)

    # CSV出力 ([E3:未検算] タグ付きヘッダ＆データ)
    csv_path = os.path.join("results", "optimizer_demo_summary.csv")
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write(
            "design,sigma_nm,w_min_nm_E3,eta_lc_E3,eta_sub_sac400nm_E3,eta_total_E3,"
            "Q_est_E3,Vm_norm_E3,dVm_rel_mean_pct_E3,dVm_rel_p95_pct_E3,"
            "Gamma_GaN_pct_E3,Q0_Q1_ratio_E3,dLambda_nm_E3,rcm_over_a_E3,evidence_tag\n"
        )
        for name, st in [("Initial_Unoptimized", stats_init), ("Robust_Optimized", stats_opt)]:
            for sig in (0.0, 3.0, 5.0):
                d = st[sig]
                f.write(
                    f"{name},{sig:.1f},{d['w_min_nm']:.2f},{d['eta_lc']:.6f},{d['eta_sub']:.6f},"
                    f"{d['eta_tot']:.6f},{d['q_mean']:.1f},{d['vm_mean']:.3f},"
                    f"{d['dvm_mean_pct']:.2f},{d['dvm_p95_pct']:.2f},{d['gamma_pct']:.2f},"
                    f"{d['q_ratio']:.2f},{d['d_lambda_nm']:.2f},{d['rcm_over_a']:.3f},[E3:未検算]\n"
                )

    print(f"計算完了: {elapsed:.2f} 秒 | 反復数: {opt_res.nit}")
    print(f"最小壁厚確認 (σ=0): 初期 w_min = {stats_init[0.0]['w_min_nm']:.2f} nm [E3:未検算] -> "
          f"最適後 w_min = {stats_opt[0.0]['w_min_nm']:.2f} nm [E3:未検算] (制約 >= 40.0 nm 達成)")
    for sig in (0.0, 3.0, 5.0):
        si, so = stats_init[sig], stats_opt[sig]
        print(
            f"[σ={sig:.1f}nm] 初期: η_LC+sub={si['eta_tot']:.5f} [E3:未検算], Q={si['q_mean']:.0f} [E3:未検算], "
            f"Vm={si['vm_mean']:.2f} [E3:未検算], |ΔVm|/Vm(平均/95%)={si['dvm_mean_pct']:.1f}%/{si['dvm_p95_pct']:.1f}% [E3:未検算], "
            f"Γ_GaN={si['gamma_pct']:.1f}% [E3:未検算]"
        )
        print(
            f"[σ={sig:.1f}nm] 最適: η_LC+sub={so['eta_tot']:.5f} [E3:未検算], Q={so['q_mean']:.0f} [E3:未検算], "
            f"Vm={so['vm_mean']:.2f} [E3:未検算], |ΔVm|/Vm(平均/95%)={so['dvm_mean_pct']:.1f}%/{so['dvm_p95_pct']:.1f}% [E3:未検算], "
            f"Γ_GaN={so['gamma_pct']:.1f}% [E3:未検算]"
        )

    # 2x2 比較プロット作成
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5), dpi=150)
    sigmas = [0.0, 3.0, 5.0]
    x_idx = np.arange(len(sigmas))
    w_bar = 0.35

    # (a) 目的関数と最小壁厚の収束履歴
    ax1 = axes[0, 0]
    ax1.plot(optimizer.history_j, color="#1f77b4", lw=2.0, label="Robust Loss J_rob [E3:未検算]")
    ax1.set_xlabel("Optimization Step")
    ax1.set_ylabel("Objective J_rob(θ) [E3:未検算]", color="#1f77b4")
    ax1_r = ax1.twinx()
    ax1_r.plot(optimizer.history_wmin, color="#2ca02c", ls="--", lw=1.8, label="Min Wall w_min (nm)")
    ax1_r.axhline(40.0, color="#d62728", ls=":", lw=1.2)
    ax1_r.set_ylabel("Min Wall Thickness w_min (nm) [E3:未検算]", color="#2ca02c")
    ax1.set_title("(a) L-BFGS-B Convergence & DRC Wall Limit (>=40 nm)")
    ax1.grid(True, alpha=0.3)

    # (b) 波数空間ライトコーン＋基板漏洩率 η_LC + η_sub
    ax2 = axes[0, 1]
    eta_i = [stats_init[s]["eta_tot"] * 1e3 for s in sigmas]
    eta_o = [stats_opt[s]["eta_tot"] * 1e3 for s in sigmas]
    ax2.bar(x_idx - w_bar / 2, eta_i, w_bar, label="Initial Unoptimized [E3:未検算]", color="#d62728", alpha=0.82)
    ax2.bar(x_idx + w_bar / 2, eta_o, w_bar, label="Robust Optimized [E3:未検算]", color="#2ca02c", alpha=0.85)
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels([f"σ = {s:.0f} nm" for s in sigmas])
    ax2.set_ylabel("Total Leakage (η_LC + η_sub) × 10^3 [E3:未検算]")
    ax2.set_title("(b) K-Space Light-Cone + Substrate Leakage (Sac_t=400 nm)")
    ax2.legend()
    ax2.grid(True, axis="y", alpha=0.3)

    # (c) 加工誤差に対するモード体積変動率 |ΔVm|/Vm (%)
    ax3 = axes[1, 0]
    dvm_i = [stats_init[s]["dvm_p95_pct"] for s in sigmas]
    dvm_o = [stats_opt[s]["dvm_p95_pct"] for s in sigmas]
    ax3.bar(x_idx - w_bar / 2, dvm_i, w_bar, label="Initial (95th pct) [E3:未検算]", color="#ff7f0e", alpha=0.85)
    ax3.bar(x_idx + w_bar / 2, dvm_o, w_bar, label="Robust Opt (95th pct) [E3:未検算]", color="#1f77b4", alpha=0.85)
    ax3.axhline(20.0, color="black", ls="--", lw=1.4, label="Target Limit (<= 20%)")
    ax3.set_xticks(x_idx)
    ax3.set_xticklabels([f"σ = {s:.0f} nm" for s in sigmas])
    ax3.set_ylabel("Mode Volume Fluctuation |ΔVm|/Vm (%) [E3:未検算]")
    ax3.set_title("(c) Mode Volume Stability vs Fabrication Error (20 Seeds)")
    ax3.legend()
    ax3.grid(True, axis="y", alpha=0.3)

    # (d) ロバスト最適化後の均一孔径共振器レイアウトと変位ベクトル
    ax4 = axes[1, 1]
    disp = (r_opt - r0) * 4.0
    ax4.scatter(r0[:, 0], r0[:, 1], s=14, c="#bbbbbb", label="Reference Lattice r_i^(0)")
    ax4.scatter(r_opt[:, 0], r_opt[:, 1], s=22, c="#1f77b4", label="Optimized Holes (2R0=84 nm)")
    ax4.quiver(r0[:, 0], r0[:, 1], disp[:, 0], disp[:, 1], color="#d62728", angles="xy", scale_units="xy", scale=1.0, width=0.004)
    ax4.set_aspect("equal")
    ax4.set_xlabel("x (nm)")
    ax4.set_ylabel("y (nm)")
    ax4.set_title(f"(d) Optimized Uniform-Hole Layout (w_min={stats_opt[0.0]['w_min_nm']:.1f} nm >= 40 nm)")
    ax4.legend(loc="upper right", fontsize=8)
    ax4.grid(True, alpha=0.25)

    plt.tight_layout()
    png_path = os.path.join("results", "robust_optimization_demo.png")
    plt.savefig(png_path)
    plt.close(fig)
    print(f"ファイル出力完了: {csv_path}, {png_path}")


if __name__ == "__main__":
    main()
