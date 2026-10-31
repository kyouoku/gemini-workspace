# EAT アンサンブル評価機群 (`eat/evaluators/`)

本ディレクトリは、EAT（Evolving Agent Teams）の単一サロゲート評価機（`eat/eval.py`）への過適合を防ぎ、FDTD 実測に接地されたマルチサロゲート・アンサンブル評価を行うための個別評価機モジュール群を管理します。

## 評価機一覧

| モジュール | 系統名 | 手法概要 | タスクID |
|:---|:---|:---|:---|
| `evaluator_e1_fdfd.py` | **E1: 有限差分固有モード系** | 有効屈折率法 2D 化 ＋ 2D ヘルムホルツ有限差分固有モード（逆反復法）＋ 2D-k 空間ライトコーン漏洩積算 | `20261030-01` |
| `evaluator_e2_coupled_mode.py` | **E2: 結合モード・格子摂動系** | 1D/2.5D 結合波理論（CMT）＋ 格子摂動散乱行列 ＋ 放射結合積分 | `20261030-02` |
| `evaluator_e3_perturbation.py` | **E3: グリーン関数・多重散乱系** | 2D 点双極子・格子多重極展開・摂動グリーン関数による自己無撞着放射場積算 | `20261030-03` |
| `evaluator_e4_gauss_bragg.py` | **E4: ガウシアン・ブラッグ包絡線系** | 三角格子ブラッグ反射器結合 ＋ 2D ガウシアン包絡線波数分解 ＋ 垂直放射成分解析 | `20261030-04` |
| `evaluator_e5_multiscattering.py` | **E5: 局所散乱・多重干渉系** | 個別孔の 2D ミー散乱係数・干渉行列による局所放射漏洩モデル | `20261030-05` |
| `evaluator_e6_regression.py` | **E6: 物理ガイド回帰・特徴量系** | 幾何学的特徴量（孔変位勾配・壁厚・外径）と物理近似特徴量に基づく回帰モデル | `20261030-06` |

## 共通契約
- 全評価機が `predict(design: dict) -> dict` を公開し、共通物理量（`Q_ideal`, `Q_robust_sigma3`, `Q_retention`, `Vm_over_lambda_n_cubed`, `Q0_over_Q1`, `delta_lambda_nm`, `Gamma_GaN`, `gate_ok`, `gate_violations`, `diagnostics`）を絶対値で返します。
- `sim_runs/20261030-07-eat-fdtd-validation-harness/compare_evaluators.py` によって動的に検出・比較され、FDTD 実測（`validation_pool.csv`）との誤差に基づくアンサンブル重み（`weights.json`）が算出されます。
