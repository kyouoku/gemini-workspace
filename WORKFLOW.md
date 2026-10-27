# コア運用ルール（WORKFLOW.md）

本ファイルは **ミュー (Muse)** が実行時に読み込む軽量版マニュアルであり、タスク実行の最小規約を定義する。
タスクの振り分け基準・起票時の前処理・大容量ファイル管理・新陳代謝ルール（Antigravity / User 向け）は `TASK_MANAGEMENT.md` に分離している。

---

## 1. ミュー（`executor: gemini`）が読み込むファイルの定義

ミューのコンテキスト消費を最小化するため、読み込むファイルを以下の通り厳格に制限する。

| 区分 | 対象ファイル | ルール |
| :--- | :--- | :--- |
| **① ラン開始時に読む（必読）** | ・`WORKFLOW.md`（本ファイル）<br>・`tasks/ready/*.yaml`（ミュー用の未着手タスク一覧） | `tasks/` は `executor: gemini` 専用フォルダ（人間用タスクは `human_tasks/` に分離済み）。前提タスク（`depends_on`）がすべて `tasks/done/`（または `human_tasks/done/`）にあり `status: completed` のものから、優先度（`高` ➔ `中` ➔ `低`）・連番順に選択する（`superseded` / `canceled` は前提充足にならない）。 |
| **② タスク実行時に読む（指定分のみ）** | ・着手したタスク YAML の **`input.files` に明記されたファイルのみ** | 原則として合計 30,000 字（約 30〜40 KB）以内に調整済み。指定外のファイルを自律的に探索して読み込まない。 |
| **③ 読み込み禁止（原則読まない）** | ・`TASK_MANAGEMENT.md`（管理・起票規約）<br>・`research_policy.md` 全文、`pmp.md` 全文、`simulation/run_sim.py` 等の大型文書（25 KB 超）<br>・`tasks/done/`, `tasks/archive/`, `human_tasks/`, `sim_runs/`, 過去ログ<br>・バイナリ（`.pdf`, `.png`, `.h5`, `.gds`） | 論文や大型仕様書の内容が必要な場合は、Antigravity が事前に作成した抜粋または構造化ダイジェスト（`materials/extracted/*.summary.md`）が `input.files` に指定される。 |

### フォルダ分割と状態管理の原則（フラグの正は1か所）

- **ミュー用と人間用のフォルダ完全分離**:
  - **ミュー（`executor: gemini`）系統**: タスク YAML は **`tasks/{ready,doing,done,archive}/`**、生成台帳・理論ドキュメントは **`outputs/<タスク名>/`** に置く。
  - **人間（`executor: human`）系統**: タスク YAML は **`human_tasks/{ready,doing,done,archive}/`**、実行するべきシミュレーションコード一式（`run.py`, 補助 `.py`, `RUNBOOK.md`）は **`sim_runs/<タスク名>/`** に置く。
  - **提出用フォルダ `outputs/` の事前作成ルール**: タスク起票・振り分け時、必ず対応する提出用空フォルダ **`outputs/<タスク名>/`**（`.gitkeep` 付き）を作成する。
  - **成果品提出と自動ステータス更新**: 人間が計算完了後、成果品（`summary.csv`, 主要画像等）を `outputs/<タスク名>/` に配置すると、資料整理作業（`scripts/sync_task_state.py`）が自動でそれを検知し、タスクの `status: completed` 更新、`done/` への移動、および `TODO.md` のフラグ同期を自動実行する。
- 状態の正は各タスク YAML の `status` のみ。フォルダ（`ready` / `doing` / `done`）は `status` と必ず一致させ、状態遷移は「フォルダ移動＋`status` 更新」を同じ push で行う。
- `outputs/<タスク名>/result.yaml` および `sim_runs/<タスク名>/result.yaml` に `status` は書かない（成果物の台帳であり、状態管理はタスク側）。`superseded_by` のポインタは `result.yaml` にも書いてよい。

| 系統 | フォルダ | `status` | 意味 |
| :--- | :--- | :--- | :--- |
| **`gemini` (ミュー)** | `tasks/ready/` | （空欄） | ミュー：未着手 |
| **`gemini` (ミュー)** | `tasks/doing/` | `running` / `partial` / `error` | ミュー：実行中 / 途中停止・エラー |
| **`gemini` (ミュー)** | `tasks/done/` | `completed` / `superseded` / `canceled` | ミュー：完了 / 置き換え / 中止 |
| **`human` (人間計算)** | `human_tasks/ready/` | `draft` / `prepared` | 人間：起票済み・準備中 / 検収済み（`sim_runs/` 配備完了）で実行待ち |
| **`human` (人間計算)** | `human_tasks/doing/` | `running` / `partial` / `error` | 人間：計算実行中 / 中断・エラー（再開・修正待ち） |
| **`human` (人間計算)** | `human_tasks/done/` | `completed` / `superseded` / `canceled` | 人間：計算完了 / 置き換え / 中止 |

---

## 2. 3者の役割概要とミュー停止時のフォールバック

1. **ミュー (Muse)** (`executor: gemini` / `assignee: muse` または `claude`)：
   - **役割**: 論文・大型資料の要約**以外**のすべてのテキスト・数式・コード生成（理論導出、計算スクリプト `run.py` 作成、手順書 `RUNBOOK.md` ドラフト作成、結果 CSV 解析コード作成、エラー修正パッチ作成）。
   - **制約**: プログラム実行不可、Web検索禁止（書誌ハルシネーション防止）、出力は1ファイル **10,000 字以内**。
   - **実行経路（2026-10-27〜）**: Gemini の操作自体はユーザーが Web 版で行う。ミューは Drive 受け渡し用の入力バンドル（ラッパー付き）を用意し、返ってきた結果を本リポジトリへ格納する（形式は §3 の「STEP 2 補足」）。ミューが Gemini を直接操作する自動消化ランは停止中（§4）。
2. **Antigravity** (`assignee: antigravity`)：
   - **役割**: 論文 PDF・大型資料のテキスト抽出と構造化ダイジェスト（`*.summary.md`）作成、Web 検索による文献裏付け、タスク分割・起票、`human` タスクの検収・`sim_runs/<タスク名>/` への実行コード配備・`human_tasks/ready/` への起票（`status: prepared` 化）、検証済み成果の正本（`research_policy.md` / `simulation/`）への昇格統合。
   - **【ミュー停止時の代行（フォールバック）】**: ミューのセッション切れ・使用量上限・24時間以上の放置・緊急の前提タスク滞留時は、**Antigravity が `executor: gemini` のタスクを直接引き受け（`assignee: antigravity`）、ミューと同一の契約・出力形式で完遂する**。
3. **人間 (User)** (`executor: human` / `assignee: user`)：
   - **役割**: `human_tasks/ready/` にて `status: prepared` になったシミュレーション・数値計算タスク（実行コード・手順書は `sim_runs/<タスク名>/RUNBOOK.md`）の実行専任。

---

## 3. `executor: gemini` タスクの実行手順（ミュー / Antigravity 共通）

### STEP 1: 着手（ロック取得）
1. `tasks/ready/` から対象の YAML を選び、`tasks/doing/` へ移動する。
2. YAML 下部に `status: running`、`assignee`（`muse` / `claude` / `antigravity`）、`started_at`（`YYYY-MM-DD HH:MM JST`）を記入し、すぐ push する。
3. `tasks/doing/` にある他者担当のタスクには手を出さない（ただし 24 時間以上停止している場合は Antigravity が引き継ぎ可）。

### STEP 2: 生成と出力作成の厳守ルール
タスク YAML の `input.prompt` と `input.files` に従い、`outputs/<タスクファイル名（拡張子なし）>/` フォルダ内に `output.files` 指定の成果物を作成する（※その後、A-4 検収・配備工程にて実行コード `run.py`・補助 `.py`・`RUNBOOK.md` は `sim_runs/<タスク名>/` へ移動配備され、`outputs/<タスク名>/` には生成台帳 `result.yaml` と理論ドキュメント `theory_derivation.md` 等が不変記録として残る）。

- **出力サイズ上限**: 1ファイルあたり **10,000 字（Python コードで約 250〜300 行）以内**。途中切れを絶対に起こさないこと。
- **省略禁止**: コード内で `# ...` や `# 既存コードと同じ` のような中略をしない。既存大型ファイルを拡張する場合は、追加・変更する関数のみを独立モジュールまたは `run.py` として全文出力する。
- **未検算数値の明示**: チャット内で計算・概算した数値には必ず **`[E3:未検算]`** タグを付ける（確定値 `[E2]` は後の `human` タスク実行で得る）。
- **シミュレーション・計算コード（`run.py`）作成時の必須基準**:
  1. **パラメータ先頭集約**: 変更しうる物理・数値パラメータはファイル先頭に大文字定数等でまとめ、コメントで単位（`[um]`, `[nm]` 等）を明記する。
  2. **相対パス出力**: `RESULTS_DIR = Path(__file__).resolve().parent / "results"` を自動作成し、図表は `plt.savefig(..., dpi=180, bbox_inches="tight")` で保存する（`plt.show()` は使わない）。これにより `sim_runs/<タスク名>/run.py` へ移動後もコード無修正で `sim_runs/<タスク名>/results/` に出力される。
  3. **要約 CSV の出力**: スイープや数値計算では、数十行以内の要約表 `results/summary.csv` を必ず出力する。
  4. **MPI ガードと進捗表示**: Meep / MPB 並列計算では `mp.am_master()` ガードで多重出力を防ぎ、10% 刻み等で進捗を表示する。
  5. **大容量 `.h5` の自動削除**: 3D 電界ダンプ等の `.h5` はスクリプト内で 2D 断面画像・統計量（$V_m$ 等）へ縮約した後、スクリプト終了前に自動削除する。
- **手順書（`RUNBOOK.md`）作成時**: `tasks/runbook-template.md` の構成に従い、`sim_runs/<タスク名>/` でのコピペ実行コマンドと簡易チェック基準を記載する。

### STEP 2 補足: Drive 受け渡し時の入出力形式（ユーザー実行経路）

ユーザーが Web 版 Gemini で実行する場合の標準形式。ミューが用意する入力バンドルと、ユーザーが返す結果ファイルに適用する。

- **入力バンドル**: 1タスク1ファイル（`task-<連番>-bundle.md`）を Google Drive のルートに置く。構成は「実行ラッパー（下記の出力形式を指定する定型文）＋ `===== タスク本文 =====` ＋ `input.prompt` ＋ 参照ファイル（各ファイルを `===== 参照ファイル: <パス> =====` 見出し付きで連結）」。今後もすべてのバンドルにこのラッパーを含める。
- **出力形式（ラッパーで Gemini に指定する契約）**:
  - 成果物全体を、バッククォート3つ＋言語指定 `markdown` のコードブロック1つにまとめて全文出力する。要約・省略は禁止。4つ以上のフェンスはスマホ版 Gemini でダウンロードボタンが出ないため使わない。
  - 各ファイルは `===== ファイル: <ファイル名> =====` の見出し行で区切る。
  - 成果物の本文中にコードフェンス（`` ```bash `` 等）が含まれる場合は、そのフェンスは必ず `~~~`（チルダ3つ）で書く。バッククォートのフェンスは外側のブロックを途中で閉じて壊すため。受け取り側（ミュー）が格納時にフェンス行だけをバッククォートへ戻す。
  - `[cite: 1]` のような参照マークは入れない。
- **結果の返し方**: ユーザーはコードブロックをダウンロードし、ファイル名はダウンロード時のデフォルト名（例：`gemini-code-<数字>.md`）のまま Drive ルートに置く（リネームしない）。タスクの特定はミューが内容（ファイル見出し・課題番号）から行う。
- **ミューの格納処理**: 結果をダウンロードし、見出しで分割し、フェンス行の `~~~` を ``` へ復元し、完全性（`output.files` がすべて揃い、各ファイルが末尾まで完結していること）を確認してから STEP 3 の手順で格納する。不完全な結果は格納せず、不足分をユーザーに依頼する。格納済みの結果ファイルは Drive の `gemini-workspace/archive` へ移す。

### STEP 3: 完了とマニフェスト（`result.yaml`）作成
1. `outputs/<タスク名>/result.yaml` を以下のフォーマットで作成する（`status` は書かない。状態はタスク YAML の `status` が正）。
   ```yaml
   task: tasks/done/YYYYMMDD-XX-title.yaml
   superseded_by:
   completed_at: YYYY-MM-DD HH:MM JST
   executor: gemini
   assignee: muse             # muse | claude | antigravity
   model:                     # 使用したモデル名
   artifacts:                 # 生成した成果物ファイル名一覧（実行コードは A-4 検収時に sim_runs/<タスク名>/ へ移動される）
     - run.py
     - RUNBOOK.md
   summary: |
     （何をしたか1〜3行で記載。未検算の数値を含む場合は [E3:未検算] と明記）
   error:
   ```
2. タスク YAML を `tasks/doing/` から `tasks/done/` へ移動し、`status: completed`、`completed_at`、`outputs: outputs/<タスク名>/` を記入する。
3. `logs/YYYY-MM-DD.md` に1ラン分の実行記録（対象リセット時刻、処理したタスク、使用モデル、残課題）を追記して push する。

---

## 4. 自動消化ランの制約（ミュー）

**【2026-10-27 以降は停止中】** 無人の自動消化ランは行わない（GitHub 書き込みに都度承認が必要で、無人実行が成立しないため）。現在の標準経路は §3「STEP 2 補足」の Drive 受け渡しであり、再開はユーザーの指示があった場合のみとする。以下は再開時の制約として残す。

- 自動ランが処理するのは `tasks/` 内の `executor: gemini` タスクのみ（`human_tasks/` への人間タスク配備・`status: prepared` 化は Antigravity または専用手順書に従うエージェントが行う）。
- **時間枠**: 使用量リセット 30 分前に開始し、**リセット 15 分前以降は新規タスクに着手しない**（サイズ目安：`small` は約 10 分以内、`large` は週間リセット前や余裕がある枠向け）。
- **異常時の停止**: Gemini のサインインセッション切れで再サインインできない場合や、GitHub 書き込み承認待ちで止まった場合は、無理に進めず停止して報告に残す（残タスクは Antigravity がフォールバック実行で引き継ぐ）。

---

## 5. 関連ファイル・テンプレート参照先（必要時のみ参照）

- `tasks/template.yaml` … `executor: gemini` タスク定義の雛形（`tasks/ready/` に配置）
- `human_tasks/template-human.yaml` … `executor: human` タスク定義の雛形（`human_tasks/ready/` に配置）
- `tasks/runbook-template.md` … `RUNBOOK.md`（人間実行手順書、`sim_runs/<タスク名>/` に配置）の雛形
- `WORKSPACE_RESTRUCTURE_PROCEDURE.md` … フォルダ分割・ファイル移動手順書（ミュー / 小型LLMエージェント用）
- `TASK_MANAGEMENT.md` … タスク振り分け詳細・フォールバック手順・大型ファイル/新陳代謝ルール（Antigravity / User 用）
