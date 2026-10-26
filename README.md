# gemini-workspace

Gemini（AI Pro）の使用量がリセットされる直前に、準備しておいたタスクを消化するための共有ワークスペース。
MuseとAntigravityの両方が、このリポジトリでタスクと成果品をやり取りする。

## 構成

- `research_policy.md` … 研究方針書（研究背景・理論・新アーキテクチャ案・光導波路応用・シミュレーション方針・資料管理ルール）
- `new_architecture_ideas/` … 新たなアーキテクチャ案仕様書（Merging-BIC × ディラック渦、1Dモアレナノビーム）
- `simulation/` … 日常研究用FDTD電磁界シミュレーションコード群（`run_sim.py`, 各モジュール）
- `materials/` … 論文・測定データ等のインプット資料（順次追加予定）
- `tasks/ready/` … 未着手のタスク（1タスク=1ファイル）
- `tasks/doing/` … 作業中のタスク（着手した側がここへ移す）
- `tasks/done/` … 完了したタスク
- `tasks/template.md` … タスクの雛形
- `outputs/` … 成果品（タスクごとにフォルダを作る）
- `logs/` … 実行ログ（1日1ファイル）

## 進め方

詳しい運用ルールは `WORKFLOW.md` を参照。

## 研究方針・シミュレーション環境
- 研究方針・理論背景・新アーキテクチャ・光導波路応用: `research_policy.md`
- 新アーキテクチャ案仕様書: `new_architecture_ideas/`
- 計算機・ライブラリ環境: `pmp.md`
- シミュレーションコード仕様と実行手順: `simulation/README.md`
