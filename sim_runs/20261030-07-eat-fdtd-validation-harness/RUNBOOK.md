# 手順書：20261030-07-eat-fdtd-validation-harness

## 目的

EAT（Evolving Agent Teams）のサロゲート評価機群（`eat/eval.py` および `eat/evaluators/evaluator_*.py`）の予測精度を実 3D FDTD / MPB 計算に接地（Grounding）させ、物理量ごとの予測誤差とアンサンブル重み（`weights.json`）を算出する（`research_policy.md` の「サロゲートモデルの FDTD 接地・E6 回帰検証方針」および `TODO.md` §0 に対応）。

以下の3点を確認できれば成功とする：
1. 最適化最前線付近の検証設計プール 9 件（うち `holdout=True` 3 件）について、3D FDTD による実測値（`Q_ideal_fdtd`, `Vm_fdtd`, `Q0_over_Q1_fdtd`, `Gamma_fdtd`, `delta_lambda_fdtd`）が `validation_pool.csv` に蓄積されること。
2. アンカー設計（`cand_v2_best`）の解像度収束確認（`--convergence`）が完了し、`results/summary.csv` に記録されること。
3. `compare_evaluators.py` により評価機 × 物理量の誤差表（`error_report.md`, `error_report.csv`）および逆二乗・上限クリップ・縮小混合重み（`weights.json`）が生成され、`holdout` 設計での加重平均誤差が確認できること。

## 実行環境

- マシン / OS：HP Z840 ワークステーション WSL Ubuntu（または Linux 計算ノード）
- 言語・Conda環境：Conda環境 `pmp`、Python 3.10+、PyMeep / MPB（`compare_evaluators.py` は Python 標準ライブラリのみで動作し Meep 不要）
- 追加ライブラリ：なし
- 想定実行時間 / メモリ（**[E3:未検算]**）：
  - 解像度収束確認モード（`--convergence`、アンカー設計 1 件 × 解像度 `24, 32, 40` px/um）：20コア MPI で約 25〜45 分 **[E3:未検算]** / 約 10〜16 GB **[E3:未検算]**
  - 検証設計プール全 9 件の本計算（標準解像度 `32` px/um）：20コア MPI で約 60〜110 分（1 件あたり約 7〜12 分） **[E3:未検算]** / 約 12 GB **[E3:未検算]**
  - 任意機能 `Q_robust` 実測（`--robust`、$\sigma=3\text{ nm}$・最大 3 seed 限定）：対象 1 設計あたり追加で約 20〜35 分 **[E3:未検算]**
  - 比較器 `compare_evaluators.py` の実行：シングルコアで約 2〜10 秒 **[E3:未検算]** / 100 MB 未満 **[E3:未検算]**

## 手順

1. リポジトリルートへ移動し、`sim_runs/20261030-07-eat-fdtd-validation-harness/` に本ハーネス一式が配備されていることを確認する。
```bash
cd ~/gemini-workspace
ls -la sim_runs/20261030-07-eat-fdtd-validation-harness/
```

2. アンカー設計（`cand_v2_best`）で解像度収束確認モード（`--convergence`）を実行し、結果を退避する。
```bash
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --convergence 2>&1 | tee sim_runs/20261030-07-eat-fdtd-validation-harness/convergence.log
cp sim_runs/20261030-07-eat-fdtd-validation-harness/results/summary.csv sim_runs/20261030-07-eat-fdtd-validation-harness/results/convergence_summary.csv
```

3. 検証設計プール全 9 件の FDTD 実測を実行し、`validation_pool.csv` と `results/summary.csv` を生成する。
```bash
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --resolution 32 2>&1 | tee sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
```

4. （任意）最良設計に対して外乱ロバスト性 $Q_{\text{robust}}$ を FDTD 実測する場合は、`--robust` オプションを付けて単一設計指定で実行する。**注意：$Q_{\text{robust}}$ の実測は計算負荷保護のため $\sigma = 3.0\text{ nm}$・最大 3 seed に厳格限定されている。**
```bash
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --design-id cand_v2_best --robust --robust-seeds 3 2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
```

5. 比較器 `compare_evaluators.py` を実行し、各評価機の予測誤差表とアンサンブル重みを生成する。
```bash
python3 sim_runs/20261030-07-eat-fdtd-validation-harness/compare_evaluators.py \
  --pool-csv sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool.csv \
  --out-dir sim_runs/20261030-07-eat-fdtd-validation-harness/results 2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
```

## 検証設計の追加手順と重み更新のタイミング

- **重み更新のタイミング**：
  - EAT 進化ループを **3〜5 イテレーション** 回すごとに、その時点の最良設計（`eat/candidate/cavity_design.py`）や新たなパレート最前線設計を検証プールへ 1〜2 件追加し、FDTD 実測と重み更新を実施する。
  - 全体の約 25〜30%（3〜4 件に 1 件）を `holdout=True` として確保し、重みの過学習（特定構造への過剰適合）を監視する。
- **検証設計の追加手順**：
  1. `designs_pool.py` の `get_validation_designs()` 内の `raw_entries` リストに新規設計タプル `(design_id, source, a_nm, holdout, notes, cavity_dict)` を追記する。
  2. 新規追加した `design_id` のみを `--design-id <新規ID>` オプションで FDTD 実行し、`validation_pool.csv` へ追記する：
```bash
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --design-id <新規ID> 2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
```
  3. 手順 5 の `compare_evaluators.py` を再実行して `weights.json` と `error_report.md` を更新する。

## 出す必要がある成果物

| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `validation_pool.csv` | CSV | 検証設計プールの FDTD 実測値一覧（15列スキーマ） | `sim_runs/20261030-07-eat-fdtd-validation-harness/` |
| `summary.csv` | CSV | 直近実行分の FDTD 実測サマリ | `sim_runs/20261030-07-eat-fdtd-validation-harness/results/` |
| `convergence_summary.csv` | CSV | アンカー設計の解像度収束確認結果 | `sim_runs/20261030-07-eat-fdtd-validation-harness/results/` |
| `error_report.md` | Markdown | 評価機×物理量の訓練誤差・holdout 誤差・重み一覧表 | `sim_runs/20261030-07-eat-fdtd-validation-harness/results/` |
| `error_report.csv` | CSV | 評価機×物理量の誤差数値テーブル | `sim_runs/20261030-07-eat-fdtd-validation-harness/results/` |
| `weights.json` | JSON | 物理量ごとの上位5評価機アンサンブル重み | `sim_runs/20261030-07-eat-fdtd-validation-harness/results/` |

## 簡易チェック基準（実行直後の確認）

- `validation_pool.csv` および `results/summary.csv` が生成されており、全 9 行に `NaN` や空欄がないこと。
- 基本モードの共振波長が `380〜520 nm`（周波数 `1.85〜2.70 um^-1`）の範囲内にあり、`Gamma_fdtd` が `0.50〜0.98` の物理的に妥当な範囲にあること。
- `results/weights.json` において、各物理量の重みの合計が `1.0`（丸め誤差 $\pm 10^{-4}$ 以内）であり、単一評価機の重みが上限 `0.5` を超えていないこと。
- `results/*.h5` ファイルが残存していないこと（自動削除済みであること）。

## エラーが出たとき

1. 画面に出たエラー全文を `sim_runs/20261030-07-eat-fdtd-validation-harness/error.log` に保存する。
2. MPI 実行等で `error.log` が長大な場合は、`tail -n 100 sim_runs/20261030-07-eat-fdtd-validation-harness/error.log > sim_runs/20261030-07-eat-fdtd-validation-harness/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261030-07-eat-fdtd-validation-harness/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。人間タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `sim_runs/20261030-07-eat-fdtd-validation-harness/result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`tasks/ready/` に起票し `input.files` に `run.py` または `compare_evaluators.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。

## 計算が途中で止まったとき

1. 途中まで出力された `validation_pool.csv` は消さずに残す（一時的な `.h5` が残っている場合は削除してよい）。
2. `sim_runs/20261030-07-eat-fdtd-validation-harness/result.yaml` に進捗（どの `design_id` まで完了したか）を書き、人間タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：`validation_pool.csv` に記録されていない未完了の `design_id` に対して、`--design-id <未完了ID>` オプションを指定して 1 件ずつ追記実行する。メモリ不足等で止まった場合は `--resolution 24` に下げて実行してよいか `result.yaml` に記載して相談する。

## 終わったら

1. 成果物（`validation_pool.csv`、`results/summary.csv`、`results/error_report.md`、`results/error_report.csv`、`results/weights.json`）がすべて揃っていることを確認する。
2. 一時的な大容量ファイル（`*.h5` 等）が削除されていることを `git status` で確認する。
3. `sim_runs/20261030-07-eat-fdtd-validation-harness/result.yaml` を完成させる（`task: human_tasks/done/<人間タスク名>.yaml`、`executor: human`、`assignee: user`、`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. 人間タスクファイルに `status: completed`、`completed_at`、`outputs: sim_runs/20261030-07-eat-fdtd-validation-harness/results/` を書いて、`human_tasks/doing/` から `human_tasks/done/` へ移動し、コミット＆プッシュする。
