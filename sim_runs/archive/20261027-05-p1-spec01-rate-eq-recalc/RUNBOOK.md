# 手順書：20261027-05-p1-spec01-rate-eq-recalc
  `
## 目的
  `
`research_policy.md` §5.1, §5.3 および §9（ロードマップ P1-①、RQ2）に対応し、新アーキテクチャ案1（SPEC-01：均一孔径 Merging-BIC × ディラック渦 2D モアレレーザー）における実効 Purcell 係数 $F_{p,\text{eff}}$、自然放出結合係数 $\beta_{\text{eff}}$、表面再結合を含めた発振閾値パワー $P_{\text{th}}$（および閾値励起密度 $I_{\text{th}}$）、2モード連立レート方程式による L-L 曲線と副モード抑圧比（SMSR）をパラメトリックに再計算する。
室温 InGaAsP 7層 MQW の発光線幅（$Q_{\text{em}} = 50\text{〜}100$）や透明キャリア密度（$N_{\text{tr}} = 1.5\times 10^{18}\ \text{cm}^{-3}$）のもとで仕様書目標値の物理的不整合を定量的に解消し、`results/summary.csv` と2枚の検証プロットが正常に出力されれば成功である。
  `
## 実行環境
  `
- マシン / OS：ローカル環境（Windows / macOS / Linux）または HP Z840 ワークステーション WSL Ubuntu（軽量スタンドアロン計算 H-1）
- 言語・Conda環境：Python 3.9 以上（標準の科学技術計算環境または Conda 環境 `pmp`）
- 追加ライブラリ：`numpy`, `scipy`, `pandas`, `matplotlib`（標準構成に含まれるため追加導入不要。未導入の場合は `pip install numpy scipy pandas matplotlib`）
- 想定実行時間 / メモリ：1コア実行で約 3〜10 秒 / 約 200 MB 以下
  `
## 手順
  `
1. リポジトリルートから以下のコマンドを実行し、レート方程式ソルバーの計算とプロット生成を行いながらログを保存する。
  `
  `ash
python3 sim_runs/20261027-05-p1-spec01-rate-eq-recalc/run.py 2>&1 | tee sim_runs/20261027-05-p1-spec01-rate-eq-recalc/run.log
```
  `
2. 出力ディレクトリ `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/` 内の生成ファイルと行数・内容を確認する。
  `
  `ash
ls -lh sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/
head -n 15 sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/summary.csv
wc -l sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/summary.csv
```
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | $Q_0, Q_{\text{em}}, D_{\text{spot}}$ 全40条件に対する $F_{p,\text{ideal}}, F_{p,\text{eff}}, \beta_{\text{eff}}, N_{\text{th}}, P_{\text{th}}, I_{\text{th}}, \text{SMSR}$ 一覧 | `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/` |
| `LL_and_SMSR_curves.png` | PNG | 両対数 L-L 曲線（光子数 $S_0, S_1$ vs $P_{\text{pump}}$）、キャリア密度クランプ曲線、SMSR 推移図 | `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/` |
| `Purcell_beta_threshold_map.png` | PNG | $Q_{\text{em}}$ と $Q_0$ に対する $F_{p,\text{eff}}, \beta_{\text{eff}}, P_{\text{th}}$ の依存性マップ | `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/summary.csv` が生成されており、ヘッダ1行＋データ40行（計41行）が存在し、`NaN` や空行が含まれていないこと。
- `Q0 = 2.5e7`, `Q_em = 50` の行において、`Fp_ideal` が約 `4.22e6`、`Fp_eff` が約 `2.53`、`beta_eff` が約 `0.830` にクランプされていること。
- `N_th_cm3` が約 `1.50e18` で透明キャリア密度にクランプされ、`P_th_uW` が `D_spot_um = 4.2` で約 `650〜657 uW`、`D_spot_um = 1.2` で約 `53〜54 uW` の範囲にあること。
- 2つの画像ファイル（`LL_and_SMSR_curves.png`, `Purcell_beta_threshold_map.png`）のファイルサイズがそれぞれ 50 KB 以上あり、破損なく描画されていること。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/error.log` に保存する。
2. `error.log` が長大な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-05-p1-spec01-rate-eq-recalc/error.log > sim_runs/20261027-05-p1-spec01-rate-eq-recalc/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 途中までの出力ファイルは消さずに残す。
2. `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/result.yaml` に進捗（どこまで進んだか）を書き、タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：本計算は数秒で完了する軽量スクリプトであるため、手順1のコマンドから最初から再実行する。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-05-human-p1-spec01-rate-eq-recalc/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-05-p1-spec01-rate-eq-recalc/results/* outputs/20261027-05-human-p1-spec01-rate-eq-recalc/
   ```
   ※ `outputs/20261027-05-human-p1-spec01-rate-eq-recalc/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
