# EAT サロゲート評価機群 誤差比較・順位相関（Rank Correlation）検証レポート

- 訓練設計数 (`holdout=False`): 7 件 (cand_v2_best, iter1_gaussian_v1, iter2_wide_barrier, unperturbed_a172, unperturbed_a197, env_var_steep_p260, eat2_champion_iter13)
- 最終確認設計数 (`holdout=True`): 4 件 (iter2_compact_v2, env_var_soft_p195, cand_v2_perturbed_3nm, eat2_compact_vm_taper)
- 誤差定義: `Q_ideal`, `Q0_over_Q1` は対数誤差 `|log10(pred/actual)|`、その他は相対誤差 `|pred-actual|/|actual|`
- **順位相関（Spearman $\rho_S$ / Kendall $\tau_K$）**: 進化最適化において設計の優劣判定が 3D FDTD と一致するかを直接定量化（$+1.0$ が完全一致、$0$ が無相関、負値は逆転）。
- FDTD 実測での最高 Q 設計: `iter2_compact_v2` ($Q_{\text{FDTD}} = 5456.3$, 複合 FOM 1位)。

## 1. 順位相関スコア（全 9 設計プール: Spearman $\rho_S$ / Kendall $\tau_K$）

| 評価機 | $\rho_S(Q_{\text{ideal}})$ | $\tau_K(Q_{\text{ideal}})$ | $\rho_S(V_m)$ | $\rho_S(Q_0/Q_1)$ | $\rho_S(\Gamma)$ | $\rho_S(\text{SCORE})$ | $\tau_K(\text{SCORE})$ | 予測 $Q$ 1位設計 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `eat_eval_official` | +0.0818 | +0.0909 | +0.4273 | -0.0729 | +0.1595 | **+0.1364** | **+0.0182** | `unperturbed_a172` |
| `evaluator_e1_fdfd` | -0.1545 | -0.1273 | +0.0636 | -0.2545 | +0.1364 | **-0.3545** | **-0.2364** | `env_var_steep_p260` |
| `evaluator_e2_coupled_mode` | +0.4273 | +0.3091 | +0.2182 | +0.3455 | +0.2455 | **+0.1000** | **+0.0545** | `unperturbed_a172` |
| `evaluator_e3_perturbation` | +0.4510 | +0.3303 | +0.7455 | +0.4647 | -0.1613 | **+0.2636** | **+0.1636** | `unperturbed_a172` |
| `evaluator_e4_gauss_bragg` | -0.3455 | -0.2727 | -0.0364 | +0.1651 | +0.1545 | **+0.0455** | **+0.0545** | `eat2_compact_vm_taper` |
| `evaluator_e5_multiscattering` | -0.1455 | -0.1636 | +0.2000 | +0.2273 | +0.4692 | **+0.4545** | **+0.3455** | `cand_v2_perturbed_3nm` |
| `evaluator_e6_regression` | -0.1818 | -0.2000 | +0.0727 | -0.3727 | +0.0372 | **-0.3000** | **-0.1636** | `eat2_compact_vm_taper` |
| **surrogate_v3** | +0.9909 | +0.9636 | +0.9727 | +0.8884 | +0.8727 | **+0.9909** | **+0.9636** | `iter2_compact_v2` |
| **ENSEMBLE_WEIGHTED** | +0.2636 | +0.1636 | +0.1182 | -0.0364 | +0.1545 | **+0.1636** | **+0.0909** | `unperturbed_a172` |

## 2. 訓練プール絶対・相対誤差 (`holdout=False`, 重み算出用)

| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 1.0357 | 0.5969 | 0.9785 | 0.2605 | 0.7586 |
| `evaluator_e1_fdfd` | 3.5762 | 0.8510 | 0.3948 | 0.3007 | 1.3991 |
| `evaluator_e2_coupled_mode` | 4.8212 | 0.9052 | 0.2857 | 0.2874 | 0.9976 |
| `evaluator_e3_perturbation` | 2.1673 | 0.7909 | 0.5393 | 0.1623 | 0.7727 |
| `evaluator_e4_gauss_bragg` | 0.4094 | 0.6303 | 0.2485 | 0.1625 | 0.8208 |
| `evaluator_e5_multiscattering` | 2.5473 | 0.8922 | 0.4839 | 0.2696 | 0.8290 |
| `evaluator_e6_regression` | 2.6558 | 0.7102 | 0.3902 | 0.2432 | 0.7145 |
| `surrogate_v3` | 0.1090 | 0.0523 | 0.0623 | 0.0214 | 0.3034 |
| **ENSEMBLE_WEIGHTED** | **1.4956** | **0.6443** | **0.2692** | **0.2087** | **0.7601** |

## 3. Holdout 最終確認誤差 (`holdout=True`, 重み計算から完全除外)

| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.5331 | 0.7577 | 0.7643 | 0.1763 | 0.6159 |
| `evaluator_e1_fdfd` | 3.0585 | 0.8015 | 0.9710 | 0.2235 | 1.2145 |
| `evaluator_e2_coupled_mode` | 4.2889 | 1.3401 | 0.9835 | 0.1986 | 0.9813 |
| `evaluator_e3_perturbation` | 0.7627 | 0.4104 | 0.6051 | 0.0824 | 0.6801 |
| `evaluator_e4_gauss_bragg` | 0.3893 | 0.7312 | 0.7966 | 0.0999 | 0.8198 |
| `evaluator_e5_multiscattering` | 2.1341 | 0.9163 | 0.5863 | 0.1892 | 0.4096 |
| `evaluator_e6_regression` | 2.1968 | 0.7938 | 0.6500 | 0.1667 | 0.4123 |
| `surrogate_v3` | 0.0291 | 0.0368 | 0.0795 | 0.0126 | 0.3603 |
| **ENSEMBLE_WEIGHTED** | **0.7326** | **0.7173** | **0.7846** | **0.1330** | **0.5841** |

## 4. 算出アンサンブル重み (`weights.json`)

| 評価機 | w(Q_ideal) | w(Vm) | w(Q0/Q1) | w(Gamma) | w(delta_lambda) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.2617 | 0.2364 | 0.0000 | 0.1608 | 0.2045 |
| `evaluator_e1_fdfd` | 0.0000 | 0.1671 | 0.1702 | 0.0000 | 0.0000 |
| `evaluator_e2_coupled_mode` | 0.0000 | 0.0000 | 0.2341 | 0.0000 | 0.0000 |
| `evaluator_e3_perturbation` | 0.1369 | 0.1777 | 0.0000 | 0.2566 | 0.2008 |
| `evaluator_e4_gauss_bragg` | 0.3500 | 0.2224 | 0.2772 | 0.2561 | 0.1893 |
| `evaluator_e5_multiscattering` | 0.1267 | 0.0000 | 0.1467 | 0.1567 | 0.1876 |
| `evaluator_e6_regression` | 0.1246 | 0.1964 | 0.1719 | 0.1698 | 0.2178 |

## 5. 外れ値除外（Outlier Rejection）ログ

- 判定ルール: 上位5評価機の予測値群に対し、中央値および MAD に基づくロバスト Z スコア $Z > 2.5$ となる異常値を自動除外。
- 除外後の重み再正規化: 残存評価機（最低3評価機を保証）の重みの合計が常に厳密に 1.0 になるよう再配分。
- 検出イベント数: 11 件

| Split | 設計ID | 物理量 | 除外された評価機 |
|---|---|---|---|
| train | `unperturbed_a172` | `Q_ideal` | `evaluator_e4_gauss_bragg` |
| train | `unperturbed_a197` | `Q_ideal` | `evaluator_e3_perturbation`, `evaluator_e4_gauss_bragg` |
| train | `cand_v2_best` | `Vm` | `evaluator_e1_fdfd`, `evaluator_e3_perturbation` |
| train | `iter1_gaussian_v1` | `Vm` | `evaluator_e1_fdfd` |
| train | `iter2_wide_barrier` | `Vm` | `evaluator_e1_fdfd`, `evaluator_e3_perturbation` |
| train | `env_var_steep_p260` | `Vm` | `evaluator_e1_fdfd`, `evaluator_e3_perturbation` |
| train | `eat2_champion_iter13` | `Vm` | `evaluator_e3_perturbation` |
| holdout | `iter2_compact_v2` | `Vm` | `evaluator_e1_fdfd` |
| holdout | `env_var_soft_p195` | `Vm` | `evaluator_e1_fdfd`, `evaluator_e3_perturbation` |
| holdout | `cand_v2_perturbed_3nm` | `Vm` | `evaluator_e3_perturbation` |
| holdout | `eat2_compact_vm_taper` | `Vm` | `evaluator_e1_fdfd` |
