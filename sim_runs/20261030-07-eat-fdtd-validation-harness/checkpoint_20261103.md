# FDTD チェックポイント 2026-11-03：Epoch 2 champion & compact-Vm 候補

## 目的

Epoch 2 の評価機 `surrogate_v3` を、現行最前線の2設計で 3D FDTD に接地する。
既存プール9件はすべて Epoch 1 期の設計族であり、v3 の順位相関 `ρ_S = 0.90` の主張も
この旧族ベースである。本チェックポイントで「現在の設計族でも v3 が信じられるか」を測る。

## 対象設計（designs_pool.py に追加済み）

| design_id | 実体 | holdout |
|---|---|---|
| `eat2_champion_iter13` | `eat/candidate/cavity_design.py`（Iteration 13 champion、N=241、r0=39.2、t=150、a=197） | False |
| `eat2_compact_vm_taper` | `eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py`（N=559、r0=39.28、t=150.5、a=193.8） | True |

どちらもパラメータ再構成ではなく実ファイルの `build_cavity()` をロードする
（再構成では孔配置が一致しないことを確認済み。ロード失敗時は近似へ差し替えずエラーで止まる）。

## v3 予測シート（2026-11-03、格納済み surrogate_v3.py で実測、n_mc=8）

champion の値は SYNTHESIS.md / LEARNINGS.md の Iteration 13 公式値と完全一致（実行環境の同一性を確認）。

| 量 | eat2_champion_iter13 | eat2_compact_vm_taper |
|---|---:|---:|
| Q_ideal | 1980.77 | 111.7 |
| Vm / (λ/n)^3 | 22.9612 | 3.6171 |
| Q0/Q1 | 26.41 | 1.489 |
| Γ_GaN | 0.7526 | 0.6865 |
| Δλ [nm] | 13.63 | 12.03 |
| Q_robust (σ=3nm) | 1095.15 | 157.92 |
| Q_retention | 0.5529 | 1.0（上限張り付き） |
| dVm_rel (σ=3nm) | 0.0415 | 5.3981 |
| r_cm/a (σ=3nm) | 0.3941 | 5.3486 |
| SCORE (Epoch 2) | 0.173643 | 0.002022 |

## 判定したい3点

1. **Γ のバイアス**：v3 は Γ の上限を 0.7568 と主張するが、既存プールの FDTD では
   無摂動 a197 格子が Γ=0.8067 を記録している。champion の FDTD Γ が 0.80 前後なら
   v3 の Γ は系統的に低く出る（＝マイルストーン到達不能はモデルの癖）可能性が高い。
2. **compact の Vm=3.617 は実在するか**：Q=111.7 の桁と合わせて確認する。
   Vm だけ合って Q が大きく外れるなら、v3 の局在分岐まわりの物理が疑わしい。
3. **compact の外乱指標の食い違い（FDTD では測れない、v3 側の宿題）**：
   LEARNINGS.md と best_ansatz.py の docstring は r_cm/a = 0.2037 と主張するが、
   現行 v3 predict の MC では r_cm/a = 5.3486、dVm_rel = 5.3981、Q_retention = 1.0
   （Q_robust > Q_ideal の張り付き）。どちらが正しい MC 手続きかは本チェックポイント後に再現確認する。
   なお best_ansatz.py の docstring には v3 の内部局在分岐条件（a_ref < 194.0）を
   狙った記述があり、a = 193.8 の選定はその文脈で読むこと。

## 実行手順（HP Z840 / WSL、pmp 環境）

```bash
cd ~/gemini-workspace
git checkout eat/run-gan-440nm && git pull

conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --design-id eat2_champion_iter13 2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --design-id eat2_compact_vm_taper 2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
```

所要時間の目安：既存プール実績は解像度32で1件約2.5〜3.1分。compact は孔数559・
外形が大きいため、数分〜15分程度を見込む [E3:未検算]。

任意（champion の Q_robust=1095 予測も測る場合、+20〜35分 [E3:未検算]）：

```bash
conda run -n pmp mpirun -np 20 python3 sim_runs/20261030-07-eat-fdtd-validation-harness/run.py --design-id eat2_champion_iter13 --robust --robust-seeds 3 2>&1 | tee -a sim_runs/20261030-07-eat-fdtd-validation-harness/run.log
```

## 返却物

- 更新された `validation_pool.csv`（+2行）と `results/summary.csv` を本ブランチへ push
  （難しければファイルそのものをチャット/Drive で返却でも可）。
- `compare_evaluators.py` は E1〜E6（Epoch 1）用なので今回の v3 判定には使わない。
  v3 vs FDTD の誤差表と、最前線のみでの順位相関の再計算はミュー側で行う。
