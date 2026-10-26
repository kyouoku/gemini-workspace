# gemini-workspace

Gemini（AI Pro）の使用量がリセットされる直前に、準備しておいたタスクを消化するための共有ワークスペース。
**ミュー (Muse)**・**Antigravity**・**人間 (User)** の3者が、すべてタスク契約（YAML）に従って連携し、理論導出・コード生成から数値計算・シミュレーション実行までを回す。

## 構成

- `WORKFLOW.md` … **【ミュー必読・軽量】** コア運用ルール（ミューが読み込むファイルの定義、`executor: gemini` の実行手順、ミュー停止時の Antigravity 代行ルール）
- `TASK_MANAGEMENT.md` … **【Antigravity / User 用】** タスク振り分け基準（A-1〜A-5 / G-1〜G-5 / H-1〜H-2）、起票・プロンプト設計基準、大容量ファイル・新陳代謝ルール（※ミューは読み込み不要）
- `research_policy.md` … 研究方針書（研究背景・理論・新アーキテクチャ案・光導波路応用・シミュレーション方針・ロードマップ）
- `.gitignore` … 大容量データ（`.h5`, `.gds`, `raw_*.csv`, チェックポイント等）のGit誤コミット防止設定
- `new_architecture_ideas/` … 新たなアーキテクチャ案仕様書（Merging-BIC × ディラック渦、1Dモアレナノビーム）
- `simulation/` … 日常研究用FDTD電磁界シミュレーションコード群（`run_sim.py`, 各モジュール）
- `materials/` … 論文・測定データ等のインプット資料（Antigravity が作成するミュー参照用の構造化ダイジェスト `*.summary.md` は `materials/extracted/`）
- `tasks/ready/` … 未着手・準備完了のタスク（1タスク＝1 YAMLファイル）
- `tasks/doing/` … 作業中のタスク（着手した側がここへ移す）
- `tasks/done/` … 完了したタスク（フェーズ区切りや月次整理で古いタスク・中止タスクは `tasks/archive/` へ退避）
- `tasks/template.yaml` … `executor: gemini`（ミュー主力 / Antigravity 代行可）タスクの雛形
- `tasks/template-human.yaml` … `executor: human`（人間実行：シミュレーション・数値計算）タスクの雛形
- `tasks/runbook-template.md` … `human` タスク用手順書（`RUNBOOK.md`）の雛形
- `outputs/` … 成果品および `human` タスク実行パッケージ（タスクごとにフォルダを作り、`result.yaml` と要約結果 `results/summary.csv` 等を置く）
- `logs/` … 実行ログ（1日1ファイル、月次で `logs/archive/` へ整理）

## 進め方

- **ミュー（実行時）**: `WORKFLOW.md` と `tasks/ready/*.yaml`（および指定の `input.files`）のみを読み込んで実行する。
- **Antigravity / User（起票・管理・フォールバック時）**: `TASK_MANAGEMENT.md` を参照。

## 研究方針・シミュレーション環境
- 研究方針・理論背景・新アーキテクチャ・光導波路応用: `research_policy.md`
- 新アーキテクチャ案仕様書: `new_architecture_ideas/`
- 計算機・ライブラリ環境: `pmp.md`
- シミュレーションコード仕様と実行手順: `simulation/README.md`
