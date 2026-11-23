# 手順書：FDTD 検証ハーネスクリーン再実測 (`v2.0_clean`)

## 目的

レガシー `validation_pool.csv` に混入していた非物理データ（`abs(Q)` 増大モード、空気孔中心での Harminv/再励振プローブ、`[DFT-REEXCITE]` パルス終了前の過渡 DFT 積分、解像度 `32 px/um` の未収束、および 440 nm 固定 `Vm` 規格化・`clad_ratio <= 1.35` クリップ）を一掃し、**5 族 15 設計**（`super_gaussian_chirp`, `unperturbed_lattice`, `disordered_chirp`, `cubic_halo_taper`, `point_defect`）に対する **クリーンな 3D FDTD 正解データ (`validation_pool_v2_clean.csv`)** を HP Z840 上で取得する。

> [!IMPORTANT]
> 履歴保全のため、旧 `validation_pool.csv` は絶対に上書きしないこと。本手順書（`run.py` `v2.0_clean`）は既定で `validation_pool_v2_clean.csv` へ出力する。

## 実行環境（HP Z840 WSL / Linux）

- **マシン / OS**: HP Z840 ワークステーション（WSL Ubuntu / Linux）
- **Conda 環境**: `pmp`（PyMeep / Harminv / MPB）
- **既定解像度**: `48 px/um`（最小壁厚 40 nm に対し ~2 px 以上を確保）
- **収束確認解像度**: `CONVERGENCE_RESOLUTIONS = (48, 64)`（旧 `32 px/um` は廃止済み）
- **MPI コア数**: `mpirun -np 20`（環境に応じて調整可）

## 実行前の事前確認

リポジトリルートへ移動し、15 設計プールの生成と全 21 列スキーマの構文を確認する：

```bash
cd ~/gemini-workspace
conda run -n pmp python3 sim_runs/20261030-07-eat-fdtd-validation-harness/designs_pool.py
conda run -n pmp python3 -m py_compile \
  sim_runs/20261030-07-eat-fdtd-validation-harness/designs_pool.py \
  sim_runs/20261030-07-eat-fdtd-validation-harness/run.py
```

期待結果：`Loaded 15 validation designs across 5 families` と表示され、構文エラーがないこと。

## 手順

### Step 1: 解像度収束テスト (`--convergence`: 48 vs 64 px/um)

アンカー設計 `cand_v2_best` で `48 px/um` と `64 px/um` の収束差を確認し、`convergence_summary_v2_clean.csv` へ退避する：

```bash
conda run -n pmp mpirun -np 20 python3 \
  sim_runs/20261030-07-eat-fdtd-validation-harness/run.py \
  --convergence \
  2>&1 | tee sim_runs/20261030-07-eat-fdtd-validation-harness/convergence_v2_clean.log

cp sim_runs/20261030-07-eat-fdtd-validation-harness/results/summary.csv \
   sim_runs/20261030-07-eat-fdtd-validation-harness/results/convergence_summary_v2_clean.csv
```

ログ上の確認項目：
- `[FDTD-START] ... probe_clr=(...)` の両値が `>= 8.0nm`（誘電体内部配置）であること。
- `48 px/um` と `64 px/um` 間で `lambda0_fdtd_nm` 差が目標 $\le 0.5\%$、`Q_ideal_fdtd` 相対差が基準内（目安 $\le 10\%$）であること。

### Step 2: 5 族 15 設計のクリーン本計算 (`--resolution 48`)

全 15 設計を `48 px/um` で実行し、`validation_pool_v2_clean.csv` を生成する：

```bash
conda run -n pmp mpirun -np 20 python3 \
  sim_runs/20261030-07-eat-fdtd-validation-harness/run.py \
  --resolution 48 \
  --out-csv sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool_v2_clean.csv \
  2>&1 | tee sim_runs/20261030-07-eat-fdtd-validation-harness/run_v2_clean.log
```

### Step 3: （任意・代表設計のみ）外乱ロバスト性実測 (`--robust`)

代表設計に対し $\sigma = 3.0\text{ nm}$・3 シードの外乱下 FDTD（正 `Q` 有効シードのみで平均）を追加実測する場合：

```bash
for did in cand_v2_best eat2_champion_iter13 eat3_iter15_halo h1_defect_a172_r48; do
  conda run -n pmp mpirun -np 20 python3 \
    sim_runs/20261030-07-eat-fdtd-validation-harness/run.py \
    --resolution 48 \
    --design-id "$did" \
    --robust --robust-seeds 3 \
    --out-csv sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool_robust_v2_clean.csv \
    2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/robust_v2_clean.log
done
```

> [!NOTE]
> `--design-id` を指定した場合は `--out-csv` へ追記モード（append）になるため、代表 `--robust` 計測は専用 CSV (`validation_pool_robust_v2_clean.csv`) への出力を推奨する（15 設計本表の重複行混入を防ぐため）。

## 完了後の確認基準

1. **履歴保護**: 旧 `validation_pool.csv` のタイムスタンプおよび内容が変更されていないこと。
2. **モード物理性**: `validation_pool_v2_clean.csv` の全 15 行について、共振設計（`cand_*`, `eat2_*`, `eat3_*`, `h1_defect_a172_r48`, `l3_defect_a172_r48` 等）で `mode_status` が `ok*`、かつ `Q_ideal_fdtd > 0`（旧 `|Q|` フォールバック混入ゼロ）であること。
3. **無摂動ベースラインの識別**: `unperturbed_a172`, `unperturbed_a197`, `unperturbed_a172_r48` で微小共振しか立たない場合は `mode_status = no_positive_q_mode`（`Q_ideal_fdtd = 0.0`）または低 Q 値（概ね $Q < 300$）となること。
4. **プローブ位置と再励振静定**: `run_v2_clean.log` 内で全 15 設計の `probe_clr` が正（$\ge 8.0\text{ nm}$）であり、`[DFT-REEXCITE]` 発火時に `and settling after sources` 経由でパルス完全終了後の DFT 積分が動いていること。
5. **クラッド・体積**: `clad_ratio_fdtd >= 1.0` が上側 `1.35` でクリップされておらず、`Vm_fdtd` が各設計の実測 `lambda0_fdtd_nm` で規格化されていること。
6. **一時ファイル掃除**: `sim_runs/20261030-07-eat-fdtd-validation-harness/results/*.h5` が残存していないこと。

## 途中中断・単体再実行時の復旧手順

- 未完了の `design_id` のみ再実行する場合：
  ```bash
  conda run -n pmp mpirun -np 20 python3 \
    sim_runs/20261030-07-eat-fdtd-validation-harness/run.py \
    --resolution 48 \
    --design-id <未完了design_id> \
    --out-csv sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool_v2_clean.csv \
    2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run_v2_clean.log
  ```
- エラー発生時は末尾トレースバックを保存し、原因解析に添付すること。
