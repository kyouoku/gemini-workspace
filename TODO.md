# プロジェクト進行管理 TODO リスト（TODO.md）

> **最終更新**: `2026-10-27 21:55 JST` （更新担当: `antigravity`）  
> **運用ルール**: 本ファイルのフラグ更新は小型LLMエージェントが [`FLAG_MANAGEMENT.md`](./FLAG_MANAGEMENT.md) の手順に従って行う。タスク単体の実行状態の一次情報（正）は、ミュー系統が `tasks/{ready,doing,done}/*.yaml` ＋ `outputs/<タスク名>/`、人間計算系統が `human_tasks/{ready,doing,done}/*.yaml` ＋ `sim_runs/<タスク名>/` である。

---

## 0. プロジェクト最終ゴール ＆ GaN 短波長マイクロ発振器 目標数値仕様（約3ヶ月・完全シミュレーション完結）

- **プロジェクト基本前提**: 想定期間は約3ヶ月、**半導体の実機試作は行わず100%数値シミュレーションで完結**する。
- **主対象と設計思想**: **GaN 系短波長マイクロ発振器（基準波長 $\lambda_0 = 440\text{ nm}$、屈折率 $n_{\text{GaN}} = 2.40$）** をターゲットとし、極小 $V_m$（ボウタイギャップ等）を追うのではなく、**「ボウタイを排した均一孔径モアレ／トポロジカル包絡線閉じ込め」によって適度なモード体積 $V_m$ で波数空間閉じ込めを行い、加工誤差・下地基板接近に対しても $Q$ と $V_m$ が崩れない斬新な発振器構造**を数値実証する（詳細は [`research_policy.md`](./research_policy.md) §2.1, §2.2, §5.4）。

| 区分 | 指標・パラメータ | 確定目標数値・検証条件（`research_policy.md` §2.2） |
| :--- | :--- | :--- |
| **パフォーマンス目標** | **① 理想 $Q$ 値 ($Q_{\text{ideal}}$)** | **$5.0 \times 10^4 \sim 2.0 \times 10^5$**（誤差なし・エアブリッジ状態） |
| **パフォーマンス目標** | **② ロバスト $Q$ 値 ($Q_{\text{robust}}$)** | **$\ge 1.5 \times 10^4 \sim 3.0 \times 10^4$**（加工誤差 $\sigma=3\text{ nm}$ / 下地接近時、**$Q$ 維持率 $\ge 30\%$**） |
| **パフォーマンス目標** | **③ 理想モード体積 ($V_{m,\text{ideal}}$)** | **$1.5 \sim 5.0 \, (\lambda / n)^3$**（実空間で約 $0.01 \sim 0.03\ \mu\text{m}^3$、モード直径 $\sim 0.8 \sim 1.5\ \mu\text{m}$） |
| **パフォーマンス目標** | **④ $V_m$ の加工誤差安定性** | **変動率 $\left|\Delta V_m / V_{m,\text{ideal}}\right| \le 20\%$** かつ **重心ズレ $\Delta r_{\text{cm}} \le 0.5 a$**（異常局在・ホットスポット化防止） |
| **パフォーマンス目標** | **⑤ 高次モード抑圧比（単一モード性）** | **$Q_0 / Q_1 \ge 5$** かつ **波長間隔 $\Delta \lambda \ge 3.0\text{ nm}$** |
| **パフォーマンス目標** | **⑥ GaN 誘電体閉じ込め率 ($\Gamma_{\text{GaN}}$)** | **$\Gamma_{\text{GaN}} \ge 80\%$**（側壁荒れ散乱の低減と InGaN 活性層利得重なりの確保） |
| **基本構造・寸法条件** | **波長・屈折率・プロセス制約** | **$\lambda_0 = 440\text{ nm}$** ($f_0 \approx 2.273\ \mu\text{m}^{-1}$)、**$n_{\text{GaN}} = 2.40$**、スラブ厚 **$t = 140\text{〜}160\text{ nm}$**、周期 **$a \approx 160\text{〜}185\text{ nm}$**、外径 **$D_{\text{device}} \le 4.0\text{〜}5.0\ \mu\text{m}$** ($N_{\text{ring}} = 10\text{〜}14$)、最小孔径 $2r_{\min} \ge 60\text{ nm}$、最小壁厚 $w_{\min} \ge 40\text{ nm}$ |
| **外乱テスト条件** | **加工誤差・下地基板条件** | ・**加工誤差**: 孔位置 $\sigma_{\text{pos}}$・孔径 $\sigma_r = \mathbf{3.0\text{ nm}}$（標準）/ $\mathbf{5.0\text{ nm}}$（過酷）<br>・**下地条件**: ①基本：エアブリッジ＋GaN基板（犠牲層厚 `Sac_t` $= 300\text{〜}500\text{ nm}$）、②拡張：低屈折率下地（$\text{SiO}_2$: $n=1.46$ / サファイア: $n=1.78$） |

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
| **基盤 (Setup)** | 資料ダイジェスト化・GaN目標数値仕様策定・規約整備 | 6 | — | — | — | **6 / 6** | 🟩 **完了 (`research_policy.md` rev3・文献DB完備)** |
| **P0 (直近・最優先)** | ベースライン共振器の数値的妥当性・収束確保 (RQ1) | 4 | **4 / 4** | **4 / 4** | 0 / 4 | **0 / 4** | 🟦 **H:計算進行中 (2件着手・エラー修正済➔再実行待ち)** |
| **P1 (短期)** | 軽量解析（レート方程式・変調限界）と導波路基礎 (RQ2, RQ3) | 4 | **4 / 4** | **4 / 4** | 0 / 4 | **0 / 4** | 🟩 **A4検収・配備済 ➔ H:計算実行待ち** |
| **P2 (中期)** | 新構造要素検証と GaN 短波長 ($\lambda_0=440\text{ nm}$) 共振器設計 (RQ2) | 5 | **0 / 5** | 0 / 5 | 0 / 5 | **0 / 5** | 🟧 **Gタスク3件起票済 (09〜11 実行待ち)** |
| **P3 (長期)** | GaN 発振器の最適化と加工誤差・下地基板ロバスト性比較実証 | 3 | **0 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | ⬜ **未着手 (P0〜P2 完了後)** |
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
- [x] `[ID:S-01]` **研究方針書の改訂（`research_policy.md` rev2 ➔ rev3）**：GaN 短波長マイクロ発振器（$\lambda_0 = 440\text{ nm}, n = 2.40$）の目標数値セット（§2.2）・物理的根拠（§2.1）・3ヶ月完全シミュレーション計画（§9）の策定完了
- [x] `[ID:S-02]` **運用・タスク管理規約の策定と2系統フォルダ分割**：`WORKFLOW.md`、`TASK_MANAGEMENT.md`、`WORKSPACE_RESTRUCTURE_PROCEDURE.md`（`tasks/`+`outputs/` と `human_tasks/`+`sim_runs/` の分離）の整備
- [x] `[ID:S-03]` **大型資料の構造化ダイジェスト作成（A-1）**：`materials/extracted/` 配下に `REF-01`〜`REF-09`, `SPEC-01`, `SPEC-02`, `research_policy` (rev3), `run_sim_interface` の各 `.summary.md` を作成完了
- [x] `[ID:S-04]` **P0〜P2 初期タスク YAML 一括起票（A-3）**：`20261027-01`〜`20261027-11`（計11件）の起票完了
- [x] `[ID:S-05]` **進行管理 TODO リストと小型LLMフラグ管理手順書の整備**：`TODO.md` および `FLAG_MANAGEMENT.md` の作成
- [x] `[ID:S-06]` **包括的文献データベース構築・裏付け調査（A-2）**：`materials/LITERATURE_DATABASE.md` 新設および `research_policy.md` §10 の更新完了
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

### 【P2】新アーキテクチャ要素検証と GaN 短波長（$\lambda_0 = 440\text{ nm}, n = 2.40$）共振器設計（RQ2）
> **フェーズ完了条件**: 案1・案2の各要素機構が検証され、GaN 短波長帯（$\lambda_0 = 440\text{ nm}, n = 2.40$）において表2.2-1の理想目標値（$Q_{\text{ideal}} = 5\times 10^4 \sim 2\times 10^5$, $V_{m,\text{ideal}} = 1.5\sim 5.0\,(\lambda/n)^3$, $Q_0/Q_1 \ge 5$, $\Gamma_{\text{GaN}} \ge 80\%$）を満たす非ボウタイ・モアレ／トポロジカル共振器設計が確立すること。

<!-- TODO-LIST-P2-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P2-1]`** | **P2-① 案1（SPEC-01）均一孔径($R_0=95\text{ nm}$)+ディラック渦+最小壁厚45nm座標生成**<br>📄G: `20261027-09-p2-spec01-uniform-hole-coords` | Local Python<br>(H-1 座標/FFT) | - [~] `G:生成` (`ready` / Drive配布済)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟧 **G:生成待ち**<br>`tasks/ready/` に配置（Drive `task-09` 実行待ち） |
| **`[ID:P2-2]`** | **P2-② 案2（SPEC-02）埋め込みボウタイのコントラスト別特異性指数 $l$ と Anti-Slot 再設計**<br>📄G: `20261027-10-p2-spec02-bowtie-singularity-contrast` | Local Python<br>(H-1 固有値/2D) | - [~] `G:生成` (`ready` / Drive配布済)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟧 **G:生成待ち**<br>`tasks/ready/` に配置（Drive `task-10` 実行待ち） |
| **`[ID:P2-3]`** | **P2-③ 案2（SPEC-02）断熱アポダイズ1Dモアレナノビーム 3D FDTD・波数漏れ率 $\eta_{\text{LC}}$ 解析**<br>📄G: `20261027-11-p2-spec02-1d-nanobeam-fdtd` | Z840 (`pmp`)<br>3D FDTD (MPI) | - [~] `G:生成` (`ready` / Drive配布済)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`summary.csv`)<br>- [ ] `A5:昇格` (`[E2]反映`) | 🟧 **G:生成待ち**<br>`tasks/ready/` に配置（Drive `task-11` 実行待ち） |
| **`[ID:P2-4]`** | **P2-④ GaN 短波長（$\lambda_0=440\text{ nm}, n=2.40$）非ボウタイ均一孔径モアレ／トポロジカル共振器の基本設計と $Q_{\text{ideal}}, V_{m,\text{ideal}}, Q_0/Q_1, \Gamma_{\text{GaN}}$ 実証**<br>📄 *（未起票：`P2-1`〜`P2-3` 完了後に起票）* | Z840 (`pmp`)<br>MPB / 3D Meep | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P2-1]` 完了後に A-3 起票予定 |
| **`[ID:P2-5]`** | **P2-⑤ トポロジカル・モアレドメインウォール導波路（§6.2 優先度B）の透過率・曲げ損失評価**<br>📄 *（未起票：P1 導波路タスク完了後に起票）* | Z840 (`pmp`)<br>2D/3D Meep | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P1-3]`, `[ID:P1-4]` 完了後に起票予定 |
<!-- TODO-LIST-P2-END -->

---

### 【P3】GaN 短波長マイクロ発振器の最適化と加工誤差・下地基板ロバスト性比較実証（長期・最終ゴール）
> **フェーズ完了条件**: GaN 本命構造について、①加工誤差（$\sigma = 3.0\text{ / }5.0\text{ nm}$）下でのロバスト $Q$（$Q_{\text{robust}} \ge 1.5\times 10^4$）と $V_m$ 安定性（$|\Delta V_m|/V_{m,\text{ideal}} \le 20\%$）、および ②下地基板条件（エアブリッジ犠牲層 `Sac_t` $= 300\text{〜}500\text{ nm}$、サファイア/$\text{SiO}_2$ 下地）に対する優位性が、従来型 GaN 共振器（L3欠陥PhC・荒れマイクロディスク）との横並び比較で `[E2]` 実証されること。

<!-- TODO-LIST-P3-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P3-1]`** | **P3-① GaN 短波長モアレ／トポロジカル発振器のパラメータ最適化（$Q_{\text{ideal}}, V_m, Q_0/Q_1, \Gamma_{\text{GaN}}$ 同時最大化）**<br>📄 *（未起票：P2 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2 完了後に着手 |
| **`[ID:P3-2]`** | **P3-② 加工誤差（孔位置・孔径ゆらぎ $\sigma = 3\text{〜}5\text{ nm}$）に対する $Q_{\text{robust}}$ およびモード体積安定性 $|\Delta V_m|/V_{m,\text{ideal}}$ のモンテカルロ検証**<br>📄 *（未起票）* | Z840 (`pmp`)<br>3D FDTD 統計解析 | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2 完了後に着手 |
| **`[ID:P3-3]`** | **P3-③ 下地基板距離（エアブリッジ `Sac_t` $= 300\text{〜}500\text{ nm}$ ＆ サファイア/$\text{SiO}_2$ 下地）ロバスト性評価と従来型 GaN 共振器（L3・荒れディスク）との総合比較ベンチマーク**<br>📄 *（未起票）* | Z840 (`pmp`)<br>3D FDTD | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P3-①〜② と連携して完遂 |
<!-- TODO-LIST-P3-END -->
