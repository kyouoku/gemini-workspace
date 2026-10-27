# gemini-workspace

Gemini（AI Pro）の使用量がリセットされる直前に、準備しておいたタスクを消化するための共有ワークスペース。
**ミュー (Muse)**・**Antigravity**・**人間 (User)** の3者が、すべてタスク契約（YAML）に従って連携し、理論導出・コード生成から数値計算・シミュレーション実行までを回す。

## 構成

- `TODO.md` … **【全体進行管理】** 人間がプロジェクト全体（基盤・P0〜P3）の4段階進行状況とネクストアクションを一目で把握するための統合TODOリスト
- `FLAG_MANAGEMENT.md` … **【小型LLMエージェント用】** 小型LLMエージェントが省コンテキストで `TODO.md` のフラグ更新と状態整合性チェックを行うための専用手順書
- `WORKSPACE_RESTRUCTURE_PROCEDURE.md` … **【ミュー / 小型LLMエージェント用】** ミュー用タスク（`tasks/`・`outputs/`）と人間用シミュレーションタスク（`human_tasks/`・`sim_runs/`）のフォルダ分割・ファイル移動手順書
- `WORKFLOW.md` … **【ミュー必読・軽量】** コア運用ルール（ミューが読み込むファイルの定義、`executor: gemini` の実行手順、ミュー停止時の Antigravity 代行ルール）
- `TASK_MANAGEMENT.md` … **【Antigravity / User 用】** タスク振り分け基準（A-1〜A-5 / G-1〜G-5 / H-1〜H-2）、起票・プロンプト設計基準、大容量ファイル・新陳代謝ルール（※ミューは読み込み不要）
- `research_policy.md` … 研究方針書（研究背景・理論・新アーキテクチャ案・光導波路応用・シミュレーション方針・ロードマップ）
- `.gitignore` … 大容量データ（`.h5`, `.gds`, `raw_*.csv`, チェックポイント等）のGit誤コミット防止設定
- `new_architecture_ideas/` … 新たなアーキテクチャ案仕様書（Merging-BIC × ディラック渦、1Dモアレナノビーム）
- `simulation/` … 日常研究用FDTD電磁界シミュレーションコード群（正本：`run_sim.py`, 各モジュール）
- `materials/` … 論文・測定データ等のインプット資料（Antigravity が作成するミュー参照用の構造化ダイジェスト `*.summary.md` は `materials/extracted/`）
- **`tasks/` … 【ミュー専用 (`executor: gemini`)】理論導出・コード生成タスク管理**
  - `tasks/ready/` … 未着手・準備完了のミュー用タスク（1タスク＝1 YAMLファイル）
  - `tasks/doing/` … ミュー（または代行 Antigravity）が作業中のタスク
  - `tasks/done/` … 完了したミュー用タスク（古いタスク・中止タスクは `tasks/archive/` へ退避）
  - `tasks/template.yaml` … `executor: gemini` タスクの雛形
  - `tasks/runbook-template.md` … ミューが `RUNBOOK.md` を生成する際に参照する手順書雛形
- **`outputs/` … 【ミュー専用 (`executor: gemini`)】生成台帳・理論ドキュメント格納先**
  - `outputs/<タスク名>/` … ミュー完了マニフェスト `result.yaml` および理論導出・解析レポート（`theory_derivation.md` 等）を保管（実行コードが `sim_runs/` へ移動された後は完全不変 Frozen）
- **`human_tasks/` … 【人間専用 (`executor: human`)】シミュレーション・数値計算タスク管理**
  - `human_tasks/ready/` … 検収済み・実行待ち（`status: prepared`）または準備中（`status: draft`）の人間実行タスク
  - `human_tasks/doing/` … 人間が現在計算実行中のタスク
  - `human_tasks/done/` … 人間が計算を完了したタスク（古いタスクは `human_tasks/archive/` へ退避）
  - `human_tasks/template-human.yaml` … `executor: human` タスクの雛形
  - `human_tasks/PREPARE_HUMAN_TASKS_PROCEDURE.md` … A-4 検収後の人間タスク起票・配備手順書
- **`sim_runs/` … 【人間専用 (`executor: human`)】実行コードパッケージ＆計算結果格納先**
  - `sim_runs/<タスク名>/` … `outputs/` から移動（配備）された実行コード一式（`run.py`, 補助 `.py`, `RUNBOOK.md`）および計算実行結果（`results/summary.csv`, `results/*.png`, 人間実行記録 `result.yaml`）
- `logs/` … 実行ログ（1日1ファイル、月次で `logs/archive/` へ整理）

## 進め方

- **全体進捗の確認（人間）**: `TODO.md` でフェーズ別進捗と「今すぐ誰が何をすべきか（ネクストアクション）」を確認する。
- **シミュレーション実行（人間）**: `human_tasks/ready/*.yaml`（`status: prepared`）を確認し、`sim_runs/<タスク名>/RUNBOOK.md` に従って `sim_runs/<タスク名>/run.py` を実行する。
- **フラグ更新（小型LLMエージェント）**: `FLAG_MANAGEMENT.md` の手順（末尾のコピペ用プロンプト）に従って `TODO.md` を最新状態に同期する。
- **ミュー（実行時）**: `WORKFLOW.md` と `tasks/ready/*.yaml`（および指定の `input.files`）のみを読み込んで実行する。
- **Antigravity / User（起票・管理・フォールバック時）**: `TASK_MANAGEMENT.md` を参照。

## 研究方針・シミュレーション環境
- 研究方針・理論背景・新アーキテクチャ・光導波路応用: `research_policy.md`
- 新アーキテクチャ案仕様書: `new_architecture_ideas/`
- 計算機・ライブラリ環境: `pmp.md`
- シミュレーションコード仕様と実行手順: `simulation/README.md`
