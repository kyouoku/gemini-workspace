# EAT サロゲート評価機群 誤差比較・順位相関（Rank Correlation）検証レポート

- 訓練設計数 (`holdout=False`): 6 件 (cand_v2_best, iter1_gaussian_v1, iter2_wide_barrier, unperturbed_a172, unperturbed_a197, env_var_steep_p260)
- 最終確認設計数 (`holdout=True`): 3 件 (iter2_compact_v2, env_var_soft_p195, cand_v2_perturbed_3nm)
- 誤差定義: `Q_ideal`, `Q0_over_Q1` は対数誤差 `|log10(pred/actual)|`、その他は相対誤差 `|pred-actual|/|actual|`
- **順位相関（Spearman $\rho_S$ / Kendall $\tau_K$）**: 進化最適化において設計の優劣判定が 3D FDTD と一致するかを直接定量化（$+1.0$ が完全一致、$0$ が無相関、負値は逆転）。
- FDTD 実測での最高 Q 設計: `iter2_compact_v2` ($Q_{\text{FDTD}} = 5456.3$, 複合 FOM 1位)。

## 1. 順位相関スコア（全 9 設計プール: Spearman $\rho_S$ / Kendall $\tau_K$）

| 評価機 | $\rho_S(Q_{\text{ideal}})$ | $\tau_K(Q_{\text{ideal}})$ | $\rho_S(V_m)$ | $\rho_S(Q_0/Q_1)$ | $\rho_S(\Gamma)$ | $\rho_S(\text{SCORE})$ | $\tau_K(\text{SCORE})$ | 予測 $Q$ 1位設計 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `eat_eval_official` | -0.1000 | -0.0556 | +0.4000 | -0.2594 | +0.1088 | **-0.2833** | **-0.3333** | `unperturbed_a172` |
| `evaluator_e1_fdfd` | -0.0333 | -0.0556 | -0.0833 | -0.0167 | +0.0833 | **-0.1833** | **-0.1667** | `env_var_steep_p260` |
| `evaluator_e2_coupled_mode` | +0.3667 | +0.2778 | +0.2667 | +0.7167 | +0.1833 | **+0.5833** | **+0.3889** | `unperturbed_a172` |
| `evaluator_e3_perturbation` | +0.2008 | +0.1409 | +0.7000 | +0.2845 | -0.0756 | **+0.1500** | **+0.1111** | `unperturbed_a172` |
| `evaluator_e4_gauss_bragg` | -0.7833 | -0.6111 | +0.2333 | -0.0509 | +0.1500 | **-0.1167** | **-0.0556** | `unperturbed_a172` |
| `evaluator_e5_multiscattering` | -0.0167 | -0.1667 | +0.0667 | +0.6167 | +0.4603 | **+0.2167** | **+0.1667** | `cand_v2_perturbed_3nm` |
| `evaluator_e6_regression` | -0.6000 | -0.5000 | +0.2167 | -0.2667 | +0.1219 | **-0.1500** | **-0.1111** | `unperturbed_a172` |
| **surrogate_v3** | +0.9333 | +0.8333 | +0.4667 | +0.6781 | +0.2437 | **+0.9000** | **+0.8333** | `iter2_compact_v2` |
| **ENSEMBLE_WEIGHTED** | +0.0500 | +0.0556 | +0.6667 | +0.2500 | +0.1500 | **+0.0167** | **+0.0000** | `unperturbed_a172` |

## 2. 訓練プール絶対・相対誤差 (`holdout=False`, 重み算出用)

| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 1.0732 | 0.6348 | 1.1266 | 0.2774 | 0.7535 |
| `evaluator_e1_fdfd` | 3.4898 | 0.6710 | 0.4035 | 0.3155 | 1.1763 |
| `evaluator_e2_coupled_mode` | 4.7705 | 0.5911 | 0.3271 | 0.3053 | 0.9975 |
| `evaluator_e3_perturbation` | 2.2809 | 0.2290 | 0.4990 | 0.1784 | 0.7568 |
| `evaluator_e4_gauss_bragg` | 0.3921 | 0.7197 | 0.2593 | 0.1760 | 0.8035 |
| `evaluator_e5_multiscattering` | 2.4600 | 0.9116 | 0.4099 | 0.2857 | 0.8532 |
| `evaluator_e6_regression` | 2.6383 | 0.7675 | 0.3396 | 0.2591 | 0.7115 |
| `surrogate_v3` | 0.0988 | 0.1219 | 0.2811 | 0.0533 | 0.9635 |
| **ENSEMBLE_WEIGHTED** | **1.5290** | **0.4317** | **0.2530** | **0.2248** | **0.7529** |

## 3. Holdout 最終確認誤差 (`holdout=True`, 重み計算から完全除外)

| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.5160 | 0.8998 | 0.9763 | 0.1579 | 0.6751 |
| `evaluator_e1_fdfd` | 2.9980 | 0.5670 | 1.0890 | 0.2062 | 0.3802 |
| `evaluator_e2_coupled_mode` | 4.1679 | 0.4252 | 1.1069 | 0.1793 | 0.9760 |
| `evaluator_e3_perturbation` | 0.6741 | 0.4864 | 0.7047 | 0.0642 | 0.7257 |
| `evaluator_e4_gauss_bragg` | 0.4778 | 0.8727 | 0.9532 | 0.0876 | 0.8519 |
| `evaluator_e5_multiscattering` | 2.0650 | 0.9666 | 0.7310 | 0.1707 | 0.4811 |
| `evaluator_e6_regression` | 2.0415 | 0.8434 | 0.8612 | 0.1474 | 0.5489 |
| `surrogate_v3` | 0.1764 | 0.2520 | 0.1406 | 0.0357 | 0.2043 |
| **ENSEMBLE_WEIGHTED** | **0.6580** | **0.6544** | **0.9312** | **0.1166** | **0.6567** |

## 4. 算出アンサンブル重み (`weights.json`)

| 評価機 | w(Q_ideal) | w(Vm) | w(Q0/Q1) | w(Gamma) | w(delta_lambda) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.2585 | 0.1653 | 0.0000 | 0.1626 | 0.2048 |
| `evaluator_e1_fdfd` | 0.0000 | 0.1585 | 0.1683 | 0.0000 | 0.0000 |
| `evaluator_e2_coupled_mode` | 0.0000 | 0.1754 | 0.2039 | 0.0000 | 0.0000 |
| `evaluator_e3_perturbation` | 0.1351 | 0.3500 | 0.0000 | 0.2513 | 0.2039 |
| `evaluator_e4_gauss_bragg` | 0.3500 | 0.1508 | 0.2653 | 0.2554 | 0.1921 |
| `evaluator_e5_multiscattering` | 0.1302 | 0.0000 | 0.1661 | 0.1590 | 0.1817 |
| `evaluator_e6_regression` | 0.1262 | 0.0000 | 0.1964 | 0.1718 | 0.2175 |

## 5. 外れ値除外（Outlier Rejection）ログ

- 判定ルール: 上位5評価機の予測値群に対し、中央値および MAD に基づくロバスト Z スコア $Z > 2.5$ となる異常値を自動除外。
- 除外後の重み再正規化: 残存評価機（最低3評価機を保証）の重みの合計が常に厳密に 1.0 になるよう再配分。
- 検出イベント数: 4 件

| Split | 設計ID | 物理量 | 除外された評価機 |
|---|---|---|---|
| train | `unperturbed_a172` | `Q_ideal` | `evaluator_e4_gauss_bragg` |
| train | `unperturbed_a197` | `Q_ideal` | `evaluator_e3_perturbation`, `evaluator_e4_gauss_bragg` |
| train | `iter1_gaussian_v1` | `Vm` | `evaluator_e1_fdfd`, `evaluator_e2_coupled_mode` |
| holdout | `iter2_compact_v2` | `Vm` | `evaluator_e2_coupled_mode` |
