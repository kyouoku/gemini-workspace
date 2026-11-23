# 次世代 EAT 評価機（v4）要件定義書

> **作成日**: 2026-11-23  
> **ステータス**: 要件確定（v1.0・2026-11-23 合意済み）  
> **対象プロジェクト**: GaN 短波長マイクロ発振器（$\lambda_0 = 440\text{ nm}$, $n_{\text{GaN}} = 2.40$, ボウタイ排除・均一円孔・ノイズロバスト穴位置最適化）  
> **対象実行環境**: Lenovo IdeaPad S540-14API（Windows 64-bit / Antigravity / EAT プラグイン）＋ 外部 3D FDTD 検証機（HP Z840 `pmp` 環境）  
> **位置づけ**: 本書は次期評価エポック（Epoch 4）に向けた **Evaluator v4 の要件定義（仕様書）** であり、既存 `eat/eval.py`・`eat/evaluators/**` の指紋（`eval_hash`）は変更しない。

---

## 1. 文書の目的・スコープ・2計算機アーキテクチャ

### 1.1 目的と背景
[`TODO.md`](../../TODO.md) §0 および [`research_policy.md`](../../research_policy.md) §2.2 で定めた GaN 短波長マイクロ発振器（440 nm）の 6 目標（$Q_{\text{ideal}}, Q_{\text{robust}}, V_m, \Delta V_m / \Delta r_{\text{cm}}, Q_0/Q_1\text{・}\Delta\lambda, \Gamma_{\text{GaN}}$）に対し、現行の [`surrogate_v3.py`](../evaluators/v3/surrogate_v3.py)（v3.1）は **11 点の FDTD 結果を暗記するガウス・バンプの集合** と化しており、さらに教師データである [`validation_pool.csv`](../../sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool.csv) にも負の $Q$（増大解）の採用・未収束解像度・DFT 再励振バグが含まれている。

次世代評価機（**Evaluator v4**）では、以下の構造転換を行う：
1. **暗記バンプ・参照格子フィットの全面廃止**: 特定設計を記憶する局所ガウス／シグモイド項と単一三角格子インデックス仮定を撤廃し、**実空間直接離散化による第一原理ベース 2.5D 有効屈折率 TE Maxwell 固有値評価機** へ刷新する。
2. **手元のノート PC（Lenovo IdeaPad S540-14API）での高速・安定 EAT 実行**: 実質利用可能 RAM 約 6 GiB（IDE 稼働時空き約 2 GiB）・4 コア CPU 上で、Antigravity のワーカー並列探索（`probe` / `tournament` / `close-iter`）をスワップや OOM なしに完結させる。
3. **HP Z840 との明確な役割分担**: Z840 のクリーン化 3D FDTD（PyMeep / MPB）は「少数大域物理係数の較正」「Leave-One-Family-Out（LOFO）検証」「信頼領域外（OOD）チャンピオンの最終実証」を担い、IdeaPad S540-14API は高速自律進化ループを担う。

### 1.2 全体アーキテクチャ（2 計算機 × 3 段評価パイプライン）

```mermaid
flowchart LR
    subgraph Laptop["ローカル探索機 (Lenovo IdeaPad S540-14API / Antigravity)"]
        Cand["候補設計 (cavity_design.py)"] --> Pre["Stage 1: eat/prefilter.py (加工制約スクリーニング)"]
        Pre -- "PREFILTER: PASS" --> Probe["Stage 2: eat/probe_eval.py (高速プローブ ng=161)"]
        Pre -- "PREFILTER: FAIL" --> Zero["SCORE: 0 (即却下)"]
        Probe --> Tour["eat_ctl.py tournament / 候補昇格"]
        Tour --> Eval["Stage 3: eat/eval.py (公式評価 ng=201 + 16-MC)"]
        Eval --> Out["SCORE + METRICS_JSON (Pareto/QD & surrogate_monitor)"]
    end
    subgraph Z840["外部 3D 検証機 (HP Z840 / pmp PyMeep・MPB)"]
        Harness["クリーン 3D FDTD ハーネス (run.py 修正版)"] --> Pool["クリーン較正プール (validation_pool.csv)"]
        Pool -- "少数大域係数較正 & LOFO検証" --> Eval
        Out -- "trust_region_status = ood 昇格時" --> Harness
    end
```

---

## 2. 実行環境の実測制約と計算資源予算（`ENV-*`, `NFR-*`）

### 2.1 本機（Lenovo IdeaPad S540-14API）の実測仕様とベンチマーク
本要件定義時点で実機計測したハードウェア・ソフトウェア・ソルバ性能は以下の通りである。

| 項目 | 実測値・構成 | 評価機設計への制約 |
| :--- | :--- | :--- |
| **機種 / OS** | Lenovo IdeaPad S540-14API (`Model 81NH`), Windows 64-bit | Windows ネイティブ Python 実行必須（`run_py.cmd` 経由） |
| **CPU** | AMD Ryzen 5 3500U with Radeon Vega Mobile Gfx（4 物理コア / 8 論理スレッド, 2.1 GHz, 15W モバイル TDP） | 並列実行時の BLAS スレッド過剰競合とサーマルスロットリング回避が必須 |
| **実装 / 利用可能 RAM** | OS 認識総量 **5.94 GiB（6.38 GB）**（実装 8 GB のうち約 2 GB は内蔵 Vega GPU が予約） | Antigravity IDE 稼働中の空きメモリ実測 **約 2.0 GiB**。プロセス群の合算ピークを厳格抑制する必要あり |
| **Python 環境** | Python `3.14.6` (64-bit, `uv`), `numpy` + `scipy` のみ導入済み | `numba`, `torch`, `jax`, `sklearn`, `cython`, `meep`, `tidy3d` は未導入（WSL も WSL 1 のみ） |
| **ソルバ実測: `ng=161`** (`dx=32.5 nm`) | 実対称 `eigsh(k=6)` **0.24 s** (`89.6 MB` Peak) / 複素 PML `eigs(k=6)` **0.69 s** (`116.1 MB` Peak) | `probe_eval.py`（並列探索用）の主解像度として余裕で 1 秒前後運用が可能 |
| **ソルバ実測: `ng=201`** (`dx=26.0 nm`) | 実対称 `eigsh(k=6)` **0.45 s** (`120.9 MB` Peak) / 複素 PML `eigs(k=6)` **1.61 s** (`159.6 MB` Peak) | `eval.py`（公式評価用）の基準解像度として 3–6 秒・200 MB 以下で運用可能 |
| **ソルバ実測: `ng=241`** (`dx=21.7 nm`) | 実対称 `eigsh(k=6)` **0.91 s** (`159.6 MB` Peak) / 複素 PML `eigs(k=6)` **2.84 s** (`214.4 MB` Peak) | FDTD 最小壁厚相当の高精細確認モード（任意設定）として単独実行可能 |

### 2.2 非機能要件（`NFR-01`〜`NFR-06`）

- **`NFR-01` 依存パッケージ制約**:
  評価機本体（`eat/prefilter.py`, `eat/probe_eval.py`, `eat/eval.py`, `eat/evaluators/v4/**`）は **Python 3.14 標準ライブラリ + `numpy` + `scipy` のみ** で動作すること。C コンパイラ、WSL、GPU、外部商用/大型ソルバへの実行時依存を禁止する。
- **`NFR-02` 実行時間予算（本機単体・案 A 確定基準）**:
  - `eat/prefilter.py`: **$\le 0.05\text{ s}$**
  - `eat/probe_eval.py`（`ng=161` + 8-MC）: **$\le 1.5\text{ s}$**（目標 `0.6–1.2 s`）
  - `eat/eval.py`（公式既定 `ng=201` + 16-MC ハイブリッド）: **$\le 10.0\text{ s}$**（目標 `3.0–6.0 s`、ハードタイムアウト上限 `30 s`）
  - `eat_ctl.py verify-iter`（3 回連続評価）が **$30\text{ s}$ 以内** に完了すること。
- **`NFR-03` メモリ使用量上限（Peak Working Set / 1 プロセス・案 A 確定基準）**:
  - `eat/prefilter.py`: **$\le 40\text{ MB}$**
  - `eat/probe_eval.py`（`ng=161`）: **$\le 160\text{ MB}$**
  - `eat/eval.py`（`ng=201`）: **$\le 260\text{ MB}$**（標準実測目標 `~170 MB`）
  - 並列サブエージェントが同時に 2〜3 プロセス評価を実行しても合計メモリ消費が **$\le 750\text{ MB}$** に収まり、Antigravity IDE・OS 用に **$1.2\text{ GiB}$ 以上** の空きを維持すること。
- **`NFR-04` スレッド・並列数制御（Ryzen 5 3500U 最適化）**:
  - `eat/env.json` および評価機エントリポイント先頭（`numpy` / `scipy` インポート前）にて `OMP_NUM_THREADS=2`, `OPENBLAS_NUM_THREADS=2`, `MKL_NUM_THREADS=2`, `NUMEXPR_NUM_THREADS=2` を既定設定すること。
  - 本機上での推奨 EAT 運用上限は `max_team_size <= 3`（Phase 内並列サブエージェント上限 3、同時プローブ上限 2〜3）とする。
- **`NFR-05` 決定論的再現性**:
  - 同一候補設計に対する 3 回連続実行（`eat_ctl.py eval --runs 3`）で、スコア変動が **$0.1\%$ 未満**（原則完全一致）であること。
- **`NFR-06` Fail-Closed（サイレント・フォールバック禁止）**:
  - 例外発生、固有値ソルバ未収束、`NaN`/`Inf` 検出時に、別尺度の旧評価機（`surrogate` v2 等）へ黙ってフォールバックしてはならない。エラー原因を `stderr` へ明示した上で **必ず `SCORE: 0`**（異常終了時は適切な非ゼロ終了コードまたは明確な診断ログ）を返すこと。

---

## 3. EAT（Antigravity プラグイン）統合・3段評価インターフェース要件（`FR-EAT-*`）

[`eat_integrity.py`](../../../eat-antigravity/scripts/eat_integrity.py)、[`eat_tournament.py`](../../../eat-antigravity/scripts/eat_tournament.py)、[`eat_archive.py`](../../../eat-antigravity/scripts/eat_archive.py)、および [`eat_telemetry.py`](../../../eat-antigravity/scripts/eat_telemetry.py) が提供するネイティブ機能と完全に連動するため、以下のインターフェースを必須とする。

- **`FR-EAT-01` 3 段評価ファイルの役割と共通カーネル設計（案 A 採用）**:
  1. `eat/prefilter.py`: `eat_ctl.py probe` / `tournament` が物理ソルバ起動前に自動実行する高速ゲート。`FR-GATE-*` のみ検査し、合格時は `PREFILTER: PASS`、違反時は理由と `PREFILTER: FAIL` を出力する。
  2. `eat/probe_eval.py`: `eat_ctl.py probe --use-probe-eval` で使用する中解像度高速評価機（`ng=161` 複素 PML + 8 シード高速摂動 MC、目標 `0.6–1.2 s`）。
  3. `eat/eval.py`: `eat_ctl.py eval` / `close-iter` / `tournament` の公式評価機（**既定解像度 `ng=201`** 複素 PML + 16 シードハイブリッド MC、目標 `3.0–6.0 s` / Peak `~170 MB`。手動高精細監査用に環境変数 `EAT_EVAL_V4_NG=241` で切替可）。
  - **単一物理カーネル共有**: `probe_eval.py` と `eval.py` は同一パッケージ `eat/evaluators/v4/` を呼び出し、**同一の物理方程式・同一のスコア関数** を使用すること（解像度と MC シード数のみ異なり、尺度ズレによる偽改善を防ぐ）。
- **`FR-EAT-02` `surrogate_monitor` 連動（プローブ／公式整合監視）**:
  - `eat_telemetry.py` の `surrogate_monitor` が各イテレーションの `best_probe_score` と `official_score` の Spearman 相関 $\rho$ を自動追跡できるよう、`probe_eval.py` は `eval.py` と同一スケールのスカラー `SCORE` を出力し、全物理プール上で `probe` と `official` の順位相関 $\rho_S \ge 0.95$ を維持すること。
- **`FR-EAT-03` 候補入力契約（純粋ジオメトリ依存・メタデータ遮断）**:
  - 入力は現行通り `eat/candidate/cavity_design.py` の `build_cavity() -> dict` とし、参照する必須キーは `slab_thickness_nm`（`float`）, `hole_radius_nm`（`float`）, `holes_nm`（`list[tuple[float, float]]` または 3 要素タプル）のみに限定する。
  - **メタデータ非参照原則**: `name`, `ansatz_family`, `params`, `envelope_params`, `lattice_constant_nm` 等の補助辞書は一切評価計算に使用してはならない（完全な幾何座標不変評価を保証）。
- **`FR-EAT-04` 標準出力契約（`SCORE:` ＋ `METRICS_JSON:`）**:
  - 既存の `SCORE: <float>` 最終行に加え、`eat_archive.py` が多目的 Pareto フロンティアおよび MAP-Elites QD アーカイブを自動構築できるよう、1 行 JSON の `METRICS_JSON: {...}` を必ず出力する。
  - `METRICS_JSON` に含める必須キー一覧：

| キー名 | 型 | 単位 / 範囲 | 最適化方向 / 役割 |
| :--- | :---: | :--- | :--- |
| `Q_ideal` | float | $[-]$ | `max`（無摂動品質係数） |
| `Q_rad` | float | $[-]$ | `max`（面外放射限界 Q） |
| `Q_lat` | float | $[-]$ | `max`（面内 PML 漏洩 Q） |
| `Q_robust_sigma3` | float | $[-]$ | `max`（P20 ロバスト Q、主要目的） |
| `Q_retention` | float | $[0, 1]$ | `max`（$Q_{\text{robust}} / Q_{\text{ideal}}$） |
| `Vm_over_lambda_n_cubed` | float | $[(\lambda_0/n_{\text{GaN}})^3]$ | 目標窓 $[1.5, 5.0]$（Pareto 軸 `min` 側監視） |
| `dVm_rel_sigma3nm` | float | $[-]$ | `min`（外乱下 $V_m$ 相対変動 P80） |
| `cm_drift_over_a` | float | $[-]$ | `min`（無摂動重心からの変位 / 代表ピッチ） |
| `Q0_over_Q1` | float | $[-]$ | `max`（基本・次点モード抑圧比） |
| `delta_lambda_nm` | float | $[\text{nm}]$ | `max`（基本・次点モード波長間隔） |
| `lambda0_nm` | float | $[\text{nm}]$ | 基本モード共鳴波長（目標 440.0 nm） |
| `detuning_nm` | float | $[\text{nm}]$ | `min`（$|\lambda_0 - 440.0|$） |
| `Gamma_GaN` | float | $[0, 1]$ | `max`（3D GaN 誘電体エネルギー閉じ込め率） |
| `w_min_nm` | float | $[\text{nm}]$ | 最小誘電体壁厚（$\ge 40.0\text{ nm}$） |
| `all_6_targets_met` | bool | true / false | 全 6 目標＋波長整合達成フラグ |
| `trust_region_status` | str | `in_domain` / `boundary` / `ood` | 信頼領域状態（OOD 検知用） |
| `ood_distance` | float | $[-]$ | `min`（較正領域からの正規化距離） |
| `solver_converged` | bool | true / false | 固有値ソルバ収束フラグ |
| `elapsed_sec` | float | $[\text{s}]$ | 評価実行時間 |
| `peak_ram_mb` | float | $[\text{MB}]$ | 当該評価のピークメモリ |

- **`FR-EAT-05` `pareto_metrics` 設定要件**:
  - Epoch 4 の `state.json`（`eat_archive.py` 連携）には、`Q_robust_sigma3: max`, `Q0_over_Q1: max`, `Gamma_GaN: max`, `Vm_over_lambda_n_cubed: min`, `dVm_rel_sigma3nm: min`, `detuning_nm: min` を設定し、`SCORE` 単一軸に偏らず多様解（高 Q 寄り・超小型 $V_m$ 寄り・波長高精度寄り）をアーカイブ保持できるようにする。
- **`FR-EAT-06` 評価エポック分離・整合保護**:
  - v4 導入時は必ず `eat_ctl.py rebase-eval --reason "Upgrade to Evaluator v4"` により Epoch 4 を開始し、Epoch 1–3 のスコア比較と厳密に分離する。
  - `eat/eval.py`, `eat/probe_eval.py`, `eat/prefilter.py`, `eat/evaluators/**` の全ファイルが `eval_hash` 計算対象および `PreToolUse` フック保護対象に含まれることを検証する。

---

## 4. ハード加工制約・物理ゲート要件（`FR-GATE-*`）

全 3 段（`prefilter`, `probe_eval`, `eval`）が単一の共通ゲートモジュールを呼び出し、以下の **いずれか 1 つでも違反した場合は例外なく `SCORE: 0`（および `PREFILTER: FAIL`）** とする。

- **`FR-GATE-01` スラブ厚**: $140.0\text{ nm} \le t \le 160.0\text{ nm}$。
- **`FR-GATE-02` 均一円孔径・最小孔径（ボウタイ禁止）**:
  - 孔定義は真円座標のみとし、全孔 $i$ で $|r_i - r_0| \le 0.05\text{ nm}$。
  - 最小孔径 $2 r_0 \ge 60.0\text{ nm}$（公差 $-10^{-6}\text{ nm}$）。
- **`FR-GATE-03` 最小誘電体壁厚（重なり・重複禁止）**:
  - 全孔ペア $(i, j)\ (i < j)$ を NumPy ベクトル距離行列で厳密検査し、$w_{ij} = \|\mathbf{r}_i - \mathbf{r}_j\| - (r_i + r_j) \ge 40.0\text{ nm}$ を強制する。
- **`FR-GATE-04` デバイス外径・孔数上限**:
  - 全座標が有限値であること。
  - 外周半径 $\max_i (\|\mathbf{r}_i\| + r_i) \le 2500.0\text{ nm}$（デバイス直径 $D_{\text{device}} \le 5.0\ \mu\text{m}$）。
  - 孔数 $40 \le N_{\text{holes}} \le 900$。
- **`FR-GATE-05` 数値健全性・物理モード存在ゲート**:
  - 固有値ソルバ（`eigs`）が収束し、得られた固有モードが有限値であること。
  - 有効帯域 $\lambda_0 \in [380.0, 520.0]\text{ nm}$ 内に、PML 外スラブ局在エネルギー比率 $\ge 0.50$ の物理的共振モードが少なくとも 1 つ存在すること（境界反射・PML ゴーストモードしか存在しない場合は `SCORE: 0`）。
- **`FR-GATE-06` 製造歩留まりマージン診断**:
  - ハードゲートとは別に、$\sigma_{\text{pos}} = 3.0\text{ nm}, \sigma_r = 3.0\text{ nm}$ 下で孔間壁厚が 0 衝突・40 nm 維持できるかの余裕度指標（例: $w_{\min} - 40.0$、および $3\sigma$ 余裕指標）を診断出力する。

---

## 5. 物理モデリング要件（`FR-PHYS-*`）

v3.1 で判明した全物理・数理バグを根絶するため、以下をすべて満たす物理エンジンを構築する。

- **`FR-PHYS-01` 参照格子フィッティングの完全廃止と実空間直接離散化**:
  - `_fit_reference_lattice_vec` 相当の格子指数推定・参照格子仮定を **完全に廃止** する。
  - 任意の孔集合 $\{(x_i, y_i, r_i)\}$ を、計算領域 $[-L/2, L/2]^2$（例: $L \approx 5.6\ \mu\text{m}$、PML 層含む）上の 2D デカルト格子へ **サブピクセル面積平均化（Subpixel Dielectric Smoothing）** により直接離散化する。
  - これにより、**回転不変（任意角度）・並進不変・鏡映不変** を構造的に保証し、モアレ超格子・ディラック渦・H1/L3 欠陥・正方格子・1D アポダイズナノビーム等、いかなるトポロジーも無変更で評価できること。
  - `outer_harmonic` のような人工的な原点中心閉じ込めポテンシャルを禁止する。
- **`FR-PHYS-02` 3D スラブ TE0 導波路分散の厳密計算**:
  - 誘電体スラブ（屈折率 $n_{\text{GaN}}=2.40$、膜厚 $t$、上下クラッド $n_{\text{clad}}$）の厳密な偶対称 TE0 スラブ導波路超越方程式 $\tan(k_z t/2) = \gamma_z / k_z$ を数値求解し、実効屈折率 $n_{\text{eff}}(\lambda, t)$ と垂直閉じ込め係数 $\Gamma_z(\lambda, t)$ を算出する。
  - $t \in [140, 160]\text{ nm}$ の範囲で $\Gamma_z$ は物理通り単調増加とし、v3.1 で $t=160\text{ nm}$ の $\Gamma_{\text{GaN}}$ を逆に下げていた人為的 `slab_factor = 1 - 0.0008(t-150)^2` を廃止する。
- **`FR-PHYS-03` 2.5D 複素 PML TE Maxwell 固有値ソルバ**:
  - 有効屈折率マップ $\varepsilon_{\text{eff}}(x, y)$（GaN 部は $n_{\text{eff}}^2$、空気孔部は $n_{\text{air}}^2 = 1.00$、境界は調和平均／異方性境界テンソルまたはサブピクセル平均）に対し、ストレッチ座標 PML（座標変換 $\tilde{x} = x + \frac{i}{\omega}\int \sigma_x dx$ 等）を適用した 2D TE Maxwell 演算子：
    $$-\nabla_{\tilde{\mathbf{r}}} \cdot \left( \frac{1}{\varepsilon_{\text{eff}}(\mathbf{r})} \nabla_{\tilde{\mathbf{r}}} H_z \right) = \left(\frac{\omega}{c}\right)^2 H_z$$
    を構築し、ターゲット波数 $k_0^2 = (2\pi / 440\text{ nm})^2$ 近傍のシフト逆反復（`scipy.sparse.linalg.eigs(..., k=6~8, sigma=k0**2)`）で複素固有値 $\tilde{k}_m^2$ と固有モード $H_{z,m}(x, y)$ を直接求解する。
  - 各モード $m$ について、共鳴波長 $\lambda_m = 2\pi / \text{Re}(\tilde{k}_m)$ と面内放射・横漏洩 $Q_{\text{lat}, m} = -\text{Re}(\tilde{k}_m) / (2\,\text{Im}(\tilde{k}_m))$ を直接得る。
- **`FR-PHYS-04` 物理モード選別と $C_{6v}$ 縮退の自動検知**:
  - 求まった複数の複素固有モードから、PML 外の物理領域に電界エネルギーが局在する真の共振器モードを選別し、ターゲット 440 nm 周辺で最も閉じ込めの良い基本モード（Mode 0）と競合次点モード（Mode 1）を特定する。
  - Mode 0 と Mode 1 それぞれの総合 $Q$（$Q_0, Q_1$）と波長 $\lambda_0, \lambda_1$ から、**$Q_0/Q_1$ と $\Delta\lambda = |\lambda_1 - \lambda_0|$ を固有値差から直接算出** する。
  - **必須物理テスト**: 完全な $C_{6v}$ 等方構造（例: 円対称チャープや $\eta=1.00$ の 6 回対称共振器）を入力した場合、双極子または縮退対の分離が $\Delta\lambda \approx 0$・$Q_0/Q_1 \approx 1$ として正しく検知されること（v3.1 のような偽の高 $Q_0/Q_1$ を絶対に出さない）。
- **`FR-PHYS-05` ベクトル電界復元とエイリアシングフリーな 2D FFT 面外放射 $Q_{\text{rad}}$**:
  - 固有関数 $H_z$ から格子上でベクトル TE 電界成分 $\mathbf{E}_\parallel = (E_x, E_y) \propto \frac{1}{\varepsilon_{\text{eff}}}(\partial_y H_z, -\partial_x H_z)$ を計算する。
  - $E_x, E_y$ それぞれの 2D 空間フーリエ変換 $\tilde{E}_x(\mathbf{k}_\parallel), \tilde{E}_y(\mathbf{k}_\parallel)$ を、空気ライトコーン $|\mathbf{k}_\parallel| < n_{\text{clad}} \text{Re}(\tilde{k}_0)$ 内で数値積分し（s/p 偏光放射結合重みと垂直方向放射効率を含む）、面外放射損失 $Q_{\text{rad}}$ を算出する。
  - 格子間隔は `ng=201` で $\Delta x \le 28\text{ nm}$（$k_{\text{Nyq}} \ge 0.11\text{ nm}^{-1} \gg |\mathbf{G}| \approx 0.037\text{ nm}^{-1}$）を満たし、v3.1 で問題だったキャリア折り返しエイリアシングと原点 $r=0$ 特異点を完全に解消する。
  - 理想 $Q$ 値は並列損失和 $1/Q_{\text{ideal}} = 1/Q_{\text{rad}} + 1/Q_{\text{lat}}$ で合成する。
- **`FR-PHYS-06` 単一定義のモード体積 $V_m$ と無クリップ $\Gamma_{\text{GaN}}$**:
  - v3.1 の `ring_expansion` や `vm_pert_norm`・レジーム分岐を全廃し、固有モードの 2D ベクトル電界エネルギー密度 $u_{2\text{D}}(x,y) = \frac{1}{2}\varepsilon_{\text{eff}}(x,y)(|E_x|^2 + |E_y|^2)$ から直接計算する：
    $$V_m = \frac{\left(\int u_{2\text{D}}\,dA\right) \cdot L_{z,\text{eff}}}{\max(u_{2\text{D}}) \cdot (\lambda_0 / n_{\text{GaN}})^3}, \quad L_{z,\text{eff}} = \frac{t}{\Gamma_z}$$
    （※最大値 $\max(u_{2\text{D}})$ の 1 ピクセル離散化スパイクに対する解像度感度を抑えるため、較正係数または局所平滑化定義を採用する場合は `probe`・`official` 間で解像度収束性を検証すること）。
  - 誘電体閉じ込め率 $\Gamma_{\text{GaN}}$ は、面内の GaN 領域エネルギー比率 $\Gamma_{xy,\text{GaN}}$ と垂直閉じ込め係数 $\Gamma_z$ の積（必要に応じ 3D FDTD 較正された単一の誘電体濃縮係数を含む）として算出し、**チャープ構造で $\Gamma_{\text{GaN}} \ge 0.80$ に物理的妥当に到達可能** とする（v3.1 の $< 0.78$ 二重減衰デッドロックを撤廃）。
- **`FR-PHYS-07` 孔径 $r_0$ 感度および将来の下地基板（P3）拡張フック**:
  - すべての孔を実半径 $r_i$ で離散化し、同一格子ピッチのまま $r_0$ を変えたとき（例: $30 \to 55\text{ nm}$）、共鳴波長 $\lambda_0$・$\Gamma_{\text{GaN}}$・$Q$・$V_m$ が実物理通りに連続変化すること。
  - `TODO.md` §0 の P3 フェーズ（犠牲層 `Sac_t = 300–500 nm`, サファイア $n=1.78$ / $\text{SiO}_2$ $n=1.46$ 下地）を見据え、物理パラメータに `n_clad_top`, `n_clad_bot`（v4.0 既定値はいずれも `1.00`）と下地ライトコーン半径を拡張フックとして構造に組み込むこと。

---

## 6. 製造外乱（Monte Carlo）ロバスト性評価要件（`FR-MC-*`）

- **`FR-MC-01` 並列損失則の厳守（乗算減衰の廃止）**:
  - 各外乱実現 $s$ における劣化後 $Q$ 値は、乗算（`Q * atten`）ではなく必ず **損失率の加算則（並列抵抗則）** で計算すること：
    $$\frac{1}{Q_{\text{pert}}^{(s)}} = \frac{1}{Q_{\text{ideal}}} + \frac{1}{Q_{\text{scat}}^{(s)}}$$
  - これにより、$Q_{\text{ideal}} = 200$ 程度の低 $Q$ 構造では外乱の影響が小さく、$Q_{\text{ideal}} = 5\times 10^4$ の高 $Q$ 構造ほど同一 $\sigma = 3\text{ nm}$ に対して $Q_{\text{retention}}$ が厳しく問われる正しいスケーリングを実現する。無摂動格子に対する外乱免除コードも完全に廃止する。
- **`FR-MC-02` 孔位置・孔径双方の誤差印加**:
  - モンテカルロ各試行では、すべての孔 $i$ に対し孔位置摂動 $(\delta x_i, \delta y_i) \sim \mathcal{N}(0, \sigma_{\text{pos}}^2)$ と孔径摂動 $\delta r_i \sim \mathcal{N}(0, \sigma_r^2)$ の**双方**を印加する（既定 $\sigma_{\text{pos}} = \sigma_r = 3.0\text{ nm}$、$\sigma = 5.0\text{ nm}$ ストレス評価を引数切替で実行可能とする）。
  - 孔径誤差 $\delta r_i$ に対する感度がゼロになるバグ（平均半径で上書きする等）を禁止する。
- **`FR-MC-03` 予算内でのハイブリッド物理摂動計算**:
  - IdeaPad S540-14API の時間予算（`probe <= 1.5 s`, `eval <= 10.0 s`）内で実行するため、全 $N_{\text{mc}}$ 試行（`eval.py`: $N_{\text{mc}} = 16$, `probe_eval.py`: $N_{\text{mc}} = 8$）を次の 2 層ハイブリッドで構成する：
    1. **高速境界摂動＋ベクトル放射積分の全試行評価**: 求解済み固有モードの電界 $(E_\parallel, D_\perp)$ を各孔周上でサンプリングし、Johnson-Joannopoulos 境界摂動（$\delta \mathbf{r}_i, \delta r_i$ が誘起する分極双極子モーメント $\mathbf{p}_i^{(s)}$）からライトコーン内放射損失率 $\Gamma_{\text{scat}}^{(s)} = 1/Q_{\text{scat}}^{(s)}$、周波数シフト $\delta\lambda_0^{(s)}$、および局所摂動に対するモード歪み（$\Delta V_m^{(s)}$, 重心ドリフト $\Delta \mathbf{r}_{\text{cm}}^{(s)}$）を NumPy 行列積で一括評価（16 試行合計 `< 0.3 s`）。
    2. **直接摂動固有値クロスチェック（代表シード）**: 最悪側の代表摂動 2〜4 シード（`eval.py` 実行時）について、実際に摂動座標 $(\mathbf{r}_i + \delta\mathbf{r}_i, r_i + \delta r_i)$ で誘電率マップを再構築し、無摂動固有ベクトルの逆反復リファイン（または低コスト再求解）によって **アンダーソン局在（ホットスポット崩壊による $V_m$ 急減・重心暴走）** が発生していないかを実測検証する。
- **`FR-MC-04` 統計量定義の統一**:
  - $Q_{\text{robust}}$: $N_{\text{mc}}$ 試行の P20 保守的下位分位（例: 16 試行中下位 3 番目相当）。
  - `dVm_rel_sigma3nm`: $|V_m^{(s)} - V_{m,\text{ideal}}| / V_{m,\text{ideal}}$ の **P80 保守的分位**（平均値を併せて診断出力し、変数名との乖離をなくす）。
  - `cm_drift_over_a`: 原点 `(0,0)` からの距離ではなく、**無摂動基本モード重心 $\mathbf{r}_{\text{cm},0}$ からの変位 $\|\mathbf{r}_{\text{cm}}^{(s)} - \mathbf{r}_{\text{cm},0}\| / a_{\text{eff}}$**（代表格子間隔 $a_{\text{eff}}$ は全孔最近接距離の中央値として算出のみに使用し、物理計算には使わない）の P80 / 最大値。
- **`FR-MC-05` 監査用シードオフセット対応**:
  - 標準評価は再現性のため固定シード列を使うが、環境変数 `EAT_EVAL_SEED_OFFSET`（既定 `0`）を指定した独立乱数シードで再監査できる機能を必須とし、特定乱数パターンへの過適合を検証可能とする。

---

## 7. アンチ・Goodhart・キャリブレーション・信頼領域要件（`FR-CAL-*`）

- **`FR-CAL-01` 暗記項禁止規約**:
  - 特定設計を記憶・優遇するための局所ガウス関数、シグモイド段差、および設計特徴量（$a, u_r, \text{tail\_ratio}, N$）に基づく `if/elif` レジーム切替を禁止する。
- **`FR-CAL-02` 少数大域パラメータ較正と完全再現性**:
  - 2.5D ソルバから 3D FDTD 実測値へのキャリブレーション自由度は、物理的意味が明確な **大域スケーリング／分散補正係数 最大 6 個以内** に制限する（例：面外放射結合比例定数 $c_{\text{rad}}$、有効垂直長補正係数 $c_z$、スラブ実効誘電率オフセット $\delta\varepsilon_{\text{eff}}$、側壁散乱効率 $c_{\text{scat}}$、$\Gamma_{\text{GaN}}$ 誘電体バンド濃縮係数 $\eta_{\text{diel}}$、モード体積ピーク離散化補正 $c_{V}$）。
  - 較正スクリプト、フィッティングデータ、学習済みパラメータ JSON（`eat/evaluators/v4/calibration.json` 等）はリポジトリ内に分離格納し、再現可能であること。
- **`FR-CAL-03` 厳密な Leave-One-Family-Out（LOFO）検証**:
  - 較正時は設計単体ではなく **設計族（Family）単位** で Holdout を分離し、未知の設計族（例：Super-Gaussian 族だけで較正し、Compact Taper / Halo / H1・L3 族を Holdout 評価、およびその逆）で汎化性能（順位相関・誤差）を検証する。
- **`FR-CAL-04` 信頼領域（OOD）自動検知**:
  - 較正済み設計群がカバーする物理特徴量範囲（実効充填率 $f_{\text{bulk}}$、局所充填率勾配、共鳴波長 $\lambda_0$、計算 $V_m$、PML 外閉じ込め率等）に対する正規化マハラノビス／範囲外距離 `ood_distance` を算出する。
  - `ood_distance` に応じて `trust_region_status`（`in_domain` / `boundary` / `ood`）を出力し、EAT 実行中に `ood` 領域で新記録が出た場合は、自動ログに「HP Z840 3D FDTD チェックポイント検証推奨」の警告メッセージを併記する。

---

## 8. 複合スコア関数改修要件（`FR-SCORE-*`）

- **`FR-SCORE-01` 波長整合項 $f_\lambda$ の導入（段階的ウィンドウ採用）**:
  - `TODO.md` §0 の確定仕様 $\lambda_0 = 440.0\text{ nm}$ を担保しつつ初期大域探索での局所解閉じ込めを防ぐため、離調 $\Delta_{\text{target}} = |\lambda_0 - 440.0|\text{ nm}$ に対して以下の **段階的（3 ゾーン）滑らかペナルティ乗数** $f_\lambda(\Delta_{\text{target}})$ を導入する：
    1. **$\Delta_{\text{target}} \le 5.0\text{ nm}$**: 減点なし（満点領域、`all_6_targets_met` マイルストーン条件）。
    2. **$5.0 < \Delta_{\text{target}} \le 15.0\text{ nm}$**: 初期探索・構造遷移を許容する緩やかな $C^1$ 滑らか減衰領域。
    3. **$\Delta_{\text{target}} > 15.0\text{ nm}$**: 急減衰領域（さらに有効帯域ゲート $[380.0, 520.0]\text{ nm}$ 外は `FR-GATE-05` により `SCORE: 0`）。
- **`FR-SCORE-02` $C^1$ 滑らかなモード体積報酬 $f_{vm}$**:
  - v3.1 の $V_m = 1.5$ における `1.044 → 1.000` の不連続段差と $V_m = 5.0$ の折れを解消する。
  - 目標窓 $[1.5, 5.0]\,(\lambda_0/n_{\text{GaN}})^3$ の内側で $C^1$ 連続かつ滑らかな単峰（最適帯 $V_m \approx 2.2\text{〜}3.2$）とし、窓境界（特に `4.998` 張り付き）を防止する。
- **`FR-SCORE-03` 全 $Q$ 領域での勾配維持と二重計上解消**:
  - $Q \le 120$ の平坦床を撤廃し（例: $\log_{10}(1 + Q / 50)$ 型）、$Q \approx 50 \to 500 \to 5\times 10^4$ の全領域で正の最適化勾配を提供する。
  - `f_q_robust` 内に `q_retention` を重複乗算していた構造および `0.345` 以上での頭打ちを整理し、`Q_ideal`, `Q_robust`, `Q_retention` の寄与を直交かつ明瞭にする。
- **`FR-SCORE-04` マイルストーン達成フラグ `all_6_targets_met`**:
  - `TODO.md` §0 の 6 目標すべて（$Q_{\text{ideal}} \ge 5.0\times 10^4$, $Q_{\text{robust}} \ge 1.5\times 10^4$, $Q_{\text{retention}} \ge 0.30$, $1.5 \le V_m \le 5.0$, $\Delta V_m / V_m \le 0.20$, $\Delta r_{\text{cm}}/a \le 0.50$, $Q_0/Q_1 \ge 5.0$, $\Delta\lambda \ge 3.0\text{ nm}$, $\Gamma_{\text{GaN}} \ge 0.80$）に加え、厳格側の波長整合条件 $|\lambda_0 - 440.0| \le 5.0\text{ nm}$ を満たした場合に `all_6_targets_met = True` とする。
- **`FR-SCORE-05` 単調性と逆勾配の不在**:
  - `SCORE` 構成関数単体について、各部分指標を目標側へ動かした際に負の微分や不連続ジャンプが生じないことを数理テストで確認する。

---

## 9. 前提要件：HP Z840 3D FDTD 検証ハーネス修正とクリーン較正プール（`PREREQ-FDTD-*`）

Evaluator v4 の較正と検証には、汚染された旧 [`validation_pool.csv`](../../sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool.csv) を破棄し、クリーンな 3D FDTD データを再取得することが不可欠である。

- **`PREREQ-FDTD-01` [`run.py`](../../sim_runs/20261030-07-eat-fdtd-validation-harness/run.py) の `[DFT-REEXCITE]` バグ修正**:
  - 再励振パルス投入時は、ガウシアンパルスの完全終了（`until_after_sources`）後に単一周波数 DFT の蓄積を開始する。
  - 励振点 `pt_core`, `pt_ring` が空気孔内部に落下しないよう、配置前に誘電体領域（$\varepsilon = n_{\text{GaN}}^2$）内であることを検証・自動微小補正する。
- **`PREREQ-FDTD-02` CSV スキーマ拡張と $V_m / \text{clad\_ratio}$ 算出修正**:
  - `validation_pool.csv` に `lambda0_nm`, `mode1_lambda_nm`, `harness_version`, `excitation_mode` 列を追加する。
  - $V_m$ 規格化分母には固定 `440 nm` ではなく実測共鳴波長 $\lambda_0$ を用い、`clad_ratio` のハードクリップ `[1.0, 1.35]` を撤廃（物理的な警告閾値のみ残す）。
- **`PREREQ-FDTD-03` モード抽出条件の厳格化**:
  - 正の減衰モード（$Q > 0$）のみ採用を徹底し、ターゲット帯域 $[1.95, 2.65]\ \mu\text{m}^{-1}$（$\approx 377\text{〜}513\text{ nm}$）において 440 nm からの離調とスラブ内エネルギー集中を考慮した主モード選択へ改善する。
- **`PREREQ-FDTD-04` [`designs_pool.py`](../../sim_runs/20261030-07-eat-fdtd-validation-harness/designs_pool.py) の静的固定化**:
  - `eat2_champion_iter13` 等、可変パス（`eat/candidate/cavity_design.py`）に依存していた設計定義をすべて不変アーカイブパスへ固定し、再実行時の設計取り違えを根絶する。
- **`PREREQ-FDTD-05` 解像度収束検証と多族クリーン再計測（最小セット採用）**:
  - まず `res=48` vs `64 px/μm` の収束差を確認し（最小壁厚・最小孔径に対し十分な格子分割を確保した統一解像度を決定）、旧 9 件の破損行（負 Q・瞬間場・res=32）を完全に置き換える。
  - **最小セット（12〜15 設計・4 族以上、HP Z840 計算目安 4〜6 時間）** として、現行検証プール 11〜12 設計のクリーン再計測に加え、孔径 $r_0$ 掃引（1〜2 点）および H1/L3 基本欠陥（1〜2 点）を同一ハーネス・同一解像度で計測する。
  - さらに代表 **2〜3 設計** について正の $Q$ に限定した `--robust`（$\sigma = 3.0\text{ nm}$, 3 シード）を実測し、並列損失則・外乱係数の較正／検証アンカーとする。

---

## 10. 受入テスト・リリース合格基準（`AC-*`）

Evaluator v4 を Epoch 4 の公式評価機として昇格させる前に、以下の全基準を通過すること。

| ID | 検証カテゴリ | 合格基準（定量・条件） |
| :--- | :--- | :--- |
| **`AC-01`** | **IdeaPad S540-14API 性能・メモリ試験** | 本機上で `prefilter.py` $\le 0.05\text{ s}$ ($\le 40\text{ MB}$)、`probe_eval.py` $\le 1.5\text{ s}$ ($\le 160\text{ MB}$)、`eval.py` $\le 10.0\text{ s}$ ($\le 260\text{ MB}$)。3 プロセス同時実行時でもスワップ／エラーゼロ。 |
| **`AC-02`** | **物理対称性・健全性単体テスト（自動）** | ・**ユークリッド対称性**: 任意回転（5°/15°/30° でスコア・各指標差 $\le 5\%$、60° で $\le 1\%$）、並進（$\pm 30\text{ nm}$ で $\le 3\%$）、鏡映（$\le 0.5\%$）。<br>・**$r_0$ 感度**: $r_0 = 30 \to 55\text{ nm}$ で $\lambda_0$ が青方偏移し、$Q, \Gamma_{\text{GaN}}$ が連続変化する。<br>・**$C_{6v}$ 縮退検知**: 等方共振器（$\eta = 1.00$）で $Q_0/Q_1$ が偽の $\ge 5.0$ を出さない。<br>・**一般トポロジー**: H1 / L3 欠陥で $V_m$ 局在を検出し、正方格子でも破綻しない。<br>・**外乱モデル**: $\sigma_r = 10\text{ nm}$ のみで $Q_{\text{pert}}, V_m$ が有意に劣化。$Q_{\text{ideal}}$ が高い設計ほど並列損失則に従い $Q_{\text{retention}}$ が厳しく評価される。<br>・**$\Gamma_{\text{GaN}}$ 上限解消**: 適切な厚膜・小孔径設計で $\Gamma_{\text{GaN}} \ge 0.80$ に到達可能。<br>・**再現性**: 3 回連続実行分散 $< 0.1\%$。 |
| **`AC-03`** | **FDTD 外部妥当性（LOFO Holdout 基準）** | クリーン FDTD プールに対する **未知族 Holdout** で、$\rho_S(Q_{\text{ideal}}) \ge 0.75$、$\rho_S(V_m) \ge 0.75$、$\rho_S(\text{SCORE}) \ge 0.75$、共鳴波長誤差 $\text{MAE}(\lambda_0) \le 12\text{ nm}$、$\text{MAE}(\Gamma_{\text{GaN}}) \le 0.05$、かつ最前線設計間の順位逆転ゼロ。 |
| **`AC-04`** | **EAT（Antigravity）E2E 統合試験** | Windows PowerShell 上で `eat_ctl.py` の `eval --runs 3`、`probe --use-probe-eval`、`tournament`、`fingerprint`、`METRICS_JSON` 経由の Pareto アーカイブ登録が全件成功する。 |
| **`AC-05`** | **コード・ブラックボックス監査** | 暗記ガウスバンプ不在、メタデータ非参照、Fail-Closed（例外時 `SCORE: 0`）、`eval.py` と `probe_eval.py` の順位相関 $\rho_S \ge 0.95$。 |

---

## 11. 実装フェーズ計画と確定済み設計判断

### 11.1 実装・検証ロードマップ
1. **Phase 1（FDTD 基盤の正常化）**:
   - `PREREQ-FDTD-01`〜`04` を修正後、HP Z840 にて `res=48` vs `64` の収束確認と **最小セット（12〜15 設計・4 族以上＋代表 2〜3 件 `--robust`）** のクリーン再計測を実施し、真の 3D FDTD 教師データを確立する。
2. **Phase 2（Evaluator v4 コア開発・本機単体テスト）**:
   - 本機上で `eat/evaluators/v4/`（2.5D 複素 PML TE Maxwell + ベクトル FFT + 境界摂動 MC）をプロトタイプ実装し、`AC-01`・`AC-02` を完全パスさせる。
3. **Phase 3（少数大域較正・LOFO 検証・EAT Epoch 4 開設）**:
   - Phase 1 のクリーンデータを用いて少数大域パラメータ（$\le 6$ 個）を較正し、`AC-03`（LOFO 基準）をパスした上で `eat/prefilter.py`・`eat/probe_eval.py`・`eat/eval.py`・`eat/env.json` を統合。`rebase-eval` により Epoch 4 を開始し、本機 Antigravity 上で EAT 1 イテレーションの試運転（`AC-04`）を完了する。

### 11.2 確定済み設計判断（2026-11-23 合意）

| 判断項目 | 確定方針 | 採用仕様・運用ポイント |
| :--- | :--- | :--- |
| **1. 公式 `eval.py` 解像度と速度バランス** | **案 A** | `probe_eval.py`: `ng=161` + 8-MC（約 `0.6–1.2 s` / Peak `<= 160 MB`）、公式 `eval.py`: `ng=201` + 16-MC（約 `3–6 s` / Peak `~170 MB`）。手動監査用オプションとして `EAT_EVAL_V4_NG=241` を保持。 |
| **2. Z840 クリーン FDTD 再計測プール規模** | **最小セット** | **12〜15 設計・4 族以上**（現行検証プール＋$r_0$ 掃引＋H1/L3 基本欠陥、Z840 目安 4〜6 時間）＋代表 2〜3 設計の `--robust`（3 シード、正の $Q$ 限定）で早期確立し、必要に応じ OOD チェックポイントで拡張。 |
| **3. $\lambda_0 = 440\text{ nm}$ 離調許容窓** | **段階的** | $\pm 5\text{ nm}$ 内は無減点かつ `all_6_targets_met` 条件、$5\text{〜}15\text{ nm}$ は緩やかな滑らか減衰で初期大域探索を許容、$\pm 15\text{ nm}$ 超で急減衰（$[380, 520]\text{ nm}$ 外はゲート却下）。 |
