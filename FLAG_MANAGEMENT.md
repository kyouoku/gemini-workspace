# 小型LLMエージェント向け フラグ管理・進行同期手順書（FLAG_MANAGEMENT.md）

本ドキュメントは、**小型・軽量LLMエージェント**（Flash / Flash-Lite クラス、またはローカル小型モデル等）が、リポジトリ内のタスク実行状態を読み取り、人間用の進行管理表 [`TODO.md`](./TODO.md) のフラグ（チェックボックス・状態バッジ・集計表）を正確に更新・維持するための**専用マニュアル**である。

---

## 1. 基本原則（必ず守ること）

1. **一次情報（SSOT）と2系統フォルダの尊重**:
   - 本ワークスペースのタスクと成果物は、以下の**2系統**に完全分離されている（`WORKFLOW.md` §1 準拠）：
     - **ミュー（`executor: gemini`）系統**: タスク YAML は `tasks/{ready,doing,done}/`、生成完了台帳・理論ドキュメントは `outputs/<タスク名>/`
     - **人間（`executor: human`）系統**: タスク YAML は `human_tasks/{ready,doing,done}/`、実行するべきシミュレーションコード一式（`run.py`, `RUNBOOK.md`）と計算結果（`results/summary.csv`, `result.yaml`）は `sim_runs/<タスク名>/`
   - `TODO.md` は人間がプロジェクト全体の進行を一目で把握するための**統合ダッシュボード**であり、上記一次情報の実態に合わせて更新する（根拠なくフラグを `[x]` にしてはならない）。
2. **省コンテキスト原則（大型ファイルの読み込み厳禁）**:
   - 小型LLMエージェントのコンテキスト溢れ・ハルシネーションを防ぐため、**コード（`.py`）や大型仕様書（`research_policy.md` 等）の本文は絶対に読み込まない**。ファイル一覧と軽量メタデータ（YAML 末尾等）のみを確認する。
3. **構造維持の原則（フォーマット破壊禁止）**:
   - `TODO.md` を更新する際は、`<!-- TODO-...-START -->` 〜 `<!-- TODO-...-END -->` のコメントタグおよび各課題の固定識別子（`[ID:P0-1]` 等）を絶対に削除・変更しない。

---

## 2. 読み込むファイル・読み込まないファイルの厳格定義

| 区分 | 対象ファイル・確認方法 | 理由・制限 |
| :--- | :--- | :--- |
| **✅ 必ず確認する（軽量）** | 1. `TODO.md`（全文）<br>2. ミュー用 `tasks/{ready,doing,done}/` および人間用 `human_tasks/{ready,doing,done}/` の**ファイル名一覧**<br>3. 各 YAML（`tasks/*/*.yaml` および `human_tasks/*/*.yaml`）の**冒頭10行**（`title`, `executor`）と**末尾15行**（`status`, `prepared_at`, `package`, `completed_at`, `outputs`）<br>4. `outputs/*/` および `sim_runs/*/` 配下の**ファイル名一覧**と各 `result.yaml`（全文、約20行）<br>5. `logs/` の最新日付ファイル1本（末尾50行） | これだけで全タスクの4段階進行状況を 100% 判定できる。合計読み込み量は数 KB に収まる。 |
| **🚫 絶対に読まない（禁止）** | ・`sim_runs/*/*.py`, `outputs/*/*.py`, `simulation/*.py`（Python コード本文）<br>・`outputs/*/theory_derivation.md`, `sim_runs/*/RUNBOOK.md`（本文）<br>・`research_policy.md` 全文、`new_architecture_ideas/*.yaml` 全文<br>・`materials/*.pdf`, `sim_runs/*/results/*.png`, `*.h5`, `*.gds` | フラグ判定にはファイルの中身は不要であり、「ファイルが存在するか」「`result.yaml` にエラーがないか」だけで十分であるため。 |

---

## 3. フラグ記号と4段階パイプラインの機械的判定ルール

`TODO.md` の各研究課題（`[ID:P0-1]` 等）は、以下の4つのサブステップを持つ。小型LLMエージェントは、**以下の判定表（If-Then ルール）に機械的に当てはめて**各記号を決定すること。

### 3.1 使用するフラグ記号（5種類のみ）

- `[ ]` ：**未着手 / 前工程待ち**
- `[~]` ：**進行中 / 実行待ち（バンドル配布済・計算中）**
- `[x]` ：**完了**
- `[!]` ：**エラー / 途中切れ / 要対応**
- `[-]` ：**中止 / 別タスクで置き換え済み (`superseded` / `canceled`)**

---

### 3.2 4段階パイプライン（`G:生成` ➔ `A4:検収` ➔ `H:計算` ➔ `A5:昇格`）の判定表

対象のタスク識別名（例：`20261027-01-p0-bowtie-local-convergence`、人間タスク名：`20261027-01-human-p0-bowtie-local-convergence`）について、上から順に判定する。

#### ① 第1段階：`G:生成`（ミュー / Gemini によるコード・理論・手順書生成）

| 条件（`tasks/` および `outputs/` の実態） | 設定するフラグ | 備考欄の表記例 |
| :--- | :---: | :--- |
| ミュー用タスク YAML がまだ起票されていない（`tasks/` 内のどこにも無い） | `- [ ] G:生成` | `⬜ 未起票` |
| `tasks/ready/<タスク名>.yaml` にあり、`status:` が空欄（または Drive バンドル配布済） | `- [~] G:生成` | `🟧 G:生成待ち` |
| `tasks/doing/<タスク名>.yaml` にあり、`status: running` | `- [~] G:生成` | `🟦 G:生成実行中` |
| `tasks/doing/<タスク名>.yaml` にあり、`status: partial` または `error` | `- [!] G:生成` | `🟥 G:生成エラー/途中切れ` |
| `tasks/done/<タスク名>.yaml` にあり、`status: completed` かつ `outputs/<タスク名>/result.yaml` が存在する | `- [x] G:生成` | （次段階 `A4:検収` の判定へ進む） |
| `tasks/done/<タスク名>.yaml` にあり、`status: superseded` または `canceled` | `- [-] G:生成` | `⬛ 差替済 / 中止` |

#### ② 第2段階：`A4:検収`（Antigravity による Pre-flight 検収・`sim_runs/` 配備・`human_tasks/ready/` への `prepared` 起票）

※ `G:生成` が `[x]` の場合のみ判定する（`G:生成` が `[x]` でなければ自動的に `- [ ] A4:検収`）。

| 条件（`human_tasks/` および `sim_runs/` の実態） | 設定するフラグ | 備考欄の表記例 |
| :--- | :---: | :--- |
| 対応する `human_tasks/ready/<人間タスク名>.yaml` が未作成（または `status: draft`）、または `sim_runs/<タスク名>/run.py` が未配備 | `- [ ] A4:検収` | `🟨 A4:検収・配備待ち` |
| 検収で問題が見つかり修正待ち（`status: error` または G-5 デバッグタスク起票中） | `- [!] A4:検収` | `🟥 A4:検収差戻し` |
| 以下の**すべて**（または第3段階完了）を満たす場合：<br>・`human_tasks/{ready,doing,done}/` 内の対応 YAML の `status:` が `prepared` / `running` / `completed` になっている<br>・`sim_runs/<タスク名>/run.py` および `RUNBOOK.md` が配備されている | `- [x] A4:検収` | `🟩 H:計算実行可能 (prepared)`<br>（または次段階の表記） |

#### ③ 第3段階：`H:計算`（人間 User によるローカル / Z840 での `sim_runs/<タスク名>/run.py` 実行）

※ `G:生成` が `[x]` の場合のみ判定する。

| 条件（`outputs/`、`human_tasks/` および `sim_runs/` の実態） | 設定するフラグ | 備考欄の表記例 |
| :--- | :---: | :--- |
| `outputs/<タスク名>/` に成果品がなく、`sim_runs/<タスク名>/results/summary.csv` も存在しない（かつ実行中でもない） | `- [ ] H:計算` | （前段階の状態を維持） |
| 対応する人間タスクが `human_tasks/doing/` にあり `status: running` | `- [~] H:計算` | `🟦 H:計算実行中` |
| `sim_runs/<タスク名>/error_excerpt.log` が存在する、または `human_tasks/doing/` で `status: error` / `partial` | `- [!] H:計算` | `🟥 H:計算エラー (G-5待ち)` |
| `outputs/<タスク名>/` に成果品（`summary.csv` 等）が存在する、または `sim_runs/<タスク名>/results/summary.csv` が存在する（かつ `human_tasks/done/` に完了記録済み） | `- [x] H:計算` | `🟪 A5:正本昇格待ち` |

#### ④ 第4段階：`A5:昇格`（Antigravity による `research_policy.md` / `simulation/` への統合）

※ `H:計算` が `[x]` の場合のみ判定する（`H:計算` が `[x]` でなければ自動的に `- [ ] A5:昇格`）。

| 条件（リポジトリの実態） | 設定するフラグ | 備考欄の表記例 |
| :--- | :---: | :--- |
| `H:計算` は `[x]` だが、最新 `logs/` やタスク YAML の `notes` に「`research_policy.md` へ `[E2]` 昇格完了（A-5 完了）」の記録がまだない | `- [ ] A5:昇格` | `🟪 A5:正本昇格待ち` |
| タスク YAML の `notes`、`sim_runs/<タスク名>/result.yaml`、または `logs/` に「A-5 昇格完了 / `[E2]` 反映済」の明記がある | `- [x] A5:昇格` | `✅ 完遂 ([E2]昇格済)` |

---

## 4. 小型LLMエージェントの作業手順（STEP 1 〜 STEP 4）

フラグ更新を指示された小型LLMエージェントは、必ず以下の4ステップを順番に実行する。

### STEP 1: リポジトリ状態の軽量スキャン
1. ミュー用 `tasks/{ready,doing,done}/` および人間用 `human_tasks/{ready,doing,done}/` 内の `.yaml` ファイル一覧を取得する。
2. 各 `.yaml` ファイルの末尾15行を読み取り、`status:`, `assignee:`, `prepared_at:`, `package:`, `completed_at:`, `outputs:` の値を確認する。
3. `outputs/` および `sim_runs/` 配下の各タスクフォルダについて、以下を確認する：
   - `outputs/<タスク名>/` に成果品（`.gitkeep` 以外のファイル）が存在するか（存在する場合、`python scripts/sync_task_state.py` を実行するか、タスク YAML を `done/` へ移動して `status: completed` とする）。
   - `outputs/<タスク名>/result.yaml` が存在するか（存在すれば読み取る）。
   - `sim_runs/<タスク名>/run.py` および `RUNBOOK.md` が配備されているか（存在確認のみ。中身は読まない）。
   - `sim_runs/<タスク名>/results/summary.csv` が存在するか（存在確認のみ。中身は読まない）。
   - `sim_runs/<タスク名>/error_excerpt.log` または `sim_runs/<タスク名>/result.yaml` が存在するか。
4. `logs/` 内の最新日付の `.md` ファイル末尾を読み、直近の完了・検収・配備・昇格イベントを確認する。

### STEP 2: 一次情報の不整合チェック（ガードレール）
`WORKFLOW.md` §1 の「フォルダ分割と状態管理の原則」に照らし、以下の不整合がないかチェックする。
- **不整合パターンA**: `tasks/done/` または `human_tasks/done/` にあるのに、YAML 内の `status:` が空欄または `running` のままになっている。
- **不整合パターンB**: `tasks/doing/` または `human_tasks/doing/` にあるのに、YAML 内の `status:` が空欄になっている。
- **不整合パターンC**: `tasks/` 内に誤って `executor: human` の YAML が置かれている、または `outputs/<タスク名>/` 内に `sim_runs/<タスク名>/` へ移動すべき `run.py` が残置されている（A-4 検収完了後の場合）。

> **対処ルール**:
> - ユーザーから「YAML のフラグ修正やファイル整理も行ってよい」と許可されている場合は、実態に合わせて修正または [`WORKSPACE_RESTRUCTURE_PROCEDURE.md`](./WORKSPACE_RESTRUCTURE_PROCEDURE.md) に従って整理する。
> - `TODO.md` のみの編集権限で動いている場合は、YAML は勝手に書き換えず、STEP 4 の最終報告で「⚠️ 不整合検出：`<ファイルパス>` の状態・配置が未更新です」と人間に通知する。

### STEP 3: `TODO.md` の更新
1. **詳細チェックリスト（`<!-- TODO-LIST-P0-START -->` 等）の更新**:
   - 各 `[ID:...]` 行の4段階フラグ（`G:生成`, `A4:検収`, `H:計算`, `A5:昇格`）と「現在の状態・備考」列を、§3.2 の判定表に従って更新する。
   - 新規に起票されたタスク YAML が `tasks/ready/` や `human_tasks/ready/` に追加されていた場合は、該当フェーズの表の末尾（または未起票だった枠）にタスクファイル名を紐付ける。
2. **全体進行ダッシュボード（`<!-- TODO-SUMMARY-START -->` 〜 `END`）の再集計**:
   - 各フェーズの完了数（`X / N`）を数え直し、表の数値を更新する。数え間違いを防ぐため、必ず詳細表の `[x]` の個数を直接カウントすること。
3. **ネクストアクション・キュー（`<!-- TODO-NEXT-ACTIONS-START -->` 〜 `END`）の更新**:
   - 完了したアクションに `[x]` を付けるか、現在ブロッカーとなっている次工程（例：`A4:検収待ち` のタスク番号、`H:計算` 待ちのタスク番号、未実行の `ready` タスク番号）を具体的に書き換える。
4. **ヘッダーの最終更新日時の更新**:
   - `TODO.md` 冒頭の `> **最終更新**: YYYY-MM-DD HH:MM JST （更新担当: <モデル名/エージェント名>）` を現在日時に更新する。

### STEP 4: 完了報告の出力
作業終了後、ユーザーに向けて以下の形式で **10行以内の簡潔なサマリー** を出力して終了する。

```markdown
### 📋 TODOフラグ更新レポート (YYYY-MM-DD HH:MM JST)
- **変更した課題ID**:
  - `[ID:P0-1]`: `A4:検収` を `[ ]` ➔ `[x]` に更新（状態: 🟩 H:計算実行可能）
- **現在のフェーズ進捗**:
  - P0: G生成 4/4, A4検収 4/4, H計算 0/4, A5昇格 0/4
  - P1: G生成 4/4, A4検収 4/4, H計算 0/4, A5昇格 0/4
  - P2: G生成 0/5 (進行中 3), A4検収 0/5, H計算 0/5, A5昇格 0/5
- **不整合・注意事項**: なし（または検出した不整合を1行で記載）
```

---

## 5. コピペ用：小型LLMエージェント起動プロンプト

人間（User）が小型LLMエージェントにフラグ更新を行わせる際は、以下のプロンプトをそのままコピー＆ペーストして指示してください。

```text
あなたは本プロジェクト（gemini-workspace）の進行フラグ管理専任エージェントです。
`FLAG_MANAGEMENT.md` を読み込み、その手順（STEP 1 〜 STEP 4）と判定ルールに厳密に従って `TODO.md` を最新状態に更新してください。

【厳守事項】
1. コンテキスト節約のため、`FLAG_MANAGEMENT.md` §2 で許可された軽量ファイル（`TODO.md`、`tasks/` および `human_tasks/` 内のファイル一覧と各YAMLの冒頭・末尾、`outputs/*/` および `sim_runs/*/` のファイル一覧と `result.yaml`、`logs/` の最新ファイル末尾）のみを確認してください。
2. `.py` コード本文、`research_policy.md` 全文、PDF、画像ファイルは絶対に読み込まないでください。
3. `TODO.md` の `<!-- TODO-... -->` コメントタグや `[ID:...]` 識別子を壊さずにチェックボックス・状態列・サマリー集計表・ネクストアクション・最終更新日時を更新し、最後に10行以内の更新レポートを出力してください。
```
