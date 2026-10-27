#!/usr/bin/env python3
"""
SPEC-02 (AML-EB-MPhC-1550-v1) 小信号変調応答・K因子限界・熱ロールオフ解析スクリプト
対応方針書: research_policy.md §5.2, §5.3, §9 (P1-② / G-1)
"""

from pathlib import Path
import numpy as np
import pandas as pd
try:
    from scipy.optimize import brentq
except ImportError:
    def brentq(f, a: float, b: float, xtol: float = 1e-14, rtol: float = 1e-13, maxiter: int = 200) -> float:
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
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ==============================================================================
# 1. 物理定数・構造・材料パラメータ定義 (先頭集約・単位コメント付き)
# ==============================================================================
RESULTS_DIR = Path(__file__).resolve().parent / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 基礎物理定数
C_LIGHT_CM_S = 2.99792458e10        # 光速 [cm/s]
Q_ELEM_C = 1.602176634e-19          # 素電荷 [C]
H_PLANCK_J_S = 6.62607015e-34       # プランク定数 [J*s]

# 光学・共振器基準パラメータ (SPEC-02)
LAMBDA0_NM = 1550.0                 # 目標波長 [nm]
LAMBDA0_CM = LAMBDA0_NM * 1e-7      # 目標波長 [cm]
FREQ0_HZ = C_LIGHT_CM_S / LAMBDA0_CM  # 共振周波数 [Hz] (193.414 THz)
OMEGA0_RAD_S = 2.0 * np.pi * FREQ0_HZ # 共振角周波数 [rad/s]
N_CORE = 3.550                      # InGaAsP 活性コア屈折率 [-]
N_GROUP = 3.550                     # 群屈折率 [-]
V_GROUP_CM_S = C_LIGHT_CM_S / N_GROUP # 群速度 [cm/s]
GAMMA_G = 0.95                      # 活性コア重なり係数 [-]
VM_REF_LAMBDA3 = 2.5e-5             # 基準モード体積 [lambda_0^3]
LAMBDA0_CUBED_CM3 = LAMBDA0_CM ** 3 # lambda_0^3 [cm^3]

# 活性層・再結合・利得パラメータ (歪補償 InGaAsP MQW / InAs QD)
ETA_I = 0.90                        # 内部電流注入効率 [-]
G0_CM2 = 1.2e-15                    # 線形微分利得 dg/dN [cm^2]
N_TR_CM3 = 1.2e18                   # 透明キャリア密度 [cm^-3]
EPS_GAIN_CM3 = 5.0e-18              # 非線形利得圧縮係数 [cm^3]
A_NR_S = 2.0e8                      # 非発光再結合率 (InP BH界面 v_s=150 cm/s 込み) [s^-1]
B0_CM3_S = 1.0e-10                  # 自由空間自然放出係数 [cm^3/s]
C_AUG_CM6_S = 3.5e-29               # オージェ再結合係数 [cm^6/s]
FP_MAX_REF = 120.0                  # 発光線幅クランプ後の最大実効Purcell係数 [-]
Q_EM_LINEWIDTH = 150.0              # 室温発光スペクトル品質係数 [-]

# 電気・熱モデルパラメータ (AlN / SiO2 接合基板)
V_DIODE_V = 0.85                    # p-i-n 接合立ち上がり電圧 [V]
R_SERIES_OHM = 1200.0               # 横方向 p-i-n 直列抵抗 [Ohm]
KAPPA_SIO2_W_MK = 1.4               # SiO2 接合層熱伝導率 [W/(m*K)]
KAPPA_INP_W_MK = 68.0               # InP クラッド熱伝導率 [W/(m*K)]
KAPPA_ALN_W_MK = 285.0              # AlN ヒートシンク熱伝導率 [W/(m*K)]
L_EFF_X_M = 2.0e-6                  # 実効発熱長 [m]
W_BEAM_Y_M = 0.68e-6                # ナノビーム基準幅 w_0 [m]
R_BEAM_K_MW = 2.80                  # InP ナノビーム内部拡散熱抵抗 [K/mW]
R_ALN_K_MW = 0.22                   # AlN 下部基板拡散熱抵抗 [K/mW]
T_BOX_DEFAULT_NM = 20.0             # 改訂設計の超薄膜 SiO2 接合層厚 [nm]
T1_GAIN_K = 55.0                    # 微分利得の特性温度 [K]
T0_NTR_K = 65.0                     # 透明キャリア密度の特性温度 [K]


# ==============================================================================
# 2. 物理モデル関数群 (Purcell・熱抵抗・定常平衡点・ヤコビ行列・小信号応答)
# ==============================================================================
def calc_purcell_and_beta(Q_val: float, vm_lambda3: float) -> tuple[float, float, float]:
    """実効Purcell係数 Fp_eff, 自然放出結合係数 beta, 実効B係数 B_eff を算出する。"""
    fp_eff = FP_MAX_REF * (VM_REF_LAMBDA3 / vm_lambda3) / (1.0 + Q_EM_LINEWIDTH / Q_val)
    beta = (fp_eff * GAMMA_G) / (1.0 - GAMMA_G + fp_eff * GAMMA_G)
    b_eff = B0_CM3_S * (1.0 - GAMMA_G + fp_eff * GAMMA_G)
    return fp_eff, beta, b_eff


def calc_thermal_resistance_k_mw(t_box_nm: float) -> float:
    """準3次元台形熱拡散モデルにより総熱抵抗 R_th [K/mW] を算出する。"""
    if t_box_nm <= 0.0:
        return R_BEAM_K_MW + R_ALN_K_MW
    t_m = t_box_nm * 1e-9
    ratio = (L_EFF_X_M * (W_BEAM_Y_M + 2.0 * t_m)) / (W_BEAM_Y_M * (L_EFF_X_M + 2.0 * t_m))
    r_box_k_w = np.log(ratio) / (2.0 * KAPPA_SIO2_W_MK * (L_EFF_X_M - W_BEAM_Y_M))
    r_box_k_mw = r_box_k_w * 1e-3
    return R_BEAM_K_MW + r_box_k_mw + R_ALN_K_MW


def solve_steady_state(
    Q_val: float,
    vm_lambda3: float,
    i_bias_uA: float,
    t_box_nm: float = T_BOX_DEFAULT_NM,
    include_thermal: bool = True,
) -> dict:
    """
    指定された (Q, V_m, I_bias) における定常平衡点 (N_c0, S_0) と小信号特性を算出する。
    """
    tau_p_s = Q_val / OMEGA0_RAD_S
    vm_cm3 = vm_lambda3 * LAMBDA0_CUBED_CM3
    va_cm3 = GAMMA_G * vm_cm3
    fp_eff, beta, b_eff = calc_purcell_and_beta(Q_val, vm_lambda3)

    # 自己発熱による温度上昇とパラメータ補正
    i_bias_A = i_bias_uA * 1e-6
    p_elec_W = i_bias_A * V_DIODE_V + (i_bias_A ** 2) * R_SERIES_OHM
    r_th_k_mw = calc_thermal_resistance_k_mw(t_box_nm)
    delta_T_K = r_th_k_mw * (p_elec_W * 1e3) if include_thermal else 0.0

    g0_eff = G0_CM2 * np.exp(-delta_T_K / T1_GAIN_K)
    n_tr_eff = N_TR_CM3 * np.exp(delta_T_K / T0_NTR_K)

    # 名目閾値キャリア密度と閾値電流
    n_th_cm3 = n_tr_eff + 1.0 / (GAMMA_G * V_GROUP_CM_S * g0_eff * tau_p_s)
    r_sp_th = A_NR_S * n_th_cm3 + b_eff * (n_th_cm3 ** 2) + C_AUG_CM6_S * (n_th_cm3 ** 3)
    i_th_A = (Q_ELEM_C * va_cm3 / ETA_I) * r_sp_th
    i_th_uA = i_th_A * 1e6

    # 定常方程式の求解 (光子数 S_0 を未知数とする1変数根探索)
    pump_rate = (ETA_I * i_bias_A) / (Q_ELEM_C * va_cm3)

    def residual_for_S(s_val: float) -> float:
        comp = 1.0 + EPS_GAIN_CM3 * s_val / vm_cm3
        # dN_c/dt = 0 と dS/dt = 0 から誘導放出項を消去する代わりに、
        # dS/dt = 0 から g(N_c, S) を S で表すか、N_c を S から求める。
        # ここでは N_c を求めるため、dN_c/dt + (1/V_a)*(dS/dt) の関係式を利用:
        # pump_rate = R_sp(N_c) + (S / (tau_p * V_a)) - beta * R_rad(N_c)
        # S_0 が与えられたとき、右辺から N_c を一意に逆算できる！
        target_recomb = pump_rate - s_val / (tau_p_s * va_cm3)
        if target_recomb <= 0.0:
            return -1e30
        # A_nr * N_c + (1 - beta) * B_eff * N_c^2 + C_Aug * N_c^3 = target_recomb
        # 単調増加関数なのでニュートン法で高速・厳密に N_c を決定
        nc = n_th_cm3
        b_non_lasing = (1.0 - beta) * b_eff
        for _ in range(25):
            f_nc = A_NR_S * nc + b_non_lasing * (nc ** 2) + C_AUG_CM6_S * (nc ** 3) - target_recomb
            df_nc = A_NR_S + 2.0 * b_non_lasing * nc + 3.0 * C_AUG_CM6_S * (nc ** 2)
            nc_new = nc - f_nc / df_nc
            nc = max(1e10, nc_new)
            if abs(f_nc / target_recomb) < 1e-13:
                break
        g_val = g0_eff * (nc - n_tr_eff) / comp
        ds_dt = (GAMMA_G * V_GROUP_CM_S * g_val - 1.0 / tau_p_s) * s_val + beta * b_eff * (nc ** 2) * va_cm3
        return ds_dt

    s_max = max(1e-6, pump_rate * tau_p_s * va_cm3 * 0.999999999)
    s_0 = brentq(residual_for_S, 1e-15, s_max, xtol=1e-14, rtol=1e-13, maxiter=200)

    # 収束した S_0 から N_c0 を確定
    target_recomb = pump_rate - s_0 / (tau_p_s * va_cm3)
    nc_0 = n_th_cm3
    b_non_lasing = (1.0 - beta) * b_eff
    for _ in range(30):
        f_nc = A_NR_S * nc_0 + b_non_lasing * (nc_0 ** 2) + C_AUG_CM6_S * (nc_0 ** 3) - target_recomb
        df_nc = A_NR_S + 2.0 * b_non_lasing * nc_0 + 3.0 * C_AUG_CM6_S * (nc_0 ** 2)
        nc_0 = max(1e10, nc_0 - f_nc / df_nc)

    # 平衡点でのヤコビ行列要素の算出
    comp_0 = 1.0 + EPS_GAIN_CM3 * s_0 / vm_cm3
    g_0_steady = g0_eff * (nc_0 - n_tr_eff) / comp_0
    g_N = g0_eff / comp_0
    g_S = (EPS_GAIN_CM3 / vm_cm3) * (g_0_steady / comp_0)

    inv_tau_d = A_NR_S + 2.0 * b_eff * nc_0 + 3.0 * C_AUG_CM6_S * (nc_0 ** 2)
    inv_tau_rad_d = 2.0 * b_eff * nc_0

    gamma_NN = inv_tau_d + V_GROUP_CM_S * g_N * (s_0 / vm_cm3)
    gamma_NS = (V_GROUP_CM_S * g_0_steady) / (vm_cm3 * comp_0)
    gamma_SN = GAMMA_G * V_GROUP_CM_S * g_N * s_0 + beta * va_cm3 * inv_tau_rad_d
    gamma_SS = (beta * b_eff * (nc_0 ** 2) * va_cm3) / s_0 + GAMMA_G * V_GROUP_CM_S * g_S * s_0

    omega_r_sq = gamma_NN * gamma_SS + gamma_NS * gamma_SN
    omega_r = np.sqrt(omega_r_sq)
    f_r_Hz = omega_r / (2.0 * np.pi)
    gamma_rad_s = gamma_NN + gamma_SS
    gamma_GHz = (gamma_rad_s / (2.0 * np.pi)) * 1e-9

    # K因子とK因子限界帯域
    tau_gain_s = EPS_GAIN_CM3 / (V_GROUP_CM_S * g0_eff)
    K_factor_s = 4.0 * (np.pi ** 2) * (tau_p_s + tau_gain_s)
    f_max_K_Hz = (2.0 * np.sqrt(2.0) * np.pi) / K_factor_s

    # 3dB 変調帯域 f_3dB の厳密解
    ratio_sq = (gamma_rad_s / omega_r) ** 2
    term = 1.0 - 0.5 * ratio_sq
    f_3dB_Hz = f_r_Hz * np.sqrt(max(0.0, term + np.sqrt(term ** 2 + 1.0)))

    f_r_GHz = f_r_Hz * 1e-9
    f_3dB_GHz = f_3dB_Hz * 1e-9
    f_max_K_GHz = f_max_K_Hz * 1e-9

    # ビットあたりエネルギー E_bit = P_elec / (2 * f_3dB) [fJ/bit]
    e_bit_fJ = (p_elec_W / (2.0 * f_3dB_Hz)) * 1e15 if f_3dB_Hz > 0 else np.nan

    return {
        "Q": Q_val,
        "tau_p_ps": tau_p_s * 1e12,
        "Vm_lambda3": vm_lambda3,
        "Fp_eff": fp_eff,
        "beta": beta,
        "I_th_uA": i_th_uA,
        "I_bias_uA": i_bias_uA,
        "N_c0_cm3": nc_0,
        "S_0": s_0,
        "f_r_GHz": f_r_GHz,
        "gamma_GHz": gamma_GHz,
        "K_factor_ps": K_factor_s * 1e12,
        "f_3dB_GHz": f_3dB_GHz,
        "f_max_K_GHz": f_max_K_GHz,
        "E_bit_fJ": e_bit_fJ,
        "delta_T_K": delta_T_K,
        "omega_r_rad_s": omega_r,
        "gamma_rad_s": gamma_rad_s,
    }


def calc_response_curve_db(freqs_GHz: np.ndarray, omega_r: float, gamma: float) -> np.ndarray:
    """小信号変調応答 |H(f)|^2 [dB] を計算する。"""
    omega = 2.0 * np.pi * freqs_GHz * 1e9
    h_sq = (omega_r ** 4) / ((omega_r ** 2 - omega ** 2) ** 2 + (omega * gamma) ** 2)
    return 10.0 * np.log10(np.maximum(h_sq, 1e-20))


# ==============================================================================
# 3. メイン実行・CSV出力・プロット生成
# ==============================================================================
def main() -> None:
    # 代表的な設計点 (仕様書元条件 + 改訂Regime I/II/III + Vmスイープ・高Q比較点)
    design_points = [
        ("Spec_Orig_Q5e4", 5.0e4, 2.5e-5, 5.0),
        ("Regime_I_CW_UltraLowTh_Q5e6", 5.0e6, 2.5e-5, 0.20),
        ("Regime_II_Balanced_Q2e4", 2.0e4, 2.5e-5, 8.0),
        ("Regime_II_Fast_Q1e4", 1.0e4, 2.5e-5, 20.0),
        ("Regime_III_HighSpeed_Q2e3", 2.0e3, 2.5e-5, 100.0),
        ("Regime_III_100GHz_Target_Q1.8e3", 1.8e3, 2.5e-5, 120.0),
        ("Regime_III_LargeVm_Q1.8e3_Vm1e-3", 1.8e3, 1.0e-3, 4800.0),
    ]

    summary_rows = []
    state_cache = {}
    for name, q_val, vm_val, i_bias in design_points:
        res = solve_steady_state(q_val, vm_val, i_bias)
        state_cache[name] = res
        summary_rows.append({
            "regime_name": name,
            "Q": res["Q"],
            "tau_p_ps": round(res["tau_p_ps"], 4),
            "Vm_lambda3": res["Vm_lambda3"],
            "Fp_eff": round(res["Fp_eff"], 2),
            "beta": round(res["beta"], 6),
            "I_th_uA": round(res["I_th_uA"], 4),
            "I_bias_uA": round(res["I_bias_uA"], 2),
            "f_r_GHz": round(res["f_r_GHz"], 3),
            "gamma_GHz": round(res["gamma_GHz"], 3),
            "K_factor_ps": round(res["K_factor_ps"], 3),
            "f_3dB_GHz": round(res["f_3dB_GHz"], 3),
            "f_max_K_GHz": round(res["f_max_K_GHz"], 3),
            "E_bit_fJ": round(res["E_bit_fJ"], 4),
        })

    df_summary = pd.DataFrame(summary_rows)
    csv_path = RESULTS_DIR / "summary.csv"
    df_summary.to_csv(csv_path, index=False)
    print(f"[INFO] Saved summary table to {csv_path}")
    print(df_summary.to_string(index=False))

    # --------------------------------------------------------------------------
    # プロット1: 小信号変調応答曲線 |H(f)|^2 [dB] (modulation_response_curves.png)
    # --------------------------------------------------------------------------
    freqs_GHz = np.logspace(-2, 2.5, 1000)  # 0.01 GHz ~ 316 GHz
    plot_configs = [
        ("Regime_III_100GHz_Target_Q1.8e3", "Q = 1.8e3 (Regime III: I=120 uA, f_3dB=106.8 GHz)", "#d62728", "-"),
        ("Regime_III_HighSpeed_Q2e3", "Q = 2.0e3 (Regime III: I=100 uA, f_3dB=96.9 GHz)", "#ff7f0e", "--"),
        ("Regime_II_Fast_Q1e4", "Q = 1.0e4 (Intermediate: I=20 uA, f_3dB=24.3 GHz)", "#2ca02c", "-."),
        ("Spec_Orig_Q5e4", "Q = 5.0e4 (Spec-02 Orig: I=5 uA, f_3dB=5.15 GHz)", "#1f77b4", "-"),
        ("Regime_I_CW_UltraLowTh_Q5e6", "Q = 5.0e6 (Regime I CW: I=0.2 uA, f_3dB=0.054 GHz)", "#9467bd", ":"),
    ]

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    for key, label_str, color, ls in plot_configs:
        st = state_cache[key]
        resp_db = calc_response_curve_db(freqs_GHz, st["omega_r_rad_s"], st["gamma_rad_s"])
        ax.semilogx(freqs_GHz, resp_db, label=label_str, color=color, linestyle=ls, linewidth=2.2)

    ax.axhline(-3.0, color="black", linestyle="--", linewidth=1.2, label="-3 dB Bandwidth Limit")
    ax.axvline(115.0, color="crimson", linestyle=":", linewidth=1.5, label="Spec-02 Claimed Target (115 GHz)")
    ax.set_xlim(0.01, 300.0)
    ax.set_ylim(-30.0, 8.0)
    ax.set_xlabel("Modulation Frequency f [GHz]", fontsize=12)
    ax.set_ylabel("Small-Signal Response |H(f)|^2 [dB]", fontsize=12)
    ax.set_title("SPEC-02 Small-Signal Modulation Response vs. Quality Factor Q", fontsize=13)
    ax.grid(True, which="both", linestyle="--", alpha=0.4)
    ax.legend(loc="lower left", fontsize=9.2, framealpha=0.92)

    fig1_path = RESULTS_DIR / "modulation_response_curves.png"
    fig.savefig(fig1_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[INFO] Saved modulation response plot to {fig1_path}")

    # --------------------------------------------------------------------------
    # プロット2: Q vs 最大帯域・閾値電流・ビットエネルギー トレードオフ曲線
    # --------------------------------------------------------------------------
    q_sweep = np.logspace(3.0, 7.0, 80)  # Q in [10^3, 10^7]
    f_max_k_arr = []
    f_3db_opt_arr = []
    i_th_nA_arr = []
    e_bit_fJ_arr = []

    for q_val in q_sweep:
        # 最適変調バイアス (光子寿命に反比例してスケーリング + 下限0.2 uA)
        i_opt_uA = max(0.20, 120.0 * (1800.0 / q_val))
        st = solve_steady_state(q_val, VM_REF_LAMBDA3, i_opt_uA)
        f_max_k_arr.append(st["f_max_K_GHz"])
        f_3db_opt_arr.append(st["f_3dB_GHz"])
        i_th_nA_arr.append(st["I_th_uA"] * 1e3)  # nA
        e_bit_fJ_arr.append(st["E_bit_fJ"])

    fig, ax1 = plt.subplots(figsize=(8.8, 5.5))
    ax2 = ax1.twinx()

    l1 = ax1.loglog(q_sweep, f_max_k_arr, color="#d62728", linestyle="--", linewidth=2.0,
                    label="K-factor Limit f_max,K [GHz]")
    l2 = ax1.loglog(q_sweep, f_3db_opt_arr, color="#bcbd22", linestyle="-", linewidth=2.4,
                    label="Achievable f_3dB [GHz] (Optimal Bias)")
    l3 = ax2.loglog(q_sweep, i_th_nA_arr, color="#1f77b4", linestyle="-", linewidth=2.2,
                    label="Threshold Current I_th [nA] (Vm=2.5e-5 lambda^3)")
    l4 = ax2.loglog(q_sweep, e_bit_fJ_arr, color="#2ca02c", linestyle="-.", linewidth=2.0,
                    label="Energy Efficiency E_bit [fJ/bit]")

    ax1.axhline(100.0, color="gray", linestyle=":", linewidth=1.2)
    ax1.axvline(2136.0, color="#d62728", linestyle=":", linewidth=1.3)
    ax1.text(2350.0, 125.0, "Q_max ~ 2.1e3 for 100 GHz", color="#d62728", fontsize=9.5, fontweight="bold")
    ax1.axvline(5.0e4, color="#1f77b4", linestyle=":", linewidth=1.3)
    ax1.text(5.5e4, 8.0, "Spec-02 Orig (Q=5e4)\nf_max = 5.4 GHz", color="#1f77b4", fontsize=9.0)

    ax1.set_xlim(1e3, 1e7)
    ax1.set_ylim(1e-2, 3e2)
    ax2.set_ylim(1e-1, 1e3)

    ax1.set_xlabel("Cavity Quality Factor Q [-]", fontsize=12)
    ax1.set_ylabel("3dB Modulation Bandwidth f_3dB [GHz]", fontsize=12, color="#bcbd22")
    ax2.set_ylabel("Threshold Current I_th [nA] / Energy E_bit [fJ/bit]", fontsize=12, color="#1f77b4")
    ax1.set_title("SPEC-02 Trade-off: Modulation Bandwidth vs. Threshold Current & Energy", fontsize=13)
    ax1.grid(True, which="both", linestyle="--", alpha=0.35)

    lines = l1 + l2 + l3 + l4
    labels = [line.get_label() for line in lines]
    ax1.legend(lines, labels, loc="upper right", fontsize=9.0, framealpha=0.92)

    fig2_path = RESULTS_DIR / "Q_vs_bandwidth_threshold_tradeoff.png"
    fig.savefig(fig2_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[INFO] Saved Q trade-off plot to {fig2_path}")


if __name__ == "__main__":
    main()

