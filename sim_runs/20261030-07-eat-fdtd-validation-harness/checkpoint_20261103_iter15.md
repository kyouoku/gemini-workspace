# FDTD checkpoint 2026-11-03 (iter15) — v3.1 予測シート

Epoch 3（評価機 `surrogate_v3.1`）の iter15 champion を、halo 族に対する
v3.1 初の out-of-sample テストとして FDTD で接地するための予測シート。
予測値は 2026-11-03 に Muse がブランチ現行の v3.1 をローカル再実行して
実測したもの（n_mc=8、SYNTHESIS の公式値と完全一致を確認済み）。

## 対象設計

- design_id: `eat3_iter15_halo`（holdout=True — キャリブレーションには混ぜず純粋なチェックポイントとする）
- 設計名: multiscale_transition_apodized_halo_v1
- 固定パス: `eat/candidates/epoch3_iter15_halo/cavity_design_iter15.py`
  - `eat/candidate/cavity_design.py` は iteration ごとに上書きされるため、
    検証済み iter15 ファイル（コミット 9283bb17 時点の内容とバイト一致を確認）
    を安定パスへ固定したコピーを正とする。
- パラメータ: a = 193.65 nm, r0 = 39.28 nm, t = 150.5 nm, N = 559,
  A_core = 254, R1 = 1050 nm, A_halo = 15, R2 = 1350 nm, ellipticity = 1.12
  - 注: SYNTHESIS / ファイル docstring は N=661 と記載するが、実ファイルの
    `build_cavity()` が返すのは 559 孔であり、以下の予測も 559 孔の設計に対するもの。

## v3.1 予測値（FDTD との突き合わせ用）

| 量 | v3.1 予測 |
| :--- | ---: |
| Q_ideal | 469.49 |
| Q_robust (σ=3 nm) | 329.13 |
| Q_retention | 0.7011 |
| Vm / (λ/n)^3 | 4.9983（目標窓 [1.5, 5.0] の上限縁） |
| Q0/Q1 | 6.24 |
| Γ_GaN | 0.7633 |
| Δλ | 15.30 nm |
| SCORE (v3.1) | 0.416487 |

## 背景（なぜこの1件を測るか）

- 同日朝のチェックポイント（checkpoint_results_20261103.md）では v3.0 が
  Epoch 2 最前線で FDTD と大きく乖離した（champion Q ×19.4 過大、順位逆転）。
- v3.1 はその2件に対しては FDTD とよく一致する（champion Q 109.03 vs 102.15、
  compact Q 367.7 vs 362.7、Vm・Γ も近接）。ただし v3.1 は FDTD 結果の push
  後にコミットされており、この一致が in-sample（その2点への適合）の可能性が残る。
- iter15 の halo 族は v3.1 にとって未見の形状であり、本 run が初の out-of-sample 検証になる。
  特に Vm=4.9983 は窓の上限 5.0 の縁に張り付いており、FDTD 側の Vm が窓内に
  収まるかも判定ポイント。
- 残存する既知の弱点: Δλ は compact で v3.1 16.16 vs FDTD 8.636 と外れており、
  本 run でも Δλ の一致は期待しすぎないこと。

## 実行（Z840, pmp 環境）

```bash
git checkout eat/run-gan-440nm && git pull
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --design-id eat3_iter15_halo
git add sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool.csv
git commit -m "FDTD result: eat3_iter15_halo"
git push
```

- 解像度は run.py の標準 48 px/um（2026-11-03 の2件と同じ条件）。
- 所要時間の目安: 同日の実績（N=241 で 16.1 分、N=559 で 26.8 分）から約 30 分。
- 結果が push されたら、v3.1 予測との誤差表を作成して本フォルダへ追加する。
