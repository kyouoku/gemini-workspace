# 人間実行タスク（human）YAML一括起票および prepared 化手順書（PREPARE_HUMAN_TASKS_PROCEDURE.md）

> **【注記：2系統フォルダ分割後の改訂】**  
> 本手順書に基づいて起票された人間実行タスク YAML（8件）および実行コード（`run.py`, `ald_geometry.py`, `RUNBOOK.md`）を、ミュー系統（`tasks/`・`outputs/`）から人間計算系統（`human_tasks/`・`sim_runs/`）へ分離・移動する手順については、最新の **[`WORKSPACE_RESTRUCTURE_PROCEDURE.md`](../WORKSPACE_RESTRUCTURE_PROCEDURE.md)** を参照してください。
>
> **対象読者**: 本ドキュメントは、小型LLMエージェント、サブエージェント、または作業担当エージェントが、先行する A-4 Pre-flight 静的検収に合格した 8 課題（`20261027-01`〜`08`）について、人間（User）が実行するためのタスク YAML（`executor: human`）を一括起票し、`status: prepared` 化を完了させるための**完全作業マニュアル**である。

---

## 1. 全体像と作業の目的

### 1.1 なぜこの作業が必要か
- ミュー（Gemini）によって P0（ベースライン妥当性 4件）および P1（軽量解析・導波路 4件）の計算コード `run.py` と手順書 `RUNBOOK.md` が生成され、すでに `tasks/done/` に `executor: gemini` タスクとして格納されている。
- Antigravity による A-4 Pre-flight 静的検収（構文検査・相対パス・要約CSV・GUI非依存プロット・MPIガード・HDF5自動削除・文字数完結性の検査）は**全8課題すべて合格**している。
- 人間（User）が HP Z840 やローカル Python で実際に数値計算（H-1 / H-2）を行うための**公式な受付伝票（`executor: human` かつ `status: prepared` のタスク YAML）**を `tasks/ready/` に起票・配置することが本作業の目的である。

### 1.2 作業フロー図
```mermaid
flowchart TD
    PreCheck["A-4 Pre-flight 静的検収合格済\n(outputs/20261027-01〜08)"] --> Step1["【Step 1】tasks/ready/ に\n人間タスク YAML 8件を一括起票\n(status: prepared)"]
    Step1 --> Step2["【Step 2】outputs/*/result.yaml に\n検収完了ログを追記"]
    Step2 --> Step3["【Step 3】TODO.md のフラグ更新\n(A4:検収 を [x] に更新)"]
    Step3 --> Step4["【Step 4】logs/2026-10-27.md に\n作業完了を記録"]
    Step4 --> UserReady["人間 (User) が即座に\n計算実行可能 (prepared)"]
```

---

## 2. 作業時の厳守事項（アンチパターン防止）

1. **既存タスクの保護（上書き・削除禁止）**:
   - `tasks/done/20261027-01-...yaml` 〜 `08-...yaml` はミューの生成記録（一次情報）であるため、**絶対に削除・上書き・移動しないこと**。
   - 人間実行タスクは必ず `tasks/ready/20261027-XX-human-<短いタイトル>.yaml` という識別可能な新ファイル名で作成すること。
2. **状態管理の原則（`WORKFLOW.md` §1 準拠）**:
   - 状態の正はタスク YAML 内の `status` のみである。
   - `outputs/<タスク名>/result.yaml` に **`status:` フィールドは絶対に書き込まないこと**（台帳記録のみ）。
3. **`TODO.md` の構造保護（フォーマット破壊禁止）**:
   - `<!-- TODO-SUMMARY-START -->` や `<!-- TODO-LIST-P0-START -->` などの HTML コメントタグ、および `[ID:P0-1]` 等の固定識別子は**絶対に削除・改変しないこと**。
4. **実行者欄の空欄維持**:
   - 起票・prepared 化時点では `assignee:`, `started_at:`, `completed_at:` は**空欄**のままにしておくこと（人間 User が着手・実行時に記入するため）。

---

## 3. 作成する人間実行タスク YAML 仕様（全8件の完全定義）

起票先フォルダ: `gemini-workspace/tasks/ready/`  
雛形: `gemini-workspace/tasks/template-human.yaml`

以下に、8課題分の完全な YAML テキストを定義する。作業エージェントは以下の内容をそのまま各ファイルとして作成すること。

---

### 【Task 01】`tasks/ready/20261027-01-human-p0-bowtie-local-convergence.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-01-human-p0-bowtie-local-convergence.yaml

title: "P0-①: ボウタイギャップ近傍の局所高解像度電界・モード体積 V_m 収束計算の実行"
executor: human      # human（ユーザー本人が実行環境を直接操作して実行）
size: large
priority: 高
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-01-p0-bowtie-local-convergence.yaml

purpose: |
  【分類 H-2 / ロードマップ P0-① / RQ1（research_policy.md §4.2, §7.2-3, §7.2-4）】
  ボウタイ中心ギャップ（g = 9.0 nm, 4.5 nm）の高解像度スイープ（res = 80〜250, dx = 12.5〜4.0 nm）と
  サブピクセル平均化（eps_averaging=True/False）を実行し、固定点モード体積 Vm_center_lambda3、
  最大値モード体積 Vm_max_lambda3、実効特異性指数 l_eff の数値収束データを確定する。

simulation:
  pattern: simulation_mpi
  description: |
    outputs/20261027-01-p0-bowtie-local-convergence/run.py を HP Z840 の pmp 環境にて実行。
    デフォルト SIM_DIM_MODE = "2D_TE" で全20条件のスイープを実施し、summary.csv とプロット画像を取得する。
  entrypoint: run.py
  environment: "HP Z840 WSL Ubuntu / conda pmp / mpirun -np 20"
  expected_runtime: "約 3〜8 分 (2D TE モード) / 約 45〜90 分 (3D モード)"

output:
  files:
    - summary.csv
    - convergence_Vm_vs_res.png
    - bowtie_field_profiles.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・MPIガード・HDF5削除・10000字完結性OK）。
  実行手順の詳細は outputs/20261027-01-p0-bowtie-local-convergence/RUNBOOK.md を参照。

# ↓準備・検収フェーズ（ミュー生成 ➔ Antigravity 検収）が更新する
prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-01-p0-bowtie-local-convergence/
status: prepared
superseded_by:

# ↓実行者（ユーザー）が更新する（着手・完了の記録）
assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 02】`tasks/ready/20261027-02-human-p0-cavity-global-convergence.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-02-human-p0-cavity-global-convergence.yaml

title: "P0-②: 2Dツイスト格子ナノ共振器の解像度・リング数 N_ring・PML距離 3点収束計算の実行"
executor: human
size: large
priority: 高
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-02-p0-cavity-global-convergence.yaml

purpose: |
  【分類 H-2 / ロードマップ P0-② / RQ1（research_policy.md §4.1, §7.2-2, §7.2-5）】
  research_policy.md §7.2-2 の基準に従い、解像度（res=55,70,85）、リング数（N_ring=6,8,10）、
  PML距離（3水準）の計9点の3D FDTD計算を実行し、共振周波数 f および品質係数 Q の [E2] 収束判定を行う。

simulation:
  pattern: simulation_mpi
  description: |
    outputs/20261027-02-p0-cavity-global-convergence/run.py を実行。
    全スイープを一括実行（--sweep all）またはパラメータ別（--sweep res / nring / pml）に実行する。
  entrypoint: run.py
  environment: "HP Z840 WSL Ubuntu / conda pmp / mpirun -np 20"
  expected_runtime: "スイープ一括実行: 約 2〜4 時間 / res単独: 約 40〜60 分"

output:
  files:
    - summary.csv
    - convergence_3panels.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・MPIガード・HDF5削除・10000字完結性OK）。
  実行手順の詳細は outputs/20261027-02-p0-cavity-global-convergence/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-02-p0-cavity-global-convergence/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 03】`tasks/ready/20261027-03-human-p0-ref01-benchmark-driver.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-03-human-p0-ref01-benchmark-driver.yaml

title: "P0-③: REF-01（Nature 2024）実験・FEM条件再現ベンチマーク計算の実行"
executor: human
size: large
priority: 高
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-03-p0-ref01-benchmark-driver.yaml

purpose: |
  【分類 H-2 / ロードマップ P0-③ / RQ1（research_policy.md §4.1, §7.2-7）】
  REF-01（Nature 2024）の論文パラメータ（a=465nm, t=200nm, n=3.43, θ=3.89°）と自研究室パラメータを
  同一 Meep ハーネス上で比較実行し、論文報告値（コールドQ ≈ 5,700、波長 ≈ 1580 nm）との整合性を評価する。

simulation:
  pattern: simulation_mpi
  description: |
    outputs/20261027-03-p0-ref01-benchmark-driver/run.py を実行。
    --case all または個別ケース（ref01, baseline）を指定して 3D FDTD 計算を行う。
  entrypoint: run.py
  environment: "HP Z840 WSL Ubuntu / conda pmp / mpirun -np 20"
  expected_runtime: "各ケース約 20〜40 分 / 全ケース一括約 1.5〜2.5 時間"

output:
  files:
    - summary.csv
    - benchmark_comparison.png
    - mode_slice_comparison.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・MPIガード・HDF5削除・10000字完結性OK）。
  実行手順の詳細は outputs/20261027-03-p0-ref01-benchmark-driver/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-03-p0-ref01-benchmark-driver/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 04】`tasks/ready/20261027-04-human-p0-ald-tio2-conformal-model.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-04-human-p0-ald-tio2-conformal-model.yaml

title: "P0-④: ALD TiO2 共形被覆層モデルの膜厚スイープ検証計算の実行"
executor: human
size: large
priority: 高
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-04-p0-ald-tio2-conformal-model.yaml

purpose: |
  【分類 H-2 / ロードマップ P0-④ / RQ1（research_policy.md §4.1, §7.2-6）】
  全孔側壁およびボウタイ先端を覆う ALD TiO2 共形薄膜（n=2.28）の膜厚スイープ（t_ald = 0〜9 nm）を実行し、
  実効空気ギャップ縮小（20 nm ➔ 2 nm）、共振周波数シフト、利得媒質重なり率の変化を定量検証する。

simulation:
  pattern: simulation_mpi
  description: |
    初めに ald_geometry.py の単体テストを実行し、続いて run.py による膜厚スイープ FDTD 計算を実行する。
  entrypoint: run.py
  environment: "HP Z840 WSL Ubuntu / conda pmp / mpirun -np 20"
  expected_runtime: "ald_geometry 単体: 数秒 / run.py スイープ: 約 1〜2 時間"

output:
  files:
    - summary.csv
    - ald_sweep_metrics.png
    - ald_epsilon_cross_sections.png

notes: |
  A-4 Pre-flight 静的検収合格済（ald_geometry.py 構文検査・相対パス・MPIガード・HDF5削除OK）。
  実行手順の詳細は outputs/20261027-04-p0-ald-tio2-conformal-model/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-04-p0-ald-tio2-conformal-model/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 05】`tasks/ready/20261027-05-human-p1-spec01-rate-eq-recalc.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-05-human-p1-spec01-rate-eq-recalc.yaml

title: "P1-①: 案1（SPEC-01）多モードレート方程式・実効Purcell係数・閾値再導出計算の実行"
executor: human
size: small
priority: 高
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-05-p1-spec01-rate-eq-recalc.yaml

purpose: |
  【分類 H-1 / ロードマップ P1-① / RQ2（research_policy.md §5.1, §5.3, §9）】
  新アーキテクチャ案1の仕様書目標値の物理的不整合（閾値 0.11 uW と共振器サイズ矛盾、Purcell係数過大評価）を
  室温MQW発光線幅考慮（Q_em ~ 50〜100）レート方程式ソルバーによって再計算し、整合した目標値を確定する。

simulation:
  pattern: standalone
  description: |
    outputs/20261027-05-p1-spec01-rate-eq-recalc/run.py をローカル Python または WSL にて実行。
    L-L 曲線、キャリア密度クランプ、SMSR、Fp_eff マップを出力する。
  entrypoint: run.py
  environment: "Local Python 3.9+ (Windows / WSL Ubuntu / macOS) または HP Z840 pmp"
  expected_runtime: "約 3〜10 秒"

output:
  files:
    - summary.csv
    - LL_and_SMSR_curves.png
    - Purcell_beta_threshold_map.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・GUI非依存プロット・要約CSV出力OK）。
  実行手順の詳細は outputs/20261027-05-p1-spec01-rate-eq-recalc/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-05-p1-spec01-rate-eq-recalc/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 06】`tasks/ready/20261027-06-human-p1-spec02-modulation-kfactor.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-06-human-p1-spec02-modulation-kfactor.yaml

title: "P1-②: 案2（SPEC-02）小信号変調応答 H(ω)・光子寿命限界（K因子）解析の実行"
executor: human
size: small
priority: 高
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-06-p1-spec02-modulation-kfactor.yaml

purpose: |
  【分類 H-1 / ロードマップ P1-② / RQ2（research_policy.md §5.2, §5.3, §9）】
  案2の仕様書における「Q = 5×10^4 にて 115 GHz 変調帯域」の物理的矛盾（光子寿命限界 f_max ≈ 5.5 GHz）を解消し、
  高Q超低閾値モードと低Q超高速直接変調モードのトレードオフ領域を特定して目標値を再設定する。

simulation:
  pattern: standalone
  description: |
    outputs/20261027-06-p1-spec02-modulation-kfactor/run.py をローカル Python または WSL にて実行。
    変調応答曲線 H(f)、緩和振動周波数 f_r、減衰率 γ、トレードオフマップを出力する。
  entrypoint: run.py
  environment: "Local Python 3.9+ (Windows / WSL Ubuntu / macOS) または HP Z840 pmp"
  expected_runtime: "約 3〜10 秒"

output:
  files:
    - summary.csv
    - modulation_response_curves.png
    - Q_vs_bandwidth_threshold_tradeoff.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・GUI非依存プロット・要約CSV出力OK）。
  実行手順の詳細は outputs/20261027-06-p1-spec02-modulation-kfactor/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-06-p1-spec02-modulation-kfactor/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 07】`tasks/ready/20261027-07-human-p1-mpb-moire-slowlight-bands.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-07-human-p1-mpb-moire-slowlight-bands.yaml

title: "P1-③: MPBによるモアレ超格子導波路のバンド分散・群屈折率 n_g・GBP計算の実行"
executor: human
size: medium
priority: 中
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-07-p1-mpb-moire-slowlight-bands.yaml

purpose: |
  【分類 H-2 / ロードマップ P1-③ / RQ3（research_policy.md §6.1, §7.1, §9）】
  MPB 1.11.1 を用いてモアレ超格子導波路のライトライン下のバンド分散 ω(k)、群屈折率 n_g、
  群屈折率帯域積（GBP）を計算し、実用的なスローライト動作領域（n_g ≈ 20〜100）を定量評価する。

simulation:
  pattern: simulation_mpi
  description: |
    outputs/20261027-07-p1-mpb-moire-slowlight-bands/run.py を実行。
    デフォルト 2D 計算（--dim 2）および高精度 3D 計算（--dim 3 --res 16）を実行する。
  entrypoint: run.py
  environment: "HP Z840 WSL Ubuntu / conda pmp (mpb 1.11.1)"
  expected_runtime: "2D MPB: 約 2〜5 分 / 3D MPB: 約 30〜60 分"

output:
  files:
    - summary.csv
    - moire_band_structure_and_ng.png
    - slowlight_GBP_tradeoff.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・MPIガード・HDF5削除・10000字完結性OK）。
  実行手順の詳細は outputs/20261027-07-p1-mpb-moire-slowlight-bands/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-07-p1-mpb-moire-slowlight-bands/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

### 【Task 08】`tasks/ready/20261027-08-human-p1-cavity-waveguide-coupling.yaml`

```yaml
# 人間実行タスク定義（シミュレーション・数値計算用）。運用・検収ルールは TASK_MANAGEMENT.md §4 を参照。
# ファイル名: tasks/ready/20261027-08-human-p1-cavity-waveguide-coupling.yaml

title: "P1-④: モアレ共振器–導波路間の断熱・エバネッセント結合 Q_c と臨界結合評価計算の実行"
executor: human
size: large
priority: 中
created: 2026-10-27
model: おまかせ
depends_on:
  - tasks/done/20261027-08-p1-cavity-waveguide-coupling.yaml

purpose: |
  【分類 H-2 / ロードマップ P1-④ / RQ3（research_policy.md §6.5, §9）】
  高Qモアレ共振器と光導波路間のエバネッセント結合品質係数 Q_c、負荷 Q_L、光取り出し効率 η_ext を
  FDTD＋結合モード理論（CMT）で解析し、臨界結合条件（Q_c ≈ Q_0）および最適ギャップ距離を特定する。

simulation:
  pattern: simulation_mpi
  description: |
    outputs/20261027-08-p1-cavity-waveguide-coupling/run.py を実行。
    2D Meep（--dim 2）での高速検証および 3D での確定計算を行う。
  entrypoint: run.py
  environment: "HP Z840 WSL Ubuntu / conda pmp / mpirun -np 8〜20"
  expected_runtime: "2D Meep: 約 5〜15 分 / 3D Meep: 約 1〜3 時間"

output:
  files:
    - summary.csv
    - coupling_Q_and_efficiency_vs_gap.png
    - coupled_mode_field_slice.png

notes: |
  A-4 Pre-flight 静的検収合格済（構文検査・相対パス・MPIガード・HDF5削除・10000字完結性OK）。
  実行手順の詳細は outputs/20261027-08-p1-cavity-waveguide-coupling/RUNBOOK.md を参照。

prepared_at: 2026-10-27 14:15 JST
package: outputs/20261027-08-p1-cavity-waveguide-coupling/
status: prepared
superseded_by:

assignee:
started_at:
completed_at:
outputs:
```

---

## 4. 成果物台帳（`outputs/<タスク名>/result.yaml`）の更新手順

タスク YAML の作成とあわせて、各 `outputs/<タスク名>/result.yaml` の `summary:` 欄に検収合格の旨を記録する。

### 更新方法
各 `result.yaml` の `summary:` 末尾にある「次工程: Antigravity の A-4 Pre-flight」という文言を、以下のように追記・更新する（※`result.yaml` 自体に `status:` キーは追加しないこと）：

```yaml
  次工程: A-4 Pre-flight 検収完了（2026-10-27 14:15 JST）。tasks/ready/20261027-XX-human-*.yaml 起票済（status: prepared）。人間 (User) による計算実行待ち。
```

---

## 5. 全体進行管理表（`TODO.md`）のフラグ同期手順

[`FLAG_MANAGEMENT.md`](../FLAG_MANAGEMENT.md) §3.2 に従い、`TODO.md` のフラグを同期する。

### 5.1 サマリー表（`1. 全体進行ダッシュボード`）の更新
サマリー表の `A4:検収` 完了数を `0 / 4` から **`4 / 4`** に更新し、フェーズ状態バッジを更新する：

```markdown
<!-- TODO-SUMMARY-START -->
| フェーズ | 位置づけ・目標 | 課題数 | `G:生成` 完了 | `A4:検収` 完了 | `H:計算` 完了 | `A5:昇格` (完遂) | フェーズ状態 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **基盤 (Setup)** | 資料ダイジェスト化・ワークスペース規約整備 | 6 | — | — | — | **5 / 6** | 🟦 **概ね完了 (残り A-2 文献確認)** |
| **P0 (直近・最優先)** | ベースライン共振器の数値的妥当性・収束確保 (RQ1) | 4 | **4 / 4** | **4 / 4** | 0 / 4 | **0 / 4** | 🟩 **A4検収済 ➔ H計算実行待ち** |
| **P1 (短期)** | 軽量解析（レート方程式・変調限界）と導波路基礎 (RQ2, RQ3) | 4 | **4 / 4** | **4 / 4** | 0 / 4 | **0 / 4** | 🟩 **A4検収済 ➔ H計算実行待ち** |
| **P2 (中期)** | 新アーキテクチャ（案1・案2）の要素機構の個別検証 (RQ2) | 5 | **0 / 5** | 0 / 5 | 0 / 5 | **0 / 5** | 🟧 **Gタスク3件起票済 (09〜11 実行待ち)** |
| **P3 (長期)** | 成立要素の統合設計・多目的逆設計・GDSII出力・試作 | 3 | **0 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | ⬜ **未着手 (P0〜P2 完了後)** |
<!-- TODO-SUMMARY-END -->
```

### 5.2 ネクストアクション欄（`2. ネクストアクション・キュー`）の更新
- `Antigravity のアクション`:
  - `[x] **[human タスク prepared 化完了]**` に更新
- `人間 (User) のアクション`:
  - `[ ] **[H-1/H-2 計算実行]**` を着手可能として強調

### 5.3 詳細進行チェックリスト（P0, P1）の更新
各課題の 4段階進行状況と備考欄を更新する：
- `- [ ] A4:検収 (prepared)` ➔ **`- [x] A4:検収` (`prepared`)**
- 備考欄: `🟩 **H:計算実行可能 (prepared)**<br>tasks/ready/ 配下に人間タスク起票済`

---

## 6. 完了確認チェックリスト（作業エージェントの自己検証用）

作業完了後、エージェントは以下の項目をすべて確認すること：

- [ ] `tasks/ready/` 配下に `20261027-01-human-...yaml` 〜 `08-human-...yaml` の計8ファイルが存在すること。
- [ ] 各 YAML の `status:` が `prepared` になっていること。
- [ ] 各 YAML の `package:` が `outputs/20261027-XX-.../` を指していること。
- [ ] `tasks/done/` 内の既存 `gemini` タスク YAML が無傷で残っていること。
- [ ] `outputs/*/result.yaml` に誤って `status:` を追加していないこと。
- [ ] `TODO.md` のコメントタグが壊れておらず、サマリー表の数値とバッジが整合していること。
- [ ] `logs/2026-10-27.md` に作業ログが追記されていること。

