# 手順書：20261027-01-p0-bowtie-local-convergence（ボウタイ中心ギャップ局所高解像度収束テスト）
  `
## 目的
  `
`research_policy.md` §4.2 および §7.2-3, §7.2-4（ロードマップ P0-①、RQ1）に対応し、現行の全体共振器計算（`res=55` 格子幅 `18.2 nm`、`res=80` 格子幅 `12.5 nm`）では1格子未満となって解像できていない中心ボウタイギャップ（`g = 9.0 nm` および `4.5 nm`）の局所高解像度収束性を検証する。
具体的には、解像度を `res = 80, 120, 160, 200, 250`（格子幅 `dx = 12.5 nm 〜 4.0 nm`）までスイープし、サブピクセル平均化（`eps_averaging = True / False`）の有無による以下の物理量の収束挙動を定量化する：
  `
1. **固定点評価モード体積 `Vm_center_lambda3` ($V_m^{(0)}/\lambda^3$)**: 分母をギャップ中心 $\mathbf{r}=(0,0,0)$ のエネルギー密度 $\varepsilon(0)|\mathbf{E}(0)|^2$ に固定したモード体積。
2. **最大値評価モード体積 `Vm_max_lambda3` ($V_m^{(\max)}/\lambda^3$)**: 分母を評価領域内の最大値 $\max[\varepsilon(\mathbf{r})|\mathbf{E}(\mathbf{r})|^2]$ としたモード体積（くさび先端特異点により解像度とともに減少する量）。
3. **実効特異性指数 `l_eff_est` ($l_{\text{eff}}$)**: 電界プロファイル $|E(\rho)| \propto \rho^{-l_{\text{eff}}}$ の両対数スロープと理論値 $l \approx 0.405$ `[E3:未検算]`（$\theta_{\text{bt}}=60^\circ, n=3.40$）の比較。
  `
## 実行環境
  `
- マシン / OS：HP Z840 ワークステーション（20コア / 40スレッド）WSL Ubuntu
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10, PyMeep MPI版, NumPy, Matplotlib）
- 追加ライブラリ：なし
- 想定実行時間 / メモリ：
  - デフォルト `SIM_DIM_MODE = "2D_TE"`（全20ケース：`gap_nm` 2水準 × `eps_averaging` 2水準 × `res` 5水準）：20コア MPI で **約 3〜8 分** `[E3:未検算]` / メモリ **約 2〜4 GB** `[E3:未検算]`
  - オプション `SIM_DIM_MODE = "3D_LOCAL"` に切り替えた場合：20コア MPI で **約 45〜90 分** `[E3:未検算]` / メモリ **約 16〜32 GB** `[E3:未検算]`
  `
## 手順
  `
1. ターミナルを開き、リポジトリのルートディレクトリへ移動して Conda 環境 `pmp` をアクティベートする：
  `ash
   conda activate pmp
   cd /path/to/gemini-workspace
   ```
  `
2. 20コア MPI 並列で run.py を実行し、標準出力を run.log に保存する：
  `ash
   mpirun -np 20 python sim_runs/20261027-01-p0-bowtie-local-convergence/run.py 2>&1 | tee sim_runs/20261027-01-p0-bowtie-local-convergence/run.log
   ```
  `
3. 実行完了後、sim_runs/20261027-01-p0-bowtie-local-convergence/results/ 配下に3つの成果物ファイルが生成されていることを確認する：
  `ash
   ls -lh sim_runs/20261027-01-p0-bowtie-local-convergence/results/
   ```
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| summary.csv | CSV | 全20条件 (gap_nm, res, grid_dx_nm, eps_averaging) に対する freq_um_inv, wavelength_nm, Q_harminv, harminv_error, E_center_abs, E_max_abs, Vm_center_lambda3, Vm_max_lambda3, l_eff_est, runtime_sec の一覧表 | sim_runs/20261027-01-p0-bowtie-local-convergence/results/ |
| convergence_Vm_vs_res.png | PNG | 解像度 res に対する固定点モード体積 $V_m^{(0)}/\lambda^3$、最大値モード体積 $V_m^{(\max)}/\lambda^3$、共振周波数 $f$ の収束比較プロット | sim_runs/20261027-01-p0-bowtie-local-convergence/results/ |
| bowtie_field_profiles.png | PNG | 最高解像度（res=250, $\Delta x=4.0$ nm）におけるボウタイ先端近傍の 2D 電界エネルギー密度分布 $\log_{10} U_e(x,y)$ と 1D 断面プロファイル $|E(x,0)|^2$、$|E(0,y)|^2$ | sim_runs/20261027-01-p0-bowtie-local-convergence/results/ |
  `
## 簡易チェック基準（実行直後の確認）
  `
- sim_runs/20261027-01-p0-bowtie-local-convergence/results/summary.csv が生成されており、ヘッダ行を含めて全21行（データ20行）が存在し、Vm_center_lambda3 や Vm_max_lambda3 に NaN や 0.0 がないこと。
- eps_averaging = True かつギャップ内に2格子以上が入る領域（g = 9.0 nm では res >= 200 すなわち $\Delta x \leq 5.0$ nm）において、隣接解像度間の Vm_center_lambda3 の相対変化率が 15% 以内 [E3:未検算] に収束していること。
- bowtie_field_profiles.png において、2つの誘電体くさび先端間の微小ギャップ内に電界エネルギー密度が強く局在しており、x 軸断面でギャップ境界に不連続なステップ（$\varepsilon E_x$ 連続に伴う空気側電界増強）が視覚的に確認できること。
  `
## エラーが出たとき
  `
- 画面に出たエラー全文を sim_runs/20261027-01-p0-bowtie-local-convergence/error.log に保存する（上記手順2の tee を使っていれば run.log をコピーしてもよい）。
- MPI実行等でログが長大な場合は、ミュー（gemini タスク）に渡せるよう以下のコマンドで末尾の Traceback 部分を切り出す（5KB以内）：
  `ash
  tail -n 100 sim_runs/20261027-01-p0-bowtie-local-convergence/run.log > sim_runs/20261027-01-p0-bowtie-local-convergence/error_excerpt.log
  ```
- sim_runs/20261027-01-p0-bowtie-local-convergence/result.yaml にエラーの要約（いつ・どの手順で・何が起きたか）を書く（result.yaml に status は書かない）。タスクファイルは status: error にして human_tasks/doing/ に残したままにする。
- コードは自分で直さないのが原則。直した場合は、変更点を result.yaml に必ず記録する。
- 修正は新しい gemini タスク（パターン G-5：コード修正、input.files に run.py と error_excerpt.log を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
- 途中までの出力ファイルやログは消さずに残す（ただし大容量の一時ファイルは Git にはコミットしない）。
- sim_runs/20261027-01-p0-bowtie-local-convergence/result.yaml に進捗（20ケース中どこまで進んだか）を書き、タスクファイルの status を partial にして human_tasks/doing/ に残す。
- 再開方法：デフォルトの 2D_TE モードは数分で完了するため、原則として最初から再実行する。もしメモリ不足等で停止した場合は mpirun -np 10 のようにプロセス数を減らして再実行するか、result.yaml にその旨を書いて相談する。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-01-p0-bowtie-local-convergence/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-01-p0-bowtie-local-convergence/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-01-human-p0-bowtie-local-convergence/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-01-p0-bowtie-local-convergence/results/* outputs/20261027-01-human-p0-bowtie-local-convergence/
   ```
   ※ `outputs/20261027-01-human-p0-bowtie-local-convergence/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
