# EAT サロゲート評価機群 誤差比較・アンサンブル検証レポート

- 訓練設計数 (`holdout=False`): 6 件 (cand_v2_best, iter1_gaussian_v1, iter2_wide_barrier, unperturbed_a172, unperturbed_a197, env_var_steep_p260)
- 最終確認設計数 (`holdout=True`): 3 件 (iter2_compact_v2, env_var_soft_p195, cand_v2_perturbed_3nm)
- 誤差定義: `Q_ideal`, `Q0_over_Q1` は対数誤差 `|log10(pred/actual)|`、その他は相対誤差 `|pred-actual|/|actual|`
- 外れ値除外（Outlier Rejection）: 有効 (ロバストZスコア閾値 Z > 2.5、最低3評価機保持、重み再正規化和 1.0)

## 1. 訓練プール誤差 (`holdout=False`, 重み算出用)

| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.4253 | 0.6348 | 0.2640 | 0.2774 | 0.7535 |
| `evaluator_e1_fdfd` | 3.4898 | 0.6710 | 0.4035 | 0.3155 | 1.1763 |
| `evaluator_e2_coupled_mode` | 4.7705 | 0.5911 | 0.3271 | 0.3053 | 0.9975 |
| `evaluator_e3_perturbation` | 2.2809 | 0.2290 | 0.4990 | 0.1784 | 0.7568 |
| `evaluator_e4_gauss_bragg` | 0.3921 | 0.7197 | 0.2593 | 0.1760 | 0.8035 |
| `evaluator_e5_multiscattering` | 2.4600 | 0.9116 | 0.4099 | 0.2857 | 0.8532 |
| `evaluator_e6_regression` | 2.6383 | 0.7675 | 0.3396 | 0.2591 | 0.7115 |
| **ENSEMBLE_WEIGHTED** | **0.8482** | **0.4317** | **0.2503** | **0.2248** | **0.7529** |

## 2. Holdout 最終確認誤差 (`holdout=True`, 重み計算から完全除外)

| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.6087 | 0.8998 | 1.0440 | 0.1579 | 0.6751 |
| `evaluator_e1_fdfd` | 2.9980 | 0.5670 | 1.0890 | 0.2062 | 0.3802 |
| `evaluator_e2_coupled_mode` | 4.1679 | 0.4252 | 1.1069 | 0.1793 | 0.9760 |
| `evaluator_e3_perturbation` | 0.6741 | 0.4864 | 0.7047 | 0.0642 | 0.7257 |
| `evaluator_e4_gauss_bragg` | 0.4778 | 0.8727 | 0.9532 | 0.0876 | 0.8519 |
| `evaluator_e5_multiscattering` | 2.0650 | 0.9666 | 0.7310 | 0.1707 | 0.4811 |
| `evaluator_e6_regression` | 2.0415 | 0.8434 | 0.8612 | 0.1474 | 0.5489 |
| **ENSEMBLE_WEIGHTED** | **0.5478** | **0.6544** | **0.9761** | **0.1166** | **0.6567** |

## 3. 算出アンサンブル重み (`weights.json`)

| 評価機 | w(Q_ideal) | w(Vm) | w(Q0/Q1) | w(Gamma) | w(delta_lambda) |
|---|---:|---:|---:|---:|---:|
| `eat_eval_official` | 0.3292 | 0.1653 | 0.2344 | 0.1626 | 0.2048 |
| `evaluator_e1_fdfd` | 0.0000 | 0.1585 | 0.1575 | 0.0000 | 0.0000 |
| `evaluator_e2_coupled_mode` | 0.0000 | 0.1754 | 0.1875 | 0.0000 | 0.0000 |
| `evaluator_e3_perturbation` | 0.1080 | 0.3500 | 0.0000 | 0.2513 | 0.2039 |
| `evaluator_e4_gauss_bragg` | 0.3500 | 0.1508 | 0.2393 | 0.2554 | 0.1921 |
| `evaluator_e5_multiscattering` | 0.1069 | 0.0000 | 0.0000 | 0.1590 | 0.1817 |
| `evaluator_e6_regression` | 0.1060 | 0.0000 | 0.1812 | 0.1718 | 0.2175 |

## 4. 外れ値除外（Outlier Rejection）ログ

- 判定ルール: 上位5評価機の予測値群に対し、中央値および MAD に基づくロバスト Z スコア $Z > 2.5$ となる異常値を自動除外。
- 除外後の重み再正規化: 残存評価機（最低3評価機を保証）の重みの合計が常に厳密に 1.0 になるよう再配分。
- 検出イベント数: 2 件

| Split | 設計ID | 物理量 | 除外された評価機 |
|---|---|---|---|
| train | `iter1_gaussian_v1` | `Vm` | `evaluator_e1_fdfd`, `evaluator_e2_coupled_mode` |
| holdout | `iter2_compact_v2` | `Vm` | `evaluator_e2_coupled_mode` |
