# タスク振り分け・起票・ファイル管理規約（TASK_MANAGEMENT.md）

> [!IMPORTANT]
> **対象読者**: 本ドキュメントは **Antigravity** および **人間 (User)** がタスクの振り分け・起票・検収・フォールバック実行・ファイル整理を行うための詳細規約です。
> **ミュー（`executor: gemini`）は実行時に本ファイルを読み込む必要はありません**（ミューの実行規約は軽量の `WORKFLOW.md` に定義されています）。

---

## 1. タスクの振り分け基準（3者の詳細ロールと意思決定）

本プロジェクトでは、**「論文・大型資料の要約・前処理は Antigravity が直接行い、それ以外の理論導出・コード生成・手順書作成・解析・デバッグは可能な限りミュー（`executor: gemini`）に任せる」** 方針を徹底する。
また、ミューと人間の作業対象が混在しないよう、**フォルダを2系統に完全分割**して管理する：
- **ミュー（`executor: gemini`）系統**: `tasks/{ready,doing,done,archive}/`（タスク定義）＋ `outputs/<タスク名>/`（生成完了マニフェスト `result.yaml` および理論・解析ドキュメント `theory_derivation.md` 等）
- **人間（`executor: human`）系統**: `human_tasks/{ready,doing,done,archive}/`（計算タスク定義）＋ `sim_runs/<タスク名>/`（実行コード `run.py`・補助 `.py`・手順書 `RUNBOOK.md`・計算結果 `results/summary.csv`・実行記録 `result.yaml`）

### 1.1 なぜ「論文・大型資料の要約」をミューから外し Antigravity 専任にするのか
- 学術論文（`.pdf`）はバイナリであり、抽出テキストや大型仕様書（`research_policy.md` 42 KB、`run_sim.py` 32 KB 等）はミューの入力上限（30,000字）に迫るか超過する。
- ミューに要約させるためにテキスト分割・タスク起票・回収を行うよりも、ローカル環境に直結した **Antigravity が直接 PDF・大型ファイルを読解し、3,000〜5,000 字の構造化ダイジェスト（`materials/extracted/*.summary.md`）を生成する** 方が、ミューの使用量枠を「本来の研究タスク（理論導出・コード生成）」に 100% 集中投下できるためである。

### 1.2 タスク振り分けマトリクス（全体一覧）

```mermaid
flowchart TD
    Start["新しい研究作業・課題の発生"] --> Q1{"本番プログラム実行・\nFDTD/MPB 数値計算か？"}
    Q1 -- "Yes" --> Q1_sub{"sim_runs/ に run.py と RUNBOOK.md は\n配備・検収済みか？"}
    Q1_sub -- "Yes (status: prepared)" --> H["【人間 (User)】\nhuman_tasks/ready/ ➔ doing/\nsim_runs/<タスク名>/run.py を実行"]
    Q1_sub -- "No (未作成)" --> M_prep["【ミュー (Muse)】\ntasks/ready/ (executor: gemini)\nrun.py + RUNBOOK.md を生成"]
    M_prep --> A_check["【Antigravity (A-4)】\nコード検収・sim_runs/ へ移動配備\nhuman_tasks/ready/ に prepared 起票"]
    A_check --> H

    Q1 -- "No (テキスト・調査・設計・コード作成)" --> Q2{"PDF読解・25KB超の要約・\nWeb文献検索・正本統合か？"}
    Q2 -- "Yes" --> A_only["【Antigravity 専任】\nA-1: 論文/大型資料ダイジェスト作成\nA-2: DOI/Web文献裏付け\nA-3: タスク分割・YAML起票\nA-5: research_policy / simulation 昇格"]
    Q2 -- "No (理論・コード・解析・デバッグ)" --> Q3{"ミューが稼働可能か？\n(停止・緊急ブロッカーでないか)"}
    Q3 -- "Yes (通常時)" --> M_main["【ミュー (Muse) 主力担当】\ntasks/ready/ (executor: gemini: G-1〜G-5)"]
    Q3 -- "No (ミュー停止・緊急時)" --> A_fb["【Antigravity フォールバック実行】\nassignee: antigravity で代行"]
```

---

### 1.3 各主体の担当タスク詳細カタログ

#### 【A】Antigravity 専任タスク（前処理・オーケストレーション・検収・昇格）

| 分類ID | タスク内容 | 具体的な作業と成果物 |
| :--- | :--- | :--- |
| **A-1**<br>**論文・大型資料の抽出と要約** | PDF・長大文書のダイジェスト化<br>*(※ミューには振らない)* | ・`materials/` の論文 PDF や 25 KB 超の文書を読み込み、主要数式・パラメータ・境界条件・ベンチマーク数値を **3,000〜5,000 字（約 5〜8 KB）** に凝縮した `materials/extracted/<資料名>.summary.md` を作成する。<br>・既存大型コード（`run_sim.py` 等）から、ミューが拡張に必要な関数シグネチャ・単位系のみを抜粋する。 |
| **A-2**<br>**文献・書誌のWeb裏付け** | DOI・arXiv・原典情報の検証<br>*(※ミューはWeb検索禁止)* | ・仕様書内の未確認文献や関連研究を Web 検索で裏付け、`research_policy.md` §10 の目録を更新する。 |
| **A-3**<br>**タスク設計・YAML起票** | ミュー用・人間用タスクの作成 | ・ロードマップ（P0〜P3）の課題を G-1〜G-5 の粒度（入力 30,000 字以内・出力 10,000 字以内）に分割し、`tasks/ready/YYYYMMDD-連番-title.yaml` を起票する。<br>・**提出用フォルダの事前作成**: 起票と同時に、必ず対応する提出用空フォルダ **`outputs/<タスク名>/`**（`.gitkeep` 付き）を作成する。 |
| **A-4**<br>**`human` パッケージ検収・配備** | 実行前の安全チェックと `sim_runs/` 配備<br>(`status: prepared` 化) | ・ミューが `outputs/<タスク名>/` に生成した `run.py`（および補助 `.py`）と `RUNBOOK.md` を点検（相対パス出力、MPIガード、`.h5` 自動削除、コマンドの整合性）する。<br>・合格した実行コード一式（`run.py`, 補助 `.py`, `RUNBOOK.md`）を **`sim_runs/<タスク名>/`** へ移動（配備）し、`human_tasks/ready/YYYYMMDD-XX-human-title.yaml` を `status: prepared`（`package: sim_runs/<タスク名>/`）として起票・更新する。<br>・**提出用フォルダの事前作成**: 人間タスク起票時に、必ず提出用空フォルダ **`outputs/YYYYMMDD-XX-human-<タイトル>/`**（`.gitkeep` 付き）を作成する。 |
| **A-5**<br>**正本への昇格・新陳代謝** | 確定結果の統合とアーカイブ | ・`outputs/<タスク名>/` に配置された成果品（`summary.csv` 等）の収束確認（`research_policy.md` §7.2）をクリアした数値を `[E2]` として `research_policy.md` に反映する。<br>・**成果品検知時の自動同期**: 資料整理作業（`scripts/sync_task_state.py`）により、`outputs/` 配下の成果品（`.gitkeep` 以外のファイル）を検知してタスクの `status: completed` 化、`done/` 移動、`TODO.md` 更新を自動実行する。<br>・汎用性の高い関数を `simulation/*.py` へマージする。<br>・差し替えタスク（`superseded`）や旧フェーズタスクを `tasks/archive/` および `human_tasks/archive/` へ整理する。 |

---

#### 【G】ミュー (Muse) 主力担当タスク（`executor: gemini`：G-1〜G-5）

論文・大型資料の要約を除く**すべての理論・コード・解析・デバッグ業務**を以下の5パターンとしてミューに割り振る（タスク YAML はすべて `tasks/` 配下で管理）。

（実行経路の注記：2026-10-27〜、G系タスクの実行はユーザーが Web 版 Gemini で行い、ミューが Google Drive 経由で入力バンドルの受け渡しと結果の格納を担う。入出力形式は `WORKFLOW.md` §3「STEP 2 補足」に従う。Antigravity のフォールバック実行（§2）でも同じ形式を使う。）

| パターン | タスク内容（本研究での具体例） | ミューへの入力 (`input.files`) | ミューの出力 (`output.files`) | 後続フロー（A-4 検収・配備 ➔ H 実行） |
| :--- | :--- | :--- | :--- | :--- |
| **G-1**<br>**理論導出＋計算コード生成** | ・案1/案2の多モードレート方程式と閾値・SMSR導出<br>・小信号変調応答 $H(\omega)$ とK因子限界の導出（115 GHz問題の再設定）<br>・発光線幅を考慮した実効 Purcell 係数・$\beta$ の定式化<br>・ボウタイくさび角と誘電率比に対する特異性指数 $l$ の固有値式導出 | ・該当章の抜粋または `*.summary.md`<br>・対象仕様書 YAML（1本） | ・`theory_derivation.md`<br>・`run.py`<br>・`RUNBOOK.md` | `theory_derivation.md` と `result.yaml` は `outputs/<タスク名>/` に保管。`run.py` と `RUNBOOK.md` は A-4 で `sim_runs/<タスク名>/` へ移動し、人間が `human_tasks/` にて実行して `[E2]` 数値を確定 |
| **G-2**<br>**構造生成・前処理コード作成** | ・案1（均一孔径 $R_0=95\text{ nm}$・ディラック渦変位・最小壁厚 $45\text{ nm}$）の孔座標生成スクリプト<br>・ALD $\text{TiO}_2$ 共形被覆層を含むボウタイ形状生成関数（`my_geometry.py` 拡張プラグイン）<br>・`gdstk` による GDSII マスク生成スクリプト | ・対象仕様書 YAML または `simulation/my_geometry.py`（単独指定） | ・`run.py`（および補助 `.py`）<br>・`RUNBOOK.md` | A-4 で `sim_runs/<タスク名>/` へ移動配備し、人間が実行して座標 CSV・確認プロットを生成（検証後 `simulation/` へ昇格） |
| **G-3**<br>**Meep / MPB ドライバ作成** | ・P0: ボウタイ近傍の局所高解像度（`res=80〜250`, `eps_averaging=True`）収束テスト用スクリプト<br>・P0: REF-01 条件（$t=200\text{ nm}, \theta=3.89^\circ$）再現ドライバ<br>・P1: MPB モアレ導波路バンド分散・群屈折率 $n_g$ 計算スクリプト<br>・P2: 1D モアレナノビーム（案2）FDTD 計算スクリプト | ・`simulation/README.md` (5KB)<br>・連携する `simulation/*.py` モジュール（1本）またはインターフェース抜粋 | ・`run.py`<br>・`RUNBOOK.md` | A-4 で `sim_runs/<タスク名>/` へ移動配備し、人間が Z840（`pmp` 環境）で MPI 実行 |
| **G-4**<br>**結果CSVの解析・可視化コード作成** | ・Harminv 出力やスイープ結果 `summary.csv` から $f, Q, V_m$ の解像度収束グラフ・統計表を出力するスクリプト<br>・計算結果の物理的考察ドラフト作成 | ・`sim_runs/<前タスク>/results/summary.csv`<br>・`sim_runs/<前タスク>/result.yaml` | ・`plot_results.py`<br>・`analysis_draft.md` | `analysis_draft.md` は `outputs/` に保管、`plot_results.py` は `sim_runs/` で人間が実行し、Antigravity が `research_policy.md` へ反映 |
| **G-5**<br>**エラー診断・デバッグパッチ作成** | ・`human` タスク実行時に発生した Python / Meep エラーの原因特定と修正版コードの作成 | ・`sim_runs/<タスク>/run.py`<br>・`sim_runs/<タスク>/error_excerpt.log` (5KB以内) | ・`run_fixed.py`<br>・`fix_notes.md` | Antigravity が `sim_runs/<タスク>/run.py` を差し替え、人間が `human` タスクを再実行 |

---

#### 【H】人間 (User) 専任タスク（`executor: human`：H-1〜H-2）

人間が行うシミュレーション・数値計算タスクはすべて **`human_tasks/{ready,doing,done,archive}/`** で管理し、実行コードと計算結果は **`sim_runs/<タスク名>/`** に集約する。

| 分類ID | タスク内容 | 具体的な作業と成果物 |
| :--- | :--- | :--- |
| **H-1**<br>**スタンドアロン計算の実行** | 軽量スクリプトのローカル実行 | ・`human_tasks/ready/` 内の `status: prepared` タスクを着手（`human_tasks/doing/` へ移動）し、`sim_runs/<タスク名>/RUNBOOK.md` に従ってレート方程式、座標生成、MPB/2D Meep、プロット生成スクリプト（`sim_runs/<タスク名>/run.py`）を実行する。 |
| **H-2**<br>**Z840 並列FDTD計算の実行** | HP Z840（`pmp` 環境・20コアMPI）での本番計算 | ・`mpirun -np 20 python sim_runs/<タスク名>/run.py` 等を実行し、簡易チェック基準を確認する。<br>・一時大型ファイル（3D `.h5` 等）の削除を確認し、`sim_runs/<タスク名>/results/summary.csv`、主要 `.png`、`sim_runs/<タスク名>/result.yaml` をコミットしてタスクを `human_tasks/done/` へ移動する。 |

---

## 2. ミュー停止時の Antigravity フォールバック（代行実行）規約

ミュー（Gemini Web 自動ラン／対話ラン）が何らかの理由で稼働できない場合、研究パイプラインの停止を防ぐため、**Antigravity が `executor: gemini` タスクのバックアップ実行者として動作する**。

### 2.1 フォールバック発動条件（いずれか1つに該当するとき）
1. **ミューの停止・障害**: Gemini サインインセッション切れ、使用量上限（クォータ枯渇）、GitHub 書き込み承認待ち等でミューが停止したとき。
2. **実行中タスクの放置（タイムアウト）**: タスクが `tasks/doing/` に移動されたまま **24時間以上** 完了しないとき。
3. **クリティカルパスのブロッカー解消**: 人間（User）が計算機（Z840等）を使えるタイミングであり、直ちに `human` タスクを実行したいにもかかわらず、前提となる `executor: gemini` タスク（`run.py` 生成や G-5 エラー修正）が `tasks/ready/` に残っているとき。
4. **ユーザーの明示指示**: ユーザーが Antigravity に「このタスク（または `ready` のタスク）をミューの代わりに実行して」と指示したとき。

### 2.2 Antigravity による代行・引き継ぎ手順
1. **ステータスの更新**:
   - **`tasks/ready/` から着手する場合**: 対象 YAML を `tasks/doing/` に移動し、`status: running`、`assignee: antigravity`、`started_at` を記入する。
   - **`tasks/doing/` で停止中のタスクを引き継ぐ場合**: 対象 YAML の `assignee` を `antigravity` に更新し、`notes` に `YYYY-MM-DD HH:MM ミュー停止/タイムアウトのため Antigravity が引き継ぎ` と追記する。
2. **成果物の生成とワンストップ検収・配備**:
   - `WORKFLOW.md` §3 の基準に従い、`outputs/<タスク名>/result.yaml`（および `theory_derivation.md` 等）を生成する。
   - **特例（ワンストップ `prepared` 化）**: 代行したタスクが後続 `human` タスクの準備（`run.py` + `RUNBOOK.md` 生成）である場合、Antigravity はそのまま A-4 検収も同時に完了させ、実行ファイル（`run.py`, 補助 `.py`, `RUNBOOK.md`）を `sim_runs/<タスク名>/` に配備し、対応する `human_tasks/ready/<タスク名>.yaml` を直ちに `status: prepared` として起票・更新してよい。
3. **完了記録**:
   - タスク YAML を `tasks/done/` へ移動（`status: completed`, `completed_at`, `outputs` を記入）し、`logs/YYYY-MM-DD.md` に代行実行の旨を記録する。

---

## 3. タスク起票とプロンプト設計基準（Antigravity 用）

Antigravity が `tasks/ready/` に `executor: gemini` タスク（雛形: `tasks/template.yaml`）を起票する際は、ミューが `WORKFLOW.md` と対象 YAML だけで迷わず完走できるよう、以下を徹底する。

### 3.1 `input.prompt` に必ず含める4要素
1. **背景と目的**: `research_policy.md` の対応章・RQ・ロードマップ段階（P0〜P3）と、何を導出・実装するか。
2. **具体的な出力ファイル仕様**: `output.files` ごとの中身、関数名・引数・変数名・単位系（例：「Meep 単位系 $1\ \mu\text{m}$、波長 $1.55\ \mu\text{m}$、結果は `results/summary.csv` に保存」）。
3. **厳守事項の明記**:
   - 「コードは省略（`# ...` 等）せず全文を書くこと」
   - 「チャット内で算出した数値には `[E3:未検算]` を付けること」
   - 「1ファイル 10,000 字（Python 約 250〜300 行）以内に収めること」
4. **出力フォーマット**: 複数ファイルを出力する場合は、ファイル名を明示したコードブロックで区切るよう指定する。

### 3.2 ミューに入力するテキストファイルのサイズ制限（S / M / L 区分）
`input.prompt` と `input.files` の合計は **30,000 字（約 30〜40 KB）以内** とする。

| 区分 | 容量目安 | リポジトリ内の該当ファイル例 | 起票時の `input.files` 指定ルール |
| :--- | :--- | :--- | :--- |
| **S（小型）** | **〜10 KB**<br>(〜5,000字) | `simulation/README.md` (5KB), `tasks/*.yaml`, `*.summary.md`, `summary.csv`, `error_excerpt.log` | 1タスクで**複数ファイルを同時指定可**。 |
| **M（中型）** | **10〜25 KB**<br>(5,000〜15,000字) | `my_analysis.py` (10KB), `my_calculation_setup.py` (14KB), `my_mp_setup.py` (18KB), `SPEC-02` (21KB), `my_geometry.py` (23KB) | **1タスクにつき原則1ファイルまで**（併用は S サイズのみ）。全文再出力は 10,000 字上限を超えるため、差分関数や独立スクリプトとして出力させる。 |
| **L（大型）** | **25 KB 超**<br>(15,000字超) | `SPEC-01` (26KB), `run_sim.py` (32KB), `research_policy.md` (42KB), 論文全文テキスト、長大ログ | **そのまま `input.files` に指定することは禁止**。Antigravity が事前に A-1 で作成した構造化ダイジェスト（`*.summary.md`）や抜粋ファイルを指定する。 |

> [!TIP]
> **`pmp.md`（17 KB）の扱い**: 30行目以降は `conda list` のパッケージ一覧であるため、ミューの `input.files` には指定せず、必要な環境情報（Python 3.10, PyMeep 1.24.0, MPB 1.11.1, 20コア MPI）は `input.prompt` または `simulation/README.md`（5 KB）で渡す。

---

## 4. `human` タスクの運用・検収・配備フロー

雛形は `human_tasks/template-human.yaml`、手順書雛形は `tasks/runbook-template.md`（エラー時・中断時の具体的な手順は `runbook-template.md` に一元化している）。

状態管理の原則（`status` の正はタスク YAML のみ、フォルダとの対応、`result.yaml` に `status` を書かない）は `WORKFLOW.md` §1 の「フォルダ分割と状態管理の原則」に一元化する。本書の各フローもそれに従う。

| ステップ | `status` | タスクYAML配置先 | 実行コード配置先 | 担当 | 実施内容 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 生成 (G)** | `completed` (G側) | `tasks/done/` | `outputs/<タスク名>/` (初期出力) | ミュー (G-1〜G-3) | ミューが `run.py`, `RUNBOOK.md`（および `theory_derivation.md`）を生成し `outputs/<タスク名>/` に格納。 |
| **2. 検収・配備 (A-4)** | `prepared` | `human_tasks/ready/` | `sim_runs/<タスク名>/` | **Antigravity (A-4)** / 整理エージェント | Pre-flight チェックを実施。合格した `run.py`（＋補助 `.py`）と `RUNBOOK.md` を **`sim_runs/<タスク名>/`** へ移動し、`human_tasks/ready/YYYYMMDD-XX-human-*.yaml` を `status: prepared`（`package: sim_runs/<タスク名>/`）で起票。 |
| **3. 計算実行 (H)** | `running` | `human_tasks/doing/` | `sim_runs/<タスク名>/` | **User (H-1/H-2)** | `status: prepared` のタスクを着手（`human_tasks/doing/` へ移動）。`sim_runs/<タスク名>/RUNBOOK.md` の手順で実行し、結果を `sim_runs/<タスク名>/results/` に出力。エラー時は `sim_runs/<タスク名>/error_excerpt.log` を切り出して G-5 タスクへ回す。 |
| **4. 成果品提出 (H)** | `running` | `human_tasks/doing/` | `outputs/<タスク名>/` | **User** | 計算完了後、成果品（`summary.csv`, 主要 `.png` 等）を提出用フォルダ **`outputs/<タスク名>/`** に配置（コピー）する。 |
| **5. 返却・昇格 (A-5)** | `completed` | `human_tasks/done/` | `outputs/<タスク名>/` | **Antigravity (A-5)** / 資料整理 | 資料整理エージェント（または `scripts/sync_task_state.py`）が `outputs/<タスク名>/` 内の成果品を検知し、タスクの `status: completed` 化、`human_tasks/done/` への移動、`TODO.md` の完了フラグ同期を自動実行。Antigravity が収束確認済みの数値を `[E2]` として `research_policy.md` へ昇格反映する。 |

### Pre-flight / Post-flight チェックリスト（Antigravity 検収用）
- **Pre-flight（`sim_runs/<タスク名>/` への移動配備と `status: prepared` 化の前）**:
  - [ ] **`scripts/preflight_check.py` による自動監査**: 構文チェック（`py_compile`）に加え、AST 監査で PyMeep / MPB の API ハルシネーション（`m.error` ➔ 正しくは `m.err`、`sim.last_source_time()` ➔ 正しくは `(2.0 * cutoff / df) + tmax`、`mp.Harminv` の `mp.after_sources` ラップ漏れ、`get_array` 複数成分演算時の shape スライス揃え漏れ）がないことを確認したか（`materials/extracted/run_sim_interface.summary.md` §4 参照）。
  - [ ] `run.py` は `RESULTS_DIR = Path(__file__).resolve().parent / "results"` 相対パス出力、`plt.savefig()` 保存、`results/summary.csv` 出力を備えているか。
  - [ ] MPI 実行コードの場合、`mp.am_master()` ガードが入っているか。
  - [ ] 3D `.h5` 等の巨大ダンプをスクリプト内で 2D 断面・統計量に縮約し、終了前に自動削除する処理が入っているか。
  - [ ] 実行コード（`run.py`, 補助 `.py`, `RUNBOOK.md`）が `outputs/<タスク名>/` から `sim_runs/<タスク名>/` へ移動され、`RUNBOOK.md` 内のコマンドパスが `sim_runs/<タスク名>/` になっているか。
  - [ ] 提出先となる空フォルダ **`outputs/<タスク名>/`**（`.gitkeep` 入り）が作成されているか。
- **Post-flight（`outputs/<タスク名>/` に成果品が配置された後）**:
  - [ ] 資料整理スクリプトまたはエージェントにより、タスクが `human_tasks/done/` に移動され `status: completed`、`TODO.md` が同期されたか。
  - [ ] `outputs/<タスク名>/` に `.gitignore` 対象の巨大ファイル（`.h5`, `*checkpoint*` 等）が誤混入していないか。
  - [ ] 過去タスクの再計算だった場合、旧タスクの YAML に `status: superseded` と `superseded_by: human_tasks/done/<新タスク>.yaml` を記録したか（`result.yaml` には `superseded_by` のみ。`status` は書かない）。
  - [ ] 収束確認（`research_policy.md` §7.2）を満たした `[E2]` 数値や汎用関数を、`research_policy.md` および `simulation/` へ昇格統合したか。

---

## 5. ストレージ階層（Git Tier 1〜4）とライフサイクル管理

### 5.1 Git・ストレージのファイルサイズ階層（MB・GB 基準）

| 階層 | サイズ目安・対象種別 | Git 追跡 | 運用ルール |
| :--- | :--- | :---: | :--- |
| **Tier 1: 軽量テキスト** | **〜1 MB** (`.yaml`, `.md`, `.py`, `summary.csv`, `error_excerpt.log`) | ✅ **常時コミット** | すべて Git でバージョン管理する。 |
| **Tier 2: 可視化図・PDF** | **1〜10 MB** (主要 `.png`, 論文 `.pdf`) | ⚠️ **厳選コミット** | `sim_runs/<タスク名>/results/*.png` は主要な数枚（1タスク合計 5 MB 以内）に絞る。論文 PDF は `materials/extracted/*.summary.md` と対で管理する。 |
| **Tier 3: 中規模生データ・CAD** | **10〜100 MB** (`raw_*.csv`, `.gds`, `.npz`, `*checkpoint*`) | ❌ **非追跡** (`.gitignore`) | GDSII マスク等は生成スクリプト＋確認用 `.png` のみをコミット。チェックポイントは完了後に削除。 |
| **Tier 4: 超大容量ダンプ** | **100 MB〜数百 GB** (3D `.h5`, `.mp4`) | 🚫 **絶対禁止** (`.gitignore`) | Z840 ローカルストレージでのみ扱い、断面抽出後に自動削除する。ローカル保持時は `sim_runs/<タスク名>/result.yaml` の `local_storage` にパスとサイズを記録する。 |

### 5.2 正本管理（SSOT）と3段階ライフサイクル（Active ➔ Frozen ➔ Archive）
1. **唯一の情報源（SSOT）**:
   - 確定数値（`[E1]`/`[E2]`）・研究方針の正本は `research_policy.md`、日常シミュレーションコードの正本は `simulation/*.py` とする（`my_geometry_v2.py` 等のバージョン名付きファイルの乱立は厳禁）。
2. **完了タスクの不変性（Frozen）**:
   - `tasks/done/` に移動したミュー完了タスクの `outputs/<タスク名>/`（`result.yaml`, `theory_derivation.md` 等）は、実行コードが `sim_runs/<タスク名>/` に移動された時点で完全に不変（Frozen）となり、後から上書き改変しない。
   - `human_tasks/done/` に移動した人間計算完了タスクの `sim_runs/<タスク名>/` も完了後は不変（Frozen）とする。条件変更や再計算は必ず新しい連番タスクとして起票し、旧タスクには `status: superseded` と `superseded_by`（新タスクへのポインタ）を記録する。
3. **定期アーカイブ（Archive）**:
   - フェーズ区切り（P0 完了時など）または月次で、旧フェーズの完了タスク・`superseded` タスク・中止（`status: canceled`）タスクをそれぞれ `tasks/archive/` および `human_tasks/archive/` へ、前月分のログを `logs/archive/` へ移動し、現役ディレクトリの見通しを維持する。
