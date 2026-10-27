#!/usr/bin/env python3
"""
SPEC-01 (均一孔径 Merging-BIC × ディラック渦 2D モアレレーザー)
多モード結合レート方程式・実効 Purcell 係数・発振閾値・SMSR 再計算ソルバー
対応タスク: G-1 (20261027-05-p1-spec01-rate-eq-recalc)
"""

from pathlib import Path
import numpy as np
import pandas as pd
try:
    from scipy.optimize import brentq, root
except ImportError:
    def brentq(f, a: float, b: float, xtol: float = 1e-14, rtol: float = 1e-14, maxiter: int = 200) -> float:
        fa, fb = float(f(a)), float(f(b))
        if fa == 0.0:
            return a
        if fb == 0.0:
            return b
        for _ in range(maxiter):
            mid = 0.5 * (a + b)
            fmid = float(f(mid))
            if fmid == 0.0 or (b - a) * 0.5 <= xtol + rtol * abs(mid):
                return mid
            if (fa < 0.0 and fmid < 0.0) or (fa > 0.0 and fmid > 0.0):
                a, fa = mid, fmid
            else:
                b, fb = mid, fmid
        return 0.5 * (a + b)

    class _RootResult:
        def __init__(self, x: np.ndarray, success: bool):
            self.x = x
            self.success = success

    def root(fun, x0: np.ndarray, method: str = "hybr", tol: float = 1e-12):
        x = np.array(x0, dtype=float)
        n = len(x)
        for _ in range(120):
            r = np.asarray(fun(x), dtype=float)
            norm_r = float(np.linalg.norm(r))
            if norm_r <= tol:
                return _RootResult(x, True)
            jac = np.zeros((n, n), dtype=float)
            for j in range(n):
                step = 1e-7 * max(1.0, abs(x[j]))
                x_p = x.copy()
                x_p[j] += step
                jac[:, j] = (np.asarray(fun(x_p), dtype=float) - r) / step
            try:
                dx = np.linalg.solve(jac + np.eye(n) * 1e-12, -r)
            except np.linalg.LinAlgError:
                break
            alpha = 1.0
            for _ in range(10):
                x_cand = x + alpha * dx
                if float(np.linalg.norm(fun(x_cand))) < norm_r:
                    x = x_cand
                    break
                alpha *= 0.5
            else:
                x = x + 0.1 * dx
        return _RootResult(x, False)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ==============================================================================
# 1. 物理定数・構造・材料パラメータ定義（単位コメント付き）
# ==============================================================================
RESULTS_DIR = Path(__file__).resolve().parent / "results"

# 基礎物理定数
C_LIGHT_CM_S = 2.99792458e10       # 光速 [cm/s]
HBAR_J_S = 1.054571817e-34         # ディラック定数 [J*s]

# 光学・共振器構造パラメータ (SPEC-01 Section 1)
LAMBDA0_NM = 1550.0                # 基本モード発振波長 [nm]
LAMBDA_PUMP_NM = 980.0             # 光励起波長 [nm]
N_EFF = 3.420                      # スラブ実効屈折率 [-]
N_GROUP = 3.650                    # スラブ群屈折率 [-]
D_CAV_UM = 4.20                    # 実効共振器フットプリント直径 [um]
R0_HOLE_NM = 95.0                  # 均一エッチング孔半径 [nm]
N_HOLES_CAV = 239                  # 共振器直径 4.2um 内の孔数 (4.8um内312孔と面密度整合) [-]
D_QW_TOTAL_NM = 45.5               # 7層MQW 総活性層厚 (6.5 nm * 7) [nm]

# 基本モード (m=0: ディラック渦ゼロモード) & 競合モード (m=1: バンド端モード)
V_M0_NORM = 0.45                   # 基本モード規格化モード体積 V_m0 / (lambda0/n_eff)^3 [-]
V_M1_NORM = 1.80                   # 競合モード規格化モード体積 V_m1 / (lambda0/n_eff)^3 [-]
XI_OVERLAP_0 = 0.30                # 基本モード空間・偏光重なり因子 xi_0 [-]
XI_OVERLAP_1 = 0.15                # 競合モード空間・偏光重なり因子 xi_1 [-]
GAMMA_G0 = 0.88                    # 基本モード利得閉じ込め係数 [-]
GAMMA_G1 = 0.62                    # 競合モード利得閉じ込め係数 [-]
Q1_COMPETING = 2.5e4               # 競合バンド端モード品質係数 Q_1 [-]
DETUNING_FACTOR_1 = 0.85           # 競合モード利得・発光デチューニング減衰因子 [-]
F_BG_LEAKY = 0.25                  # フォトニック結晶スラブ漏れモード背景自然放出比 [-]

# 活性層 (InGaAsP 7x MQW, T = 300 K) 再結合・利得パラメータ
ETA_INJ = 0.40                     # 励起光吸収・活性層キャリア注入効率 [-]
N_TR_CM3 = 1.50e18                 # 透明キャリア密度 [cm^-3]
A_DIFF0_CM2 = 5.0e-16              # 基本モード微分利得係数 a_0 [cm^2]
A_BULK_S1 = 1.0e8                  # バルク非放射再結合係数 A_bulk [s^-1]
V_SURF_CM_S = 1.2e4                # 表面再結合速度 v_s [cm/s]
B_RAD_CM3_S = 1.0e-10              # 2体放射再結合係数 B_rad [cm^3/s]
C_AUG_CM6_S = 3.5e-29              # オージェ再結合係数 C_aug [cm^6/s]

# 非線形利得飽和係数 (光子数基準)
EPS_SELF = 1.5e-7                  # 自己利得飽和係数 epsilon_mm [-]
EPS_CROSS = 2.0e-7                 # 相互利得飽和係数 epsilon_mk [-]

# パラメトリックスイープ条件
Q_EM_LIST = [50.0, 100.0, 500.0, 5000.0, np.inf]
Q0_LIST = [1.0e5, 1.0e6, 6.8e6, 2.5e7]
D_SPOT_UM_LIST = [1.2, 4.2]


# ==============================================================================
# 2. 補助計算関数（幾何学体積・表面再結合・実効Purcell係数・閾値解析解）
# ==============================================================================
def compute_geometry_and_recombination(d_spot_um: float) -> dict:
    """孔充填率、励起活性層体積 V_a、および実効非放射再結合レート A_nr を算出する。"""
    r_cav_cm = (D_CAV_UM * 0.5) * 1.0e-4
    r0_cm = R0_HOLE_NM * 1.0e-7
    d_qw_cm = D_QW_TOTAL_NM * 1.0e-7

    f_fill = N_HOLES_CAV * (r0_cm / r_cav_cm) ** 2
    a_surf_s1 = (2.0 * r0_cm * N_HOLES_CAV) / (r_cav_cm ** 2 * (1.0 - f_fill)) * V_SURF_CM_S
    a_nr_s1 = A_BULK_S1 + a_surf_s1

    r_spot_cm = (d_spot_um * 0.5) * 1.0e-4
    a_spot_cm2 = np.pi * (r_spot_cm ** 2)
    v_active_cm3 = a_spot_cm2 * (1.0 - f_fill) * d_qw_cm

    return {
        "f_fill": f_fill,
        "a_surf_s1": a_surf_s1,
        "a_nr_s1": a_nr_s1,
        "a_spot_cm2": a_spot_cm2,
        "v_active_cm3": v_active_cm3,
    }


def compute_purcell_and_beta(q0: float, q_em: float) -> dict:
    """実効品質係数 Q_eff、Purcell係数 (理想・実効)、および自然放出結合係数 beta を算出する。"""
    fp_ideal = (3.0 / (4.0 * np.pi ** 2)) * (q0 / V_M0_NORM)

    if np.isinf(q_em):
        q_eff0 = q0
        q_eff1 = Q1_COMPETING
    else:
        q_eff0 = (q0 * q_em) / (q0 + q_em)
        q_eff1 = (Q1_COMPETING * q_em) / (Q1_COMPETING + q_em)

    fp0_eff = (3.0 / (4.0 * np.pi ** 2)) * (q_eff0 / V_M0_NORM) * XI_OVERLAP_0
    fp1_eff = (
        (3.0 / (4.0 * np.pi ** 2))
        * (q_eff1 / V_M1_NORM)
        * XI_OVERLAP_1
        * DETUNING_FACTOR_1
    )

    total_norm_rate = fp0_eff + fp1_eff + F_BG_LEAKY
    beta0_eff = fp0_eff / total_norm_rate
    beta1_eff = fp1_eff / total_norm_rate

    return {
        "q_eff0": q_eff0,
        "fp_ideal": fp_ideal,
        "fp0_eff": fp0_eff,
        "fp1_eff": fp1_eff,
        "beta0_eff": beta0_eff,
        "beta1_eff": beta1_eff,
    }


def compute_threshold_analytical(q0: float, q_em: float, d_spot_um: float) -> dict:
    """定常状態レート方程式から閾値キャリア密度 N_th、閾値パワー P_th、閾値励起密度 I_th を算出する。"""
    geom = compute_geometry_and_recombination(d_spot_um)
    purcell = compute_purcell_and_beta(q0, q_em)

    lambda0_cm = LAMBDA0_NM * 1.0e-7
    lambda_p_cm = LAMBDA_PUMP_NM * 1.0e-7
    omega0 = 2.0 * np.pi * C_LIGHT_CM_S / lambda0_cm
    omega_p = 2.0 * np.pi * C_LIGHT_CM_S / lambda_p_cm
    hbar_omega_p_j = HBAR_J_S * omega_p
    v_group_cm_s = C_LIGHT_CM_S / N_GROUP

    gamma_c0 = omega0 / q0
    gamma_c1 = omega0 / Q1_COMPETING

    n_th_cm3 = N_TR_CM3 + gamma_c0 / (GAMMA_G0 * v_group_cm_s * A_DIFF0_CM2)

    beta0 = purcell["beta0_eff"]
    a_nr = geom["a_nr_s1"]
    v_a = geom["v_active_cm3"]
    a_spot = geom["a_spot_cm2"]

    recomb_th_cm3_s = (
        a_nr * n_th_cm3
        + (1.0 - 0.5 * beta0) * B_RAD_CM3_S * (n_th_cm3 ** 2)
        + C_AUG_CM6_S * (n_th_cm3 ** 3)
    )
    p_th_w = (hbar_omega_p_j * v_a / ETA_INJ) * recomb_th_cm3_s
    p_th_uw = p_th_w * 1.0e6
    i_th_kw_cm2 = (p_th_w / a_spot) * 1.0e-3

    return {
        **geom,
        **purcell,
        "omega0": omega0,
        "hbar_omega_p_j": hbar_omega_p_j,
        "v_group_cm_s": v_group_cm_s,
        "gamma_c0": gamma_c0,
        "gamma_c1": gamma_c1,
        "n_th_cm3": n_th_cm3,
        "p_th_w": p_th_w,
        "p_th_uw": p_th_uw,
        "i_th_kw_cm2": i_th_kw_cm2,
    }


# ==============================================================================
# 3. 2モード連立定常レート方程式ソルバー
# ==============================================================================
def solve_two_mode_steady_state(p_pump_w: float, params: dict) -> tuple:
    """
    与えられた励起パワー p_pump_w [W] に対して、キャリア密度 N [cm^-3] と
    2モード光子数 S_0, S_1 [-] の連立定常解を高精度に求める。
    Step 1: 非飽和極限の1変数方程式を brentq で大域求解して初期値を生成。
    Step 2: 非線形利得飽和 (自己・相互飽和) を含む3変数連立系を root (hybr) で解く。
    """
    v_a = params["v_active_cm3"]
    a_nr = params["a_nr_s1"]
    beta0 = params["beta0_eff"]
    beta1 = params["beta1_eff"]
    gamma_c0 = params["gamma_c0"]
    gamma_c1 = params["gamma_c1"]
    v_g = params["v_group_cm_s"]
    hbar_omega_p_j = params["hbar_omega_p_j"]

    g_pump = (ETA_INJ * p_pump_w) / (hbar_omega_p_j * v_a)
    a0_0 = A_DIFF0_CM2
    a0_1 = A_DIFF0_CM2 * DETUNING_FACTOR_1

    n_clamp0 = N_TR_CM3 + gamma_c0 / (GAMMA_G0 * v_g * a0_0)

    def unsat_photons(n_val: float) -> tuple:
        denom0 = gamma_c0 - GAMMA_G0 * v_g * a0_0 * (n_val - N_TR_CM3)
        denom1 = gamma_c1 - GAMMA_G1 * v_g * a0_1 * (n_val - N_TR_CM3)
        spont = B_RAD_CM3_S * (n_val ** 2) * v_a
        s0_val = (beta0 * spont) / max(denom0, 1.0e-30)
        s1_val = (beta1 * spont) / max(denom1, 1.0e-30)
        return s0_val, s1_val

    def unsat_carrier_balance(n_val: float) -> float:
        s0_val, s1_val = unsat_photons(n_val)
        recomb = (
            a_nr * n_val
            + (1.0 - beta0 - beta1) * B_RAD_CM3_S * (n_val ** 2)
            + C_AUG_CM6_S * (n_val ** 3)
        )
        photon_loss = (gamma_c0 * s0_val + gamma_c1 * s1_val) / v_a
        return recomb + photon_loss - g_pump

    n_low = 0.0
    n_high = n_clamp0 * (1.0 - 1.0e-12)
    if unsat_carrier_balance(n_high) < 0.0:
        n_init = n_high
    else:
        n_init = brentq(unsat_carrier_balance, n_low, n_high, xtol=1.0e-14, rtol=1.0e-14)

    s0_init, s1_init = unsat_photons(n_init)
    x_init = np.array([
        np.log(max(n_init / N_TR_CM3, 1.0e-12)),
        np.log(max(s0_init, 1.0e-20)),
        np.log(max(s1_init, 1.0e-20)),
    ])

    def residual_log_vars(x_vec: np.ndarray) -> np.ndarray:
        n_val = N_TR_CM3 * np.exp(np.clip(x_vec[0], -30.0, 5.0))
        s0_val = np.exp(np.clip(x_vec[1], -50.0, 40.0))
        s1_val = np.exp(np.clip(x_vec[2], -50.0, 40.0))

        g0 = a0_0 * (n_val - N_TR_CM3) / (1.0 + EPS_SELF * s0_val + EPS_CROSS * s1_val)
        g1 = a0_1 * (n_val - N_TR_CM3) / (1.0 + EPS_CROSS * s0_val + EPS_SELF * s1_val)

        spont = B_RAD_CM3_S * (n_val ** 2) * v_a
        stim0 = GAMMA_G0 * v_g * g0 * s0_val
        stim1 = GAMMA_G1 * v_g * g1 * s1_val

        res0 = (stim0 + beta0 * spont) / (gamma_c0 * s0_val) - 1.0
        res1 = (stim1 + beta1 * spont) / (gamma_c1 * s1_val) - 1.0

        recomb_tot = a_nr * n_val + B_RAD_CM3_S * (n_val ** 2) + C_AUG_CM6_S * (n_val ** 3)
        stim_tot_density = (stim0 + stim1) / v_a
        res_n = (recomb_tot + stim_tot_density) / g_pump - 1.0

        return np.array([res_n, res0, res1])

    sol = root(residual_log_vars, x_init, method="hybr", tol=1.0e-12)
    n_sol = N_TR_CM3 * np.exp(sol.x[0])
    s0_sol = np.exp(sol.x[1])
    s1_sol = np.exp(sol.x[2])

    return n_sol, s0_sol, s1_sol


# ==============================================================================
# 4. メイン実行・スイープ・プロット生成
# ==============================================================================
def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------------------------------
    # (A) パラメトリックスイープと summary.csv の作成
    # --------------------------------------------------------------------------
    summary_rows = []
    for d_spot_um in D_SPOT_UM_LIST:
        for q0 in Q0_LIST:
            for q_em in Q_EM_LIST:
                params = compute_threshold_analytical(q0, q_em, d_spot_um)
                p_th_w = params["p_th_w"]

                _, s0_10, s1_10 = solve_two_mode_steady_state(10.0 * p_th_w, params)
                _, s0_50, s1_50 = solve_two_mode_steady_state(50.0 * p_th_w, params)

                smsr_10_db = 10.0 * np.log10(s0_10 / s1_10)
                smsr_50_db = 10.0 * np.log10(s0_50 / s1_50)

                summary_rows.append({
                    "Q0": q0,
                    "Q_em": q_em,
                    "D_spot_um": d_spot_um,
                    "Fp_ideal": params["fp_ideal"],
                    "Fp_eff": params["fp0_eff"],
                    "beta_eff": params["beta0_eff"],
                    "N_th_cm3": params["n_th_cm3"],
                    "P_th_uW": params["p_th_uw"],
                    "I_th_kW_cm2": params["i_th_kw_cm2"],
                    "SMSR_at_10Pth_dB": smsr_10_db,
                    "SMSR_at_50Pth_dB": smsr_50_db,
                })

    df_summary = pd.DataFrame(summary_rows)
    csv_path = RESULTS_DIR / "summary.csv"
    df_summary.to_csv(csv_path, index=False, float_format="%.6e")
    print(f"[INFO] Saved parametric sweep summary to: {csv_path}")

    # --------------------------------------------------------------------------
    # (B) プロット1: LL_and_SMSR_curves.png (L-L 曲線・キャリアクランプ・SMSR推移)
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.0))
    p_norm_grid = np.logspace(-2.0, 2.0, 160)

    curve_configs = [
        {"q0": 6.8e6, "q_em": 50.0, "d_spot": 4.2, "label": "RT-MQW ($Q_{em}=50, D=4.2\\ \\mu$m)", "color": "#1f77b4", "ls": "-"},
        {"q0": 6.8e6, "q_em": 50.0, "d_spot": 1.2, "label": "RT-MQW ($Q_{em}=50, D=1.2\\ \\mu$m)", "color": "#ff7f0e", "ls": "-"},
        {"q0": 2.5e7, "q_em": 5000.0, "d_spot": 1.2, "label": "Narrow-QD ($Q_{em}=5000, D=1.2\\ \\mu$m)", "color": "#2ca02c", "ls": "--"},
    ]

    for cfg in curve_configs:
        prm = compute_threshold_analytical(cfg["q0"], cfg["q_em"], cfg["d_spot"])
        p_uw_arr = []
        n_arr = []
        s0_arr = []
        s1_arr = []
        smsr_arr = []

        for ratio in p_norm_grid:
            p_w = ratio * prm["p_th_w"]
            n_val, s0_val, s1_val = solve_two_mode_steady_state(p_w, prm)
            p_uw_arr.append(p_w * 1.0e6)
            n_arr.append(n_val * 1.0e-18)
            s0_arr.append(s0_val)
            s1_arr.append(s1_val)
            smsr_arr.append(10.0 * np.log10(s0_val / s1_val))

        # Panel 1: L-L Curve (S_0 and S_1 vs P_pump [uW])
        axes[0].loglog(p_uw_arr, s0_arr, color=cfg["color"], linestyle=cfg["ls"], lw=2.0, label=f"$S_0$: {cfg['label']}")
        axes[0].loglog(p_uw_arr, s1_arr, color=cfg["color"], linestyle=":", lw=1.4, label=f"$S_1$: {cfg['label']}")

        # Panel 2: Carrier Density Clamping vs P_pump / P_th
        axes[1].semilogx(p_norm_grid, n_arr, color=cfg["color"], linestyle=cfg["ls"], lw=2.0, label=cfg["label"])

        # Panel 3: SMSR [dB] vs P_pump / P_th
        axes[2].semilogx(p_norm_grid, smsr_arr, color=cfg["color"], linestyle=cfg["ls"], lw=2.0, label=cfg["label"])

    axes[0].axvline(0.11, color="red", linestyle="-.", lw=1.2, label="SPEC-01 Claim ($0.11\\ \\mu$W)")
    axes[0].set_xlabel("Pump Power $P_{\\mathrm{pump}}$ [$\\mu$W]")
    axes[0].set_ylabel("Intracavity Photon Number $S_0, S_1$ [-]")
    axes[0].set_title("(a) Two-Mode L-L Curves ($S_0$: Dirac, $S_1$: Band-edge)")
    axes[0].grid(True, which="both", ls=":", alpha=0.6)
    axes[0].legend(fontsize=7.5, loc="lower right")

    axes[1].axhline(N_TR_CM3 * 1.0e-18, color="gray", linestyle="--", lw=1.2, label="$N_{\\mathrm{tr}} = 1.50 \\times 10^{18}\\ \\mathrm{cm}^{-3}$")
    axes[1].axvline(1.0, color="black", linestyle=":", lw=1.0)
    axes[1].set_xlabel("Normalized Pump Power $P_{\\mathrm{pump}} / P_{\\mathrm{th}}$ [-]")
    axes[1].set_ylabel("Carrier Density $N$ [$10^{18}\\ \\mathrm{cm}^{-3}$]")
    axes[1].set_title("(b) Carrier Density Clamping Curve")
    axes[1].grid(True, which="both", ls=":", alpha=0.6)
    axes[1].legend(fontsize=8.0, loc="lower right")

    axes[2].axhline(42.0, color="red", linestyle="-.", lw=1.2, label="SPEC-01 Target (42 dB)")
    axes[2].axvline(1.0, color="black", linestyle=":", lw=1.0)
    axes[2].set_xlabel("Normalized Pump Power $P_{\\mathrm{pump}} / P_{\\mathrm{th}}$ [-]")
    axes[2].set_ylabel("SMSR $= 10\\log_{10}(S_0 / S_1)$ [dB]")
    axes[2].set_title("(c) Side-Mode Suppression Ratio (SMSR)")
    axes[2].grid(True, which="both", ls=":", alpha=0.6)
    axes[2].legend(fontsize=8.0, loc="lower right")

    fig.tight_layout()
    ll_plot_path = RESULTS_DIR / "LL_and_SMSR_curves.png"
    fig.savefig(ll_plot_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[INFO] Saved L-L and SMSR plot to: {ll_plot_path}")

    # --------------------------------------------------------------------------
    # (C) プロット2: Purcell_beta_threshold_map.png (Q_em, Q_0 依存性マップ)
    # --------------------------------------------------------------------------
    fig2, axes2 = plt.subplots(1, 3, figsize=(16.5, 4.8))
    q_em_cont = np.logspace(1.3, 5.5, 200)
    q0_colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]

    for q0_val, col in zip(Q0_LIST, q0_colors):
        fp_list = []
        beta_list = []
        for q_em_val in q_em_cont:
            res_pb = compute_purcell_and_beta(q0_val, q_em_val)
            fp_list.append(res_pb["fp0_eff"])
            beta_list.append(res_pb["beta0_eff"])

        q0_label = f"$Q_0 = {q0_val:.1e}$"
        axes2[0].loglog(q_em_cont, fp_list, color=col, lw=2.0, label=q0_label)
        axes2[1].semilogx(q_em_cont, beta_list, color=col, lw=2.0, label=q0_label)

    axes2[0].axvspan(50.0, 100.0, color="orange", alpha=0.2, label="RT InGaAsP MQW ($Q_{\\mathrm{em}}=50\\text{--}100$)")
    axes2[0].axhline(1.15e5, color="red", linestyle="-.", lw=1.2, label="SPEC-01 Claim ($1.15\\times 10^5$)")
    axes2[0].set_xlabel("Emitter Linewidth Quality Factor $Q_{\\mathrm{em}} = \\lambda_0 / \\Delta\\lambda_{\\mathrm{em}}$ [-]")
    axes2[0].set_ylabel("Effective Purcell Factor $F_{p,\\mathrm{eff}}$ [-]")
    axes2[0].set_title("(a) Clamping of $F_{p,\\mathrm{eff}}$ by Emitter Linewidth")
    axes2[0].grid(True, which="both", ls=":", alpha=0.6)
    axes2[0].legend(fontsize=7.8, loc="upper left")

    axes2[1].axvspan(50.0, 100.0, color="orange", alpha=0.2, label="RT InGaAsP MQW")
    axes2[1].axhline(0.992, color="red", linestyle="-.", lw=1.2, label="SPEC-01 Claim ($\\beta=0.992$)")
    axes2[1].set_xlabel("Emitter Linewidth Quality Factor $Q_{\\mathrm{em}}$ [-]")
    axes2[1].set_ylabel("Spontaneous Emission Factor $\\beta_{\\mathrm{eff}}$ [-]")
    axes2[1].set_title("(b) Dependence of $\\beta_{\\mathrm{eff}}$ on $Q_{\\mathrm{em}}$ and $Q_0$")
    axes2[1].set_ylim(0.50, 1.02)
    axes2[1].grid(True, which="both", ls=":", alpha=0.6)
    axes2[1].legend(fontsize=8.0, loc="lower right")

    q0_cont = np.logspace(4.5, 7.6, 150)
    for d_spot, ls_style, marker_col in [(4.2, "-", "#1f77b4"), (1.2, "--", "#d62728")]:
        for q_em_fixed, alpha_val in [(50.0, 1.0), (5000.0, 0.55)]:
            pth_curve = [
                compute_threshold_analytical(q_val, q_em_fixed, d_spot)["p_th_uw"]
                for q_val in q0_cont
            ]
            axes2[2].loglog(
                q0_cont,
                pth_curve,
                color=marker_col,
                linestyle=ls_style,
                alpha=alpha_val,
                lw=2.0,
                label=f"$D_{{\\mathrm{{spot}}}}={d_spot}\\ \\mu$m, $Q_{{\\mathrm{{em}}}}={int(q_em_fixed)}$",
            )

    axes2[2].axhline(0.11, color="red", linestyle="-.", lw=1.2, label="SPEC-01 Claim ($0.11\\ \\mu$W)")
    axes2[2].set_xlabel("Cavity Quality Factor $Q_0$ [-]")
    axes2[2].set_ylabel("Threshold Pump Power $P_{\\mathrm{th}}$ [$\\mu$W]")
    axes2[2].set_title("(c) Threshold Power $P_{\\mathrm{th}}$ vs $Q_0$ and $D_{\\mathrm{spot}}$")
    axes2[2].set_ylim(0.05, 2000.0)
    axes2[2].grid(True, which="both", ls=":", alpha=0.6)
    axes2[2].legend(fontsize=7.8, loc="center right")

    fig2.tight_layout()
    map_plot_path = RESULTS_DIR / "Purcell_beta_threshold_map.png"
    fig2.savefig(map_plot_path, dpi=180, bbox_inches="tight")
    plt.close(fig2)
    print(f"[INFO] Saved Purcell/beta/threshold map to: {map_plot_path}")


if __name__ == "__main__":
    main()

