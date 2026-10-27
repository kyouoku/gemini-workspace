# プロジェクト進行管理 TODO リスト（TODO.md）

> **最終更新**: `2026-10-27 16:40 JST` （更新担当: `antigravity`）  
> **運用ルール**: 本ファイルのフラグ更新は小型LLMエージェントが [`FLAG_MANAGEMENT.md`](./FLAG_MANAGEMENT.md) の手順に従って行う。タスク単体の実行状態の一次情報（正）は、ミュー系統が `tasks/{ready,doing,done}/*.yaml` ＋ `outputs/<タスク名>/`、人間計算系統が `human_tasks/{ready,doing,done}/*.yaml` ＋ `sim_runs/<タスク名>/` である。

---

## 1. 全体進行ダッシュボード（フェーズ別サマリー）

各研究課題は、以下の **4段階パイプライン** をすべて通過することで「課題完了（正本昇格）」となる。

1. **`G:生成`** (`executor: gemini` / `tasks/` ➔ `outputs/`)：ミュー／Gemini による理論導出・計算コード `run.py`・手順書 `RUNBOOK.md` の作成
2. **`A4:検収`** (`assignee: antigravity` / `outputs/` ➔ `sim_runs/` ＋ `human_tasks/ready/`)：Antigravity による Pre-flight コード検収・`sim_runs/<タスク名>/` への実行コード移動配備・`human_tasks/ready/` への `status: prepared` 起票
3. **`H:計算`** (`executor: human` / `human_tasks/` ＋ `sim_runs/`)：人間（User）によるローカル／HP Z840 での `sim_runs/<タスク名>/run.py` 実行と `results/summary.csv` の取得
4. **`A5:昇格`** (`assignee: antigravity`)：収束確認済みの数値 `[E2]` の `research_policy.md` への反映・`simulation/` へのコード統合

<!-- TODO-SUMMARY-START -->
| フェーズ | 位置づけ・目標 | 課題数 | `G:生成` 完了 | `A4:検収` 完了 | `H:計算` 完了 | `A5:昇格` (完遂) | フェーズ状態 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **基盤 (Setup)** | 資料ダイジェスト化・ワークスペース規約整備 | 6 | — | — | — | **5 / 6** | 🟦 **概ね完了 (残り A-2 文献確認)** |
| **P0 (直近・最優先)** | ベースライン共振器の数値的妥当性・収束確保 (RQ1) | 4 | **4 / 4** | **4 / 4** | 0 / 4 | **0 / 4** | 🟦 **H:計算進行中 (2件着手・エラー修正済➔再実行待ち)** |
| **P1 (短期)** | 軽量解析（レート方程式・変調限界）と導波路基礎 (RQ2, RQ3) | 4 | **4 / 4** | **4 / 4** | 0 / 4 | **0 / 4** | 🟩 **A4検収・配備済 ➔ H:計算実行待ち** |
| **P2 (中期)** | 新アーキテクチャ（案1・案2）の要素機構の個別検証 (RQ2) | 5 | **0 / 5** | 0 / 5 | 0 / 5 | **0 / 5** | 🟧 **Gタスク3件起票済 (09〜11 実行待ち)** |
| **P3 (長期)** | 成立要素の統合設計・多目的逆設計・GDSII出力・試作 | 3 | **0 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | ⬜ **未着手 (P0〜P2 完了後)** |
<!-- TODO-SUMMARY-END -->

---

## 2. ネクストアクション・キュー（今すぐ誰が何をすべきか）

<!-- TODO-NEXT-ACTIONS-START -->
### 🔄 ミュー (Muse) / 小型LLMエージェントのアクション（最優先）
- [x] **[フォルダ分割・ファイル移動の実行]** [`WORKSPACE_RESTRUCTURE_PROCEDURE.md`](./WORKSPACE_RESTRUCTURE_PROCEDURE.md) の手順に従い、人間実行タスク YAML（8件＋テンプレート類）を `tasks/` から `human_tasks/` へ移動し、実行コード一式（`run.py`, `ald_geometry.py`, `RUNBOOK.md`）を `outputs/` から `sim_runs/` へ移動して内部パスを更新する。
- [ ] **[Drive 回収]** ユーザーが Drive ルートに `task-09`〜`11` の結果ファイルを置いたら回収・分割・検証し、`outputs/` への格納と `tasks/done/` への移動を行う。
- [ ] **[フラグ同期]** ファイル移動やタスク状態に変化があれば、`FLAG_MANAGEMENT.md` に従って本 `TODO.md` のチェックボックスとサマリー表を更新する。

### 👤 人間 (User) のアクション
- [ ] **[H-1/H-2 計算実行]** フォルダ整理完了後、`human_tasks/ready/20261027-01-human-*.yaml` 〜 `08-human-*.yaml`（全8件 `status: prepared`）および `sim_runs/<タスク名>/RUNBOOK.md` に基づき、ローカル Python（タスク 05, 06）および HP Z840 `pmp` 環境（タスク 01, 02, 03, 04, 07, 08）で `sim_runs/<タスク名>/run.py` を実行し、`results/summary.csv` を取得する。
- [ ] **[Web版 Gemini 実行]** Google Drive ルートにある残り3件の入力バンドル（`task-09`〜`task-11`：P2 要素検証タスク）を Gemini で実行し、出力コードを Drive ルートに配置する。

### 🤖 Antigravity のアクション
- [x] **[A-4 Pre-flight 事前点検＆humanタスク起票完了]** `20261027-01`〜`08` の静的解析・点検完了、および人間タスク YAML 8件の `status: prepared` 起票完了。
- [x] **[2系統フォルダ分割設計・手順書策定完了]** ミュー系統（`tasks/`・`outputs/`）と人間計算系統（`human_tasks/`・`sim_runs/`）の分離規約を全 Markdown に反映し、整理手順書 `WORKSPACE_RESTRUCTURE_PROCEDURE.md` を策定。
- [ ] **[A-2 文献裏付け]** `SPEC-01` / `SPEC-02` 内の未確認文献（2025–2026 arXiv 等）を Web 検索で検証し、`research_policy.md` §10 を更新する。
<!-- TODO-NEXT-ACTIONS-END -->

---

## 3. フラグ凡例（小型LLMエージェント・人間共通）

- `[ ]` **未着手 / 未完了**：該当ステップがまだ始まっていない、または前工程待ち
- `[~]` **進行中 (`running` / `draft`)**：現在作業中（`doing/` に存在、または Drive バンドル配布済み）
- `[x]` **完了 (`completed` / `prepared`)**：該当ステップの完了条件を達成済み
- `[!]` **要対応 (`partial` / `error`)**：途中切れ・実行時エラー・検収差し戻し等により修正対応が必要
- `[-]` **対象外 / 中止 (`superseded` / `canceled`)**：別タスクで置き換え済み、または実施不要

---

## 4. フェーズ別・詳細進行チェックリスト

### 【基盤】ワークスペース整備・前処理ダイジェスト（Antigravity 専任: A-1〜A-3）

<!-- TODO-LIST-SETUP-START -->
- [x] `[ID:S-01]` **研究方針書の改訂（`research_policy.md` rev2）**：エビデンスレベル `[E1]〜[E4]` 導入、仕様書目標値の簡易検算（§5.3）、数値検証方針（§7.2）、ロードマップ（§9）の策定
- [x] `[ID:S-02]` **運用・タスク管理規約の策定と2系統フォルダ分割**：`WORKFLOW.md`、`TASK_MANAGEMENT.md`、`WORKSPACE_RESTRUCTURE_PROCEDURE.md`（`tasks/`+`outputs/` と `human_tasks/`+`sim_runs/` の分離）の整備
- [x] `[ID:S-03]` **大型資料の構造化ダイジェスト作成（A-1）**：`materials/extracted/` 配下に計5本（`REF-01`, `SPEC-01`, `SPEC-02`, `research_policy`, `run_sim_interface` の各 `.summary.md`）を作成完了
- [x] `[ID:S-04]` **P0〜P2 初期タスク YAML 一括起票（A-3）**：`20261027-01`〜`20261027-11`（計11件）の起票完了
- [x] `[ID:S-05]` **進行管理 TODO リストと小型LLMフラグ管理手順書の整備**：`TODO.md` および `FLAG_MANAGEMENT.md` の作成
- [ ] `[ID:S-06]` **仕様書内文献の Web 裏付け調査（A-2）**：`SPEC-01` / `SPEC-02` 記載の未確認文献の DOI・原典確認と `research_policy.md` §10.2 の解消
<!-- TODO-LIST-SETUP-END -->

---

### 【P0】ベースライン（ボウタイ統合2Dツイスト格子共振器）の数値的妥当性確保（RQ1）
> **フェーズ完了条件**: ベースライン共振器の $f, Q$ が収束確認を経て `[E2]` に昇格し、ボウタイギャップの局所電界・モード体積 $V_m$ の定量評価法が確定すること。

<!-- TODO-LIST-P0-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P0-1]`** | **P0-① ボウタイギャップ近傍の局所高解像度電界・$V_m$ 収束テスト**<br>📄G: `20261027-01-p0-bowtie-local-convergence`<br>📄H: `20261027-01-human-p0-bowtie-local-convergence` | Z840 (`pmp`)<br>2D TE / 3D縮小 | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [~] `H:計算` (`doing`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟦 **着手済・G-5修正完了 (再実行待ち)**<br>Meep Harminv Mode.err 参照へ修正済 (`outputs/run.log` 確認) |
| **`[ID:P0-2]`** | **P0-② 2Dツイスト共振器の解像度・$N_{\text{ring}}$・PML距離 3点収束確認**<br>📄G: `20261027-02-p0-cavity-global-convergence`<br>📄H: `20261027-02-human-p0-cavity-global-convergence` | Z840 (`pmp`)<br>3D FDTD (MPI) | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [~] `H:計算` (`doing`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟦 **着手済・G-5修正完了 (再実行待ち)**<br>Meep last_source_time 置換完了 (`outputs/run.log` 確認) |
| **`[ID:P0-3]`** | **P0-③ REF-01（Nature 2024）実験・FEM条件の再現ベンチマーク計算**<br>📄G: `20261027-03-p0-ref01-benchmark-driver`<br>📄H: `20261027-03-human-p0-ref01-benchmark-driver` | Z840 (`pmp`)<br>3D FDTD (MPI) | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟩 **H:計算実行可能 (prepared)**<br>`human_tasks/ready/` ＆ `sim_runs/` 配備完了 |
| **`[ID:P0-4]`** | **P0-④ ALD $\text{TiO}_2$ 共形被覆層ジオメトリ拡張と膜厚スイープ検証**<br>📄G: `20261027-04-p0-ald-tio2-conformal-model`<br>📄H: `20261027-04-human-p0-ald-tio2-conformal-model` | Z840 (`pmp`)<br>2D / 3D FDTD | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟩 **H:計算実行可能 (prepared)**<br>`human_tasks/ready/` ＆ `sim_runs/` 配備完了 |
<!-- TODO-LIST-P0-END -->

---

### 【P1】軽量解析（仕様書目標値の再計算）と光導波路基礎検討（RQ2, RQ3）
> **フェーズ完了条件**: 案1・案2の仕様書における物理的不整合（`research_policy.md` §5.3 の ❌ 項目：閾値 0.11 µW、Purcell 係数、115 GHz 変調帯域）がレート方程式により整合した目標値に改訂され、モアレ導波路のスローライト特性・共振器結合条件の初期設計が完了すること。

<!-- TODO-LIST-P1-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P1-1]`** | **P1-① 案1（SPEC-01）多モードレート方程式・実効Purcell係数・閾値再導出**<br>📄G: `20261027-05-p1-spec01-rate-eq-recalc`<br>📄H: `20261027-05-human-p1-spec01-rate-eq-recalc` | Local Python<br>(H-1 軽量計算) | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟩 **H:計算実行可能 (prepared)**<br>`human_tasks/ready/` ＆ `sim_runs/` 配備完了 |
| **`[ID:P1-2]`** | **P1-② 案2（SPEC-02）小信号変調応答 $H(\omega)$・K因子限界と目標再設定**<br>📄G: `20261027-06-p1-spec02-modulation-kfactor`<br>📄H: `20261027-06-human-p1-spec02-modulation-kfactor` | Local Python<br>(H-1 軽量計算) | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟩 **H:計算実行可能 (prepared)**<br>`human_tasks/ready/` ＆ `sim_runs/` 配備完了 |
| **`[ID:P1-3]`** | **P1-③ MPBによるモアレ超格子導波路のバンド分散・群屈折率 $n_g$・GBP評価**<br>📄G: `20261027-07-p1-mpb-moire-slowlight-bands`<br>📄H: `20261027-07-human-p1-mpb-moire-slowlight-bands` | Z840 (`pmp`)<br>MPB 1.11.1 | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟩 **H:計算実行可能 (prepared)**<br>`human_tasks/ready/` ＆ `sim_runs/` 配備完了 |
| **`[ID:P1-4]`** | **P1-④ モアレ共振器–導波路間の断熱・エバネッセント結合 $Q_c$ と臨界結合評価**<br>📄G: `20261027-08-p1-cavity-waveguide-coupling`<br>📄H: `20261027-08-human-p1-cavity-waveguide-coupling` | Z840 (`pmp`)<br>CMT + 2D Meep | - [x] `G:生成` (`done`)<br>- [x] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟩 **H:計算実行可能 (prepared)**<br>`human_tasks/ready/` ＆ `sim_runs/` 配備完了 |
<!-- TODO-LIST-P1-END -->

---

### 【P2】新アーキテクチャ（案1・案2）の要素機構の単独検証（RQ2）
> **フェーズ完了条件**: 案1（均一孔径座標生成・ディラック渦・Merging-BIC）および案2（埋め込みボウタイのコントラスト別特異性と Anti-Slot 再設計・1Dアポダイズナノビーム）の各要素機構が単独で成立するか数値的に判明すること。

<!-- TODO-LIST-P2-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P2-1]`** | **P2-① 案1（SPEC-01）均一孔径($R_0=95\text{ nm}$)+ディラック渦+最小壁厚45nm座標生成**<br>📄G: `20261027-09-p2-spec01-uniform-hole-coords` | Local Python<br>(H-1 座標/FFT) | - [~] `G:生成` (`ready` / Drive配布済)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟧 **G:生成待ち**<br>`tasks/ready/` に配置（Drive `task-09` 実行待ち） |
| **`[ID:P2-2]`** | **P2-② 案2（SPEC-02）埋め込みボウタイのコントラスト別特異性指数 $l$ と Anti-Slot 再設計**<br>📄G: `20261027-10-p2-spec02-bowtie-singularity-contrast` | Local Python<br>(H-1 固有値/2D) | - [~] `G:生成` (`ready` / Drive配布済)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟧 **G:生成待ち**<br>`tasks/ready/` に配置（Drive `task-10` 実行待ち） |
| **`[ID:P2-3]`** | **P2-③ 案2（SPEC-02）断熱アポダイズ1Dモアレナノビーム 3D FDTD・波数漏れ率 $\eta_{\text{LC}}$ 解析**<br>📄G: `20261027-11-p2-spec02-1d-nanobeam-fdtd` | Z840 (`pmp`)<br>3D FDTD (MPI) | - [~] `G:生成` (`ready` / Drive配布済)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟧 **G:生成待ち**<br>`tasks/ready/` に配置（Drive `task-11` 実行待ち） |
| **`[ID:P2-4]`** | **P2-④ 案1（SPEC-01）均一孔径モアレ共振器のディラック渦モード・Merging-BIC 電磁界検証**<br>📄 *（未起票：`P2-1` の `hole_coordinates.csv` 完了後に起票）* | Z840 (`pmp`)<br>MPB / Meep | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P2-1]` 完了後に A-3 起票予定 |
| **`[ID:P2-5]`** | **P2-⑤ トポロジカル・モアレドメインウォール導波路（§6.2 優先度B）の透過率・曲げ損失評価**<br>📄 *（未起票：P1 導波路タスク完了後に起票）* | Z840 (`pmp`)<br>2D/3D Meep | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P1-3]`, `[ID:P1-4]` 完了後に起票予定 |
<!-- TODO-LIST-P2-END -->

---

### 【P3】成立要素の統合・逆設計・GDSIIマスク出力・試作準備（長期）
> **フェーズ完了条件**: P0〜P2 で検証された要素を統合し、試作（プロセスルール準拠 GDSII）に進める最終設計パラメータが確定すること。

<!-- TODO-LIST-P3-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P3-1]`** | **P3-① 案1/案2 の縮小モデル随伴変数法（Adjoint）座標最適化パイプライン構築**<br>📄 *（未起票：計算資源・ソルバー選定後に起票）* | Z840 / Cloud GPU | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2 完了後に着手 |
| **`[ID:P3-2]`** | **P3-② 案2 横方向 p-i-n 接合・AlN/$\text{SiO}_2$ ボンド構造の熱抵抗・光吸収損失連成評価**<br>📄 *（未起票）* | Python / FEM | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2 完了後に着手 |
| **`[ID:P3-3]`** | **P3-③ 試作用最終 GDSII マスクレイアウト生成と DRC（最小孔径・最小ブリッジ幅）完全検証**<br>📄 *（未起票）* | Local Python (`gdstk`) | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2〜P3-② 完了後に着手 |
<!-- TODO-LIST-P3-END -->
