# 手順書：20261027-08-p1-cavity-waveguide-coupling（共振器–導波路結合 $Q_c$・取り出し効率解析）
  `
## 目的
  `
`research_policy.md` §6.5 および §9（ロードマップ P1-② / P1-④、RQ3）に対応し、ツイスト格子モアレ・ボウタイ共振器と外部ストリップ光導波路の間のエバネッセント結合および断熱アポダイゼーション結合を PyMeep FDTD と時間領域結合モード理論（CMT）で解析します。
  `
- 導波路なしの孤立共振器における固有共振周波数 $f_0$ と固有品質係数 $Q_0$ を基準として取得する。
- 共振器外縁から外部導波路までの離隔ギャップ距離 $d_{\text{gap}}$ を 6 水準（`0.10〜0.42 um`）スイープし、負荷品質係数 $Q_L(d_{\text{gap}})$・結合品質係数 $Q_c(d_{\text{gap}})$・光取り出し効率 $\eta_{\text{ext}} = Q_L / Q_c$・共鳴透過率 $T(\omega_0) = (Q_L / Q_0)^2$ を定量化する。
- $\ln Q_c$ 対 $d_{\text{gap}}$ の線形回帰からエバネッセント減衰長 $L_{\text{ev}}$ を抽出し、臨界結合距離 $d_{\text{crit}}$（$Q_c = Q_0, \eta_{\text{ext}} = 50\%$）および高効率取り出し条件 $d_{\eta 80}$（$\eta_{\text{ext}} = 80\%, Q_c = Q_0 / 4$）を特定できれば成功です（予想値: $L_{\text{ev}} \approx 50\text{〜}90\text{ nm}$ `[E3:未検算]`、$d_{\text{crit}} \approx 0.20\text{〜}0.35\ \mu\text{m}$ `[E3:未検算]`）。
  `
## 実行環境
  `
- マシン / OS：HP Z840 ワークステーション WSL Ubuntu / Linux 環境
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10+、PyMeep、NumPy、Matplotlib）
- 追加ライブラリ：なし（標準ライブラリおよび `pmp` 既設パッケージのみで動作）
- 想定実行時間 / メモリ：
  - デフォルト 2D TE 面内モデル（`--dim 2 --res 40`）：単一プロセスまたは 4〜8 プロセス MPI で約 2〜5 分 / 約 2 GB `[E3:未検算]`
  - 3D スラブ検証モード（`--dim 3 --res 35`）：20 プロセス MPI で約 25〜45 分 / 約 8 GB `[E3:未検算]`
  `
## 手順
  `
1. Conda 環境 `pmp` をアクティベートし、リポジトリルートへ移動します。
  `ash
conda activate pmp
cd /path/to/gemini-workspace
```
  `
2. 標準の 2D 面内 TE モデルで結合距離スイープを実行し、標準出力を `run.log` に保存します（MPI 並列実行にも対応しています）。
  `ash
mpirun -np 8 python sim_runs/20261027-08-p1-cavity-waveguide-coupling/run.py \
  --dim 2 --res 40 --until 180 \
  2>&1 | tee sim_runs/20261027-08-p1-cavity-waveguide-coupling/run.log
```
  `
3. （任意・3D スラブ確認時）3D スラブモデルで実行する場合は `--dim 3` を指定します。
  `ash
mpirun -np 20 python sim_runs/20261027-08-p1-cavity-waveguide-coupling/run.py \
  --dim 3 --res 35 --until 150 \
  2>&1 | tee sim_runs/20261027-08-p1-cavity-waveguide-coupling/run_3d.log
```
  `
4. 生成された成果物ファイルを確認します。
  `ash
ls -lh sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/
cat sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/summary.csv
```
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 各 `d_gap_um` の `freq_um_inv, delta_freq_GHz, Q0, QL, Qc, eta_ext_pct, T_resonance, coupling_regime` | `sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/` |
| `coupling_Q_and_efficiency_vs_gap.png` | PNG | $d_{\text{gap}}$ に対する $Q_0, Q_L, Q_c$（対数軸・指数フィット・臨界結合点）と $\eta_{\text{ext}}, T(\omega_0)$ の二軸プロット | `sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/` |
| `coupled_mode_field_slice.png` | PNG | 臨界結合近傍における共振器から外部導波路への結合電界 $E_x$ 分布と誘電率輪郭図 | `sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/summary.csv` が存在し、ヘッダ行＋6データ行が揃っており、`NaN` や `inf` が含まれていないこと。
- 共振周波数 `freq_um_inv` が `0.56〜0.72` `[um^-1]` の範囲にあり、すべて正の $Q_0, Q_L, Q_c$ が得られていること。
- $d_{\text{gap}}$ の増加に伴って結合品質係数 $Q_c$ が増加（取り出し効率 `eta_ext_pct` が減少）する傾向が見られ、2枚の PNG 画像が正常に描画されていること。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-08-p1-cavity-waveguide-coupling/error.log` に保存する。
2. MPI実行等で `error.log` が長大（数百行以上）な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-08-p1-cavity-waveguide-coupling/error.log > sim_runs/20261027-08-p1-cavity-waveguide-coupling/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261027-08-p1-cavity-waveguide-coupling/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 途中までの出力ファイルは消さずに残す（ただし一時 `.h5` ファイルは Git にはコミットしない）。
2. `sim_runs/20261027-08-p1-cavity-waveguide-coupling/result.yaml` に進捗（どの `d_gap` 水準まで進んだか）を書き、タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：本スクリプトは 2D モデルでは数分で完走するため、最初から再実行する。3D モード等で時間短縮が必要な場合は `--res 30 --until 120` に軽減して再実行し、その旨を `result.yaml` に記録する。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-08-p1-cavity-waveguide-coupling/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-08-human-p1-cavity-waveguide-coupling/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-08-p1-cavity-waveguide-coupling/results/* outputs/20261027-08-human-p1-cavity-waveguide-coupling/
   ```
   ※ `outputs/20261027-08-human-p1-cavity-waveguide-coupling/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
