  `
# 手順書：20261027-02-p0-cavity-global-convergence
  `
## 目的
  `
`research_policy.md` §4.1 および §7.2-2, §7.2-5（ロードマップ P0-②、RQ1）に対応し、ツイスト格子ナノ共振器＋誘電体ボウタイ構造（`singular_bowtie_phc`）における共振周波数 $f$（波長 $\lambda$）および品質係数 $Q$ を **`[E2]`（数値収束確認済み）** として報告するための3軸収束検証を実施する。
  `
具体的には、基準パラメータ（$a = 0.45\ \mu\text{m}$, $n = 3.40$, $t/a = 0.50$, $r/a = 0.26$, $\theta = 3.48^\circ$, $R_{\text{core}}/a = 0.55$, $g/a = 0.02$, $\theta_{\text{bt}} = 60.0^\circ$, `eps_averaging = True`, 偶対称 `pz = +1`）の周囲で以下の3軸×3水準（計9ラン）をスイープし：
1. **解像度（`resolution`）**: `55, 70, 85` `[pixels/um]`（固定: `N_ring = 8`, `dist_xy = 0.35 um`, `dist_z = 0.55 um`）
2. **格子領域サイズ（`N_ring`）**: `6, 8, 10`（固定: `res = 65`, `dist_xy = 0.35 um`, `dist_z = 0.55 um`）
3. **PML距離（`dist_to_pml`）**: `(0.35, 0.55), (0.55, 0.75), (0.75, 0.95)` `[um]`（固定: `res = 65`, `N_ring = 8`）
  `
3点間の相対変動率 $\delta_f = \vert{}f_3 - f_2\vert{}/f_3 < 5\times 10^{-3}$ および $\delta_Q = \vert{}Q_3 - Q_2\vert{}/Q_3 < 0.15$ の達成有無を定量評価するとともに、モアレ周期 $L_M \approx 6.6\text{〜}7.4\ \mu\text{m}$ に対する有限領域サイズ（`N_ring`）の外周面内漏れによる放射 $Q$ の変化を明らかにする。
  `
## 実行環境
  `
- マシン / OS：HP Z840 ワークステーション（20コア / 40スレッド） WSL Ubuntu / Linux
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10 / PyMeep MPI対応版 / numpy / matplotlib）
- 追加ライブラリ：なし
- 想定実行時間 / メモリ：
  - 全スイープ一括実行（`--sweep all`, 全9条件）：20コアMPI並列で約 60〜110 分 **`[E3:未検算]`** / 最大メモリ使用量 約 12〜24 GB **`[E3:未検算]`**（最も格子数が多い `res=85, N_ring=8` および `res=65, N_ring=10` 実行時 **`[E3:未検算]`**）
  - スイープ別分割実行の目安：
    - `--sweep res`（3条件）：約 25〜45 分 **`[E3:未検算]`**
    - `--sweep nring`（3条件）：約 20〜40 分 **`[E3:未検算]`**
    - `--sweep pml`（3条件）：約 15〜30 分 **`[E3:未検算]`**
  `
## 手順
  `
1. Conda環境 `pmp` をアクティベートし、リポジトリルートへ移動する。
  `ash
   conda activate pmp
   cd /path/to/gemini-workspace
   ```
  `
2. **一括実行する場合（推奨）**：20プロセスMPI並列で3軸すべてのスイープを実行し、標準出力を `run.log` に保存する。
  `ash
   mpirun -np 20 python sim_runs/20261027-02-p0-cavity-global-convergence/run.py --sweep all 2>&1 | tee sim_runs/20261027-02-p0-cavity-global-convergence/run.log
   ```
  `
3. **軸ごとに分割実行する場合（段階的確認・メモリ節約時）**：`--sweep {res,nring,pml}` を個別に指定して実行できる。`run.py` は既存の `results/summary.csv` を自動マージして `convergence_3panels.png` を更新する設計になっている。
  `ash
   # ① 解像度スイープ (res = 55, 70, 85)
   mpirun -np 20 python sim_runs/20261027-02-p0-cavity-global-convergence/run.py --sweep res 2>&1 | tee -a sim_runs/20261027-02-p0-cavity-global-convergence/run.log
  `
   # ② 格子領域サイズスイープ (N_ring = 6, 8, 10)
   mpirun -np 20 python sim_runs/20261027-02-p0-cavity-global-convergence/run.py --sweep nring 2>&1 | tee -a sim_runs/20261027-02-p0-cavity-global-convergence/run.log
  `
   # ③ PML距離スイープ (dist_to_pml = (0.35,0.55), (0.55,0.75), (0.75,0.95))
   mpirun -np 20 python sim_runs/20261027-02-p0-cavity-global-convergence/run.py --sweep pml 2>&1 | tee -a sim_runs/20261027-02-p0-cavity-global-convergence/run.log
   ```
   （※ツイスト角を現行ベースライン `3.50 deg` や REF-01 条件 `3.89 deg` に変更して比較する場合は `--twist 3.50` または `--twist 3.89` を付与する。）
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 3軸×3水準（計9行）のパラメータ・共振周波数 `freq_um_inv`・共振波長 `wavelength_nm`・品質係数 `Q`・`harminv_error`・隣接相対変動率 `rel_diff_freq`, `rel_diff_Q`・実行時間 `runtime_sec` | `sim_runs/20261027-02-p0-cavity-global-convergence/results/` |
| `convergence_3panels.png` | PNG (180 dpi) | 3パネル横並び（① vs `resolution`, ② vs `N_ring`, ③ vs `dist_to_pml`）の共振波長 $\lambda\ [\text{nm}]$（左軸）および $\log_{10} Q$（右軸）収束プロット | `sim_runs/20261027-02-p0-cavity-global-convergence/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-02-p0-cavity-global-convergence/results/summary.csv` が生成されており、ヘッダ1行＋データ9行（全スイープ実行時）が存在し、`nan` や空行がないこと。
- 抽出された基本モードの共振周波数 `freq_um_inv` が `0.58〜0.72` `[um^-1]`（波長 `1390〜1720` `[nm]` **`[E3:未検算]`**）の範囲にあり、`harminv_error` が `1e-3` 以下であること。
- `run.log` 末尾に出力される各スイープの3点間相対変動率（水準2と水準3の差 $\delta_f, \delta_Q$）を確認し、収束判定フラグ（目標目安: $\delta_f < 5\times 10^{-3}$, $\delta_Q < 0.15$ **`[E3:未検算]`**）が出力されていること。特に `N_ring` スイープ（`6 -> 8 -> 10`）で $Q$ 値が単調増加または飽和傾向を示しているか確認すること。
- `sim_runs/20261027-02-p0-cavity-global-convergence/results/convergence_3panels.png` が正常に描画されており、3つのパネルすべてに波長（青実線）と $\log_{10} Q$（赤破線）が表示されていること。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-02-p0-cavity-global-convergence/error.log` に保存する。
2. MPI実行等で `error.log` が長大（数百行以上）な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-02-p0-cavity-global-convergence/error.log > sim_runs/20261027-02-p0-cavity-global-convergence/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261027-02-p0-cavity-global-convergence/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 途中までの出力ファイル（`results/summary.csv` 等）は消さずに残す。
2. `sim_runs/20261027-02-p0-cavity-global-convergence/result.yaml` に進捗（どのスイープ軸まで完了したか）を書き、タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：本スクリプトは `--sweep {res,nring,pml}` によるスイープ単位での分割実行と既存 `summary.csv` への自動マージに対応している。例えば `res` スイープ完了後に中断した場合は、`--sweep nring` および `--sweep pml` のみを順次実行することで、計算済みの `res` データを保持したまま残りのスイープを再開・統合できる。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-02-p0-cavity-global-convergence/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-02-p0-cavity-global-convergence/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-02-human-p0-cavity-global-convergence/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-02-p0-cavity-global-convergence/results/* outputs/20261027-02-human-p0-cavity-global-convergence/
   ```
   ※ `outputs/20261027-02-human-p0-cavity-global-convergence/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
