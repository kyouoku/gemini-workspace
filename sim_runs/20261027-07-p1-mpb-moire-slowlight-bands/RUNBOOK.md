# 手順書：20261027-07-p1-mpb-moire-slowlight-bands
  `
## 目的
  `
モアレ超格子導波路（超格子周期 $\Lambda_M = N a_1 = (N+1) a_2$）におけるバンド折り畳みと副格子間結合によるフラットバンド（スローライト導波モード）を MPB 固有値ソルバーで計算し、空気ライトライン $\omega = c\vert{}k + G_{\text{fold}}\vert{}$ より下側（Guided region）における平均群屈折率 $\langle n_g \rangle$、平坦帯域幅 $\Delta\lambda_{\text{flat}}$ `[nm]`、群屈折率帯域積 $\text{GBP} = \langle n_g \rangle (\Delta\omega/\omega_0)$、群速度分散（GVD パラメータ $D$）、および規格化後方散乱損失ペナルティ $(n_g / n_{g,\text{ref}})^2$ を定量評価する。
実用的なターゲット領域（$n_g \approx 20\text{〜}100$ `[E3:未検算]`）での帯域幅と後方散乱ペナルティのトレードオフを明らかにできれば成功である（`research_policy.md` §6.1, §7.1, §9 ロードマップ P1-③、RQ3 に対応）。
  `
## 実行環境
  `
- マシン / OS：HP Z840 ワークステーション（WSL Ubuntu / Linux）
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10、`pymeep 1.24.0`、`mpb 1.11.1`、`from meep import mpb`）
- 追加ライブラリ：なし（標準搭載の `numpy`, `matplotlib` のみ使用）
- 想定実行時間 / メモリ：
  - デフォルト 2D 実効屈折率モデル（`--dim 2`）：単一プロセスで約 2〜5 分 `[E3:未検算]` / 約 1.5 GB `[E3:未検算]`
  - オプション 3D スラブモデル（`--dim 3`）：約 25〜45 分 `[E3:未検算]` / 約 6 GB `[E3:未検算]`
  `
## 手順
  `
1. ターミナルを開き、Conda 環境 `pmp` をアクティベートしてリポジトリルートへ移動する。
  `ash
conda activate pmp
cd /path/to/gemini-workspace
```
  `
2. デフォルトの 2D 実効屈折率スーパーセルモデル（$n_{\text{eff}} = 2.85$, $N \in \{6, 8, 10, 12\}$, $\delta_{\text{mod}} \in \{0.0, 0.08, 0.16, 0.24\}$, $N_k = 31$）を実行し、標準出力を `run.log` に保存する。
  `ash
python sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/run.py 2>&1 | tee sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/run.log
```
  `
3. （任意・3D スラブ検証時）3D スラブスーパーセル計算に切り替える場合は `--dim 3` オプションを指定して実行する。
  `ash
python sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/run.py --dim 3 --res 16 2>&1 | tee sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/run_3d.log
```
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 各 `(N_supercell, mod_param, band_idx)` の中心周波数・波長・$\langle n_g \rangle$・$n_{g,\max}$・帯域幅 $\Delta\lambda$・比帯域・GBP・後方散乱ペナルティ・GVD | `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/results/` |
| `moire_band_structure_and_ng.png` | PNG | 代表条件（$N=10, \delta_{\text{mod}}=0.16$）の折り畳みバンド分散 $\omega(k)$（ライトライン網掛け付き）および群屈折率 $n_g(\omega)$・GVD スペクトル | `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/results/` |
| `slowlight_GBP_tradeoff.png` | PNG | 超格子周期 $N$・変調強度に対する $\langle n_g \rangle$、平坦帯域幅 $\Delta\lambda$、GBP、後方散乱ペナルティ $(n_g/n_{g,\text{ref}})^2$ の比較プロット | `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/results/summary.csv` が生成されており、ヘッダ＋32行（4周期 $\times$ 4変調強度 $\times$ 2バンド）のレコードに `NaN` や空欄がないこと。
- 中心無次元周波数 `freq_center_a` がライトライン下の導波領域 `0.20〜0.34` `[c/a1]` `[E3:未検算]` の範囲にあること。
- 変調強度 `mod_param` の増加に伴って平均群屈折率 `ng_avg` が単一周期基準（`4〜8` 程度 `[E3:未検算]`）から `20〜200` 領域へ増大し、一方で平坦帯域幅 `bandwidth_nm` が反比例的に狭まり、`GBP` が `0.10〜0.35` 程度 `[E3:未検算]` のオーダーに収まっていること。
- 2枚の PNG 画像が正常に描画され、サイズ 0 バイトでないこと。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/error.log` に保存する。
2. `error.log` が長大な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/error.log > sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 途中までの出力ファイルとログは消さずに残す。
2. `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/result.yaml` に進捗（どこまで進んだか）を書き、タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：2D 計算は数分で完了するため最初から再実行する。3D 計算（`--dim 3`）でメモリ不足や時間超過が生じた場合は、`--res 12` に解像度を下げて再実行し、`result.yaml` にその旨を記録する。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-07-human-p1-mpb-moire-slowlight-bands/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/results/* outputs/20261027-07-human-p1-mpb-moire-slowlight-bands/
   ```
   ※ `outputs/20261027-07-human-p1-mpb-moire-slowlight-bands/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
