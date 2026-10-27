# 手順書：20261027-03-p0-ref01-benchmark-driver
  `
## 目的
  `
`research_policy.md` §4.1 および §7.2-7（ロードマップ P0-③、RQ1）に対応し、REF-01（Ouyang et al., *Nature* 2024 `[E1]`）のエッチング直後コールドキャビティ条件と、自研究室 `simulation/run_sim.py` の現行ベースライン条件・整合ツイスト角条件（$m=8, 9$）を同一の 3D FDTD (Meep) ハーネス上で比較実行する。
  `
具体的には以下の4つのプリセットケースについて、`res = 65`（`--res` で変更可）、`eps_averaging = True`、TE偶対称（`pz = +1`）で Harminv 計算および `z = 0` 面内の電界エネルギー密度分布 $\varepsilon(x,y)\vert{}\mathbf{E}(x,y)\vert{}^2$ スライス抽出を行い、共振波長 $\lambda$・品質係数 $Q$・モード局在形状の差異を定量化できれば成功である。
  `
1. `CASE_1_REF01_EXACT`: $a=0.465\ \mu\text{m}, n=3.43, t=0.200\ \mu\text{m}, r/a=85/465, \theta=3.89^\circ (m=8), g=20.0\ \text{nm}, N_{\text{ring}}=8$
2. `CASE_2_LAB_BASELINE`: $a=0.450\ \mu\text{m}, n=3.40, t=0.225\ \mu\text{m}, r/a=0.26, \theta=3.50^\circ, g=9.0\ \text{nm}, N_{\text{ring}}=8$
3. `CASE_3_LAB_COMMENSURATE_M8`: $a=0.450\ \mu\text{m}, n=3.40, t=0.225\ \mu\text{m}, r/a=0.26, \theta=3.89^\circ (m=8), g=9.0\ \text{nm}, N_{\text{ring}}=8$
4. `CASE_4_LAB_COMMENSURATE_M9`: $a=0.450\ \mu\text{m}, n=3.40, t=0.225\ \mu\text{m}, r/a=0.26, \theta=3.48^\circ (m=9), g=9.0\ \text{nm}, N_{\text{ring}}=8$
  `
## 実行環境
  `
- マシン / OS：HP Z840 ワークステーション（WSL2 Ubuntu 22.04 LTS）
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10、PyMeep MPI並列版 `pymeep=*=mpi_mpich_*`）
- 追加ライブラリ：なし（既存環境の `numpy`, `matplotlib`, `meep`, `mpi4py` のみ使用）
- 想定実行時間 / メモリ：20コア MPI 並列実行（`--res 65`、全4ケース＋2Dスライス抽出）で約 25〜45 分 / メモリ使用量 約 10〜16 GB `[E3:未検算]`
  `
## 手順
  `
1. ターミナルを開き、Conda 環境 `pmp` を有効化してリポジトリルートへ移動する。
  `ash
conda activate pmp
cd ~/master-course
```
  `
2. 全4ケースの一括ベンチマークを 20 コア MPI で実行し、標準出力とエラー出力を `run.log` に保存する。
  `ash
mpirun -np 20 python3 sim_runs/20261027-03-p0-ref01-benchmark-driver/run.py \
  --res 65 --case all 2>&1 | tee sim_runs/20261027-03-p0-ref01-benchmark-driver/run.log
```
  `
3. （オプション）特定のケースのみを個別に実行したい場合や、解像度・計算時間を変更して動作確認したい場合は、`--case` や `--res` オプションを指定する。
  `ash
# 例1: CASE_1_REF01_EXACT と CASE_2_LAB_BASELINE の2ケースのみを実行する場合
mpirun -np 20 python3 sim_runs/20261027-03-p0-ref01-benchmark-driver/run.py \
  --res 65 --case CASE_1_REF01_EXACT,CASE_2_LAB_BASELINE \
  2>&1 | tee sim_runs/20261027-03-p0-ref01-benchmark-driver/run.log
  `
# 例2: 単一ケース（CASE_1_REF01_EXACT）のみを実行する場合
mpirun -np 20 python3 sim_runs/20261027-03-p0-ref01-benchmark-driver/run.py \
  --res 65 --case CASE_1_REF01_EXACT \
  2>&1 | tee sim_runs/20261027-03-p0-ref01-benchmark-driver/run_case1.log
```
  `
4. 実行完了後、出力ディレクトリ `sim_runs/20261027-03-p0-ref01-benchmark-driver/results/` 内の生成ファイルを確認する。
  `ash
ls -lh sim_runs/20261027-03-p0-ref01-benchmark-driver/results/
column -s, -t < sim_runs/20261027-03-p0-ref01-benchmark-driver/results/summary.csv
```
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 全ケースの入力条件、算出された `freq_um_inv`, `wavelength_nm`, `Q`, `abs_amp`, `harminv_error`、および REF-01 報告値（$\lambda=1580\ \text{nm}, Q=5700$ `[E1]`）との差分・相対差分比率 | `sim_runs/20261027-03-p0-ref01-benchmark-driver/results/` |
| `benchmark_comparison.png` | PNG | ケース別の共振波長 $\lambda$・品質係数 $Q$ の比較棒グラフおよび $(\lambda, Q)$ 散布図（REF-01 基準線付き） | `sim_runs/20261027-03-p0-ref01-benchmark-driver/results/` |
| `mode_slice_comparison.png` | PNG | `CASE_1_REF01_EXACT`、`CASE_2_LAB_BASELINE`（および最良 $Q$ ケース）の $z=0$ 面内誘電率分布 $\varepsilon(x,y)$ と正規化電界エネルギー密度分布 $\varepsilon(x,y)\vert{}\mathbf{E}(x,y)\vert{}^2$ の比較図 | `sim_runs/20261027-03-p0-ref01-benchmark-driver/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-03-p0-ref01-benchmark-driver/results/summary.csv` が生成されており、全4行（`--case all` 時）のデータに `NaN` や空欄がないこと。
- 各ケースの共振周波数・波長・$Q$ 値が以下の物理的に妥当な予想範囲に収まっていること：
  - `CASE_1_REF01_EXACT`: 無次元周波数 `freq_um_inv` が `0.58〜0.68 um^-1`（波長 `wavelength_nm` が `1470〜1720 nm` `[E3:未検算]`、REF-01 報告値 `1580 nm` `[E1]` 前後）、`Q` が `1,500〜10,000` `[E3:未検算]`（REF-01 3D FEM 報告値 `5,700` `[E1]` と同オーダー）であること。なお `res=65`（格子幅 $\approx 15.4\ \text{nm}$）では FDTD グリッド分散とサブピクセル平滑化により FEM 値から数%の波長シフトが生じる可能性がある `[E3:未検算]`。
  - `CASE_2_LAB_BASELINE` / `CASE_3_LAB_COMMENSURATE_M8` / `CASE_4_LAB_COMMENSURATE_M9`: 空気孔半径比 $r/a=0.26$（REF-01 の $0.1828$ より大）かつスラブ厚 $t=225\ \text{nm}$ のため実効屈折率が変化し、無次元周波数 `freq_um_inv` が `0.55〜0.75 um^-1`（波長 `1330〜1820 nm` `[E3:未検算]`）、`Q` が `500〜15,000` `[E3:未検算]` の範囲で得られ、かつ Harminv `error` が `1e-2` 以下（望ましくは `1e-3` 以下）であること。
- `benchmark_comparison.png` と `mode_slice_comparison.png` が正常に描画されており、ボウタイ中心付近（$(x,y)\approx(0,0)$）への電界エネルギー局在が確認できること。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-03-p0-ref01-benchmark-driver/error.log` に保存する。
2. MPI実行等で `error.log` が長大（数百行以上）な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-03-p0-ref01-benchmark-driver/error.log > sim_runs/20261027-03-p0-ref01-benchmark-driver/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. よくある環境・実行エラーと対処：
   - **メモリ不足（OOM Killer / `Signal 9`）が発生した場合**：MPI プロセス数を `-np 12` または `-np 10` に減らすか、`--case` オプションで1ケースずつ順番に実行してメモリピークを抑える。
   - **特定のケースで Harminv が `NaN` になる場合**：`--tmax 350` のように減衰待ち時間を延ばして再試行する。
4. `sim_runs/20261027-03-p0-ref01-benchmark-driver/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
5. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
6. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 途中までの出力ファイルとログファイルは消さずに残す（ただし大容量の一時 `.h5` ファイル等は Git にはコミットしない）。
2. `sim_runs/20261027-03-p0-ref01-benchmark-driver/result.yaml` に進捗（4ケース中どこまで完了したか）を書き、タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：未完了のケースのみを `--case <ケース名>` で個別実行して動作を確認した上で、最終的な比較図と `summary.csv` を揃えるために `mpirun -np 20 python3 sim_runs/20261027-03-p0-ref01-benchmark-driver/run.py --res 65 --case all` を最初から再実行する（計算時間が長すぎる場合は `--res 55` での予備実行結果を `result.yaml` に記載して相談する）。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-03-p0-ref01-benchmark-driver/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-03-p0-ref01-benchmark-driver/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-03-human-p0-ref01-benchmark-driver/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-03-p0-ref01-benchmark-driver/results/* outputs/20261027-03-human-p0-ref01-benchmark-driver/
   ```
   ※ `outputs/20261027-03-human-p0-ref01-benchmark-driver/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
