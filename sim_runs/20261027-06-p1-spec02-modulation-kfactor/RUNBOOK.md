# 手順書：20261027-06-p1-spec02-modulation-kfactor
  `
## 目的
  `
新アーキテクチャ案2（SPEC-02: 1次元モアレナノビーム＋埋め込みボウタイ共振器、`AML-EB-MPhC-1550-v1`）について、`research_policy.md` §5.2, §5.3 および §9（ロードマップ P1-②、RQ2）に基づき、結合レート方程式の小信号線形化解析・K因子限界・自己発熱影響を計算する。
仕様書記載の「$Q = 5.0 \times 10^4$ で直接変調帯域 $f_{\text{3dB}} = 115.0\ \text{GHz}$」が光子寿命律速（$f_{\max,K} \approx 5.4\ \text{GHz}$）により不成立であることを数値的に確認し、物理的に整合した3つの動作レジーム（Regime I: 超低閾値 CW モード、Regime II: 中速バランスモード、Regime III: 低Q・100 GHz 超高速変調モード）の諸元表とトレードオフ曲線を生成できれば成功である。
  `
## 実行環境
  `
- マシン / OS：ローカル Windows / WSL Ubuntu / ワークステーション（OS非依存・軽量スタンドアロン計算 H-1）
- 言語・Conda環境：Python 3.10 以上（Conda環境 `pmp` または標準科学計算環境）
- 追加ライブラリ：なし（標準科学計算パッケージ `numpy`, `scipy`, `pandas`, `matplotlib` のみ使用）
- 想定実行時間 / メモリ：単一コアで約 2〜5 秒 / 約 150 MB
  `
## 手順
  `
1. リポジトリルートから以下のコマンドを実行し、計算スクリプト `run.py` を走らせてログを保存する。
  `ash
python3 sim_runs/20261027-06-p1-spec02-modulation-kfactor/run.py 2>&1 | tee sim_runs/20261027-06-p1-spec02-modulation-kfactor/run.log
```
2. 生成された CSV ファイルと2枚の PNG プロットを確認する。
  `ash
ls -lh sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/
cat sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/summary.csv
```
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 仕様書元条件および改訂 Regime I/II/III の設計パラメータ・小信号特性一覧 | `sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/` |
| `modulation_response_curves.png` | PNG | 代表的な $Q$ 値に対する小信号変調応答 $\|H(f)\|^2$ [dB] の周波数特性比較図 | `sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/` |
| `Q_vs_bandwidth_threshold_tradeoff.png` | PNG | 横軸 $Q$ に対する最大変調帯域 $f_{\text{3dB}}$ と閾値電流 $I_{\text{th}}$・エネルギー効率 $E_{\text{bit}}$ のトレードオフ曲線 | `sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/summary.csv` が生成されており、`NaN` や空行がないこと。
- `Spec_Orig_Q5e4`（$Q = 5.0 \times 10^4$）の行において、`tau_p_ps` が約 `41.14` ps、`f_max_K_GHz` が約 `5.41` GHz、`f_3dB_GHz` が約 `5.15` GHz となり、115 GHz に届かないことが確認できること。
- `Regime_III_100GHz_Target_Q1.8e3`（$Q = 1.8 \times 10^3$）の行において、`f_3dB_GHz` が `100.0` GHz 以上（約 `106.8` GHz）を達成していること。
- 2つの画像ファイル（`modulation_response_curves.png`, `Q_vs_bandwidth_threshold_tradeoff.png`）が正常に描画され、ファイルサイズが 20 KB 以上あること。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-06-p1-spec02-modulation-kfactor/error.log` に保存する。
2. `error.log` が長大な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-06-p1-spec02-modulation-kfactor/error.log > sim_runs/20261027-06-p1-spec02-modulation-kfactor/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261027-06-p1-spec02-modulation-kfactor/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 本タスクは数秒で完了する解析・数値計算スクリプトであるため、途中停止時は最初から再実行する。
2. 万一 `scipy.optimize.brentq` の収束エラー等で停止した場合は、`sim_runs/20261027-06-p1-spec02-modulation-kfactor/result.yaml` に進捗とエラー内容を記録し、タスクファイルの `status` を `partial` または `error` にして `human_tasks/doing/` に残す。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-06-p1-spec02-modulation-kfactor/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-06-human-p1-spec02-modulation-kfactor/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-06-p1-spec02-modulation-kfactor/results/* outputs/20261027-06-human-p1-spec02-modulation-kfactor/
   ```
   ※ `outputs/20261027-06-human-p1-spec02-modulation-kfactor/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
