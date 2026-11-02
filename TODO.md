# プロジェクト進行管理 TODO リスト（TODO.md）

> **最終更新**: `2026-11-02 23:30 JST` （更新担当: `antigravity`）  
> **運用ルール**: 本ファイルのフラグ更新は小型LLMエージェントが [`FLAG_MANAGEMENT.md`](./FLAG_MANAGEMENT.md) の手順に従って行う。タスク単体の実行状態の一次情報（正）は、ミュー系統が `tasks/{ready,doing,done}/*.yaml` ＋ `outputs/<タスク名>/`、人間計算系統が `human_tasks/{ready,doing,done}/*.yaml` ＋ `sim_runs/<タスク名>/` である（※旧 InGaAsP 1550 nm・ボウタイ前提のタスク `01`〜`11` および `01-human`〜`08-human` はすべて各 `archive/` へ退避済み）。

---

## 0. プロジェクト最終ゴール ＆ GaN 短波長マイクロ発振器 目標数値仕様（約3ヶ月・完全シミュレーション完結）

- **プロジェクト基本前提**: 想定期間は約3ヶ月、**半導体の実機試作は行わず100%数値シミュレーションで完結**する。
- **主対象と設計思想**: **GaN 系短波長マイクロ発振器（基準波長 $\lambda_0 = 440\text{ nm}$、屈折率 $n_{\text{GaN}} = 2.40$）** をターゲットとし、極小 $V_m$（ボウタイギャップ等）を追うのではなく、**「ボウタイを排した均一孔径モアレ／トポロジカル包絡線閉じ込め ＋ ノイズ注入型ロバスト穴位置勾配最適化」** によって適度なモード体積 $V_m$ で波数空間閉じ込めを行い、加工誤差・下地基板接近に対しても $Q$ と $V_m$ が崩れない斬新な発振器構造を数値実証する（詳細は [`research_policy.md`](./research_policy.md) §2.1, §2.2, §5.4）。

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

1. **`G:生成`** (`executor: gemini` / `tasks/` ➔ `outputs/`)：ミュー／Gemini による理論考察・数理設計・計算コード `run.py`・手順書 `RUNBOOK.md` の作成
2. **`A4:検収`** (`assignee: antigravity` / `outputs/` ➔ `sim_runs/` ＋ `human_tasks/ready/`)：Antigravity による成果物検収・必要に応じた `sim_runs/<タスク名>/` への実行コード配備・`human_tasks/ready/` への起票
3. **`H:計算`** (`executor: human` / `human_tasks/` ＋ `sim_runs/`)：人間（User）によるローカル／HP Z840 での計算実行と `results/summary.csv` の取得
4. **`A5:昇格`** (`assignee: antigravity`)：検証済みの知見・数値 `[E2]` の `research_policy.md` への反映・`simulation/` へのコード統合

<!-- TODO-SUMMARY-START -->
| フェーズ | 位置づけ・目標 | 課題数 | `G:生成` 完了 | `A4:検収` 完了 | `H:計算` 完了 | `A5:昇格` (完遂) | フェーズ状態 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **基盤 (Setup)** | 資料ダイジェスト化・GaN目標数値仕様策定・旧タスク退避 | 7 | — | — | — | **7 / 7** | 🟩 **完了 (`research_policy.md` rev3・旧タスクArchive済)** |
| **P0 (構造・手法・戦略の多角的考察)** | GaN新構造の目標適合性監査・ロバスト勾配最適化設計・3ヶ月開発ストーリー構築 | 3 | **3 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | 🟨 **Gタスク3件完了 (`12`〜`14` A-4検収待ち)** |
| **EAT (アンサンブル評価機・FDTD検証・理論オラクル)** | 多角的サロゲート評価機（E1〜E6, v3）構築、3D FDTD 実測接地、および Iteration 14 事前ミュー理論オラクル | 9 | **7 / 9** | **7 / 9** | 1 / 1 | **7 / 9** | 🟨 **新規ミューGタスク2件 (`08`, `09`) 実行待ち** |
| **P1 (GaN基準モデル・初期構造検証)** | P0の考察に基づくGaN ($\lambda_0=440\text{ nm}$) 本命構造と従来構造の初期FDTD/MPB検証 | 3 | **0 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | ⬜ **未起票 (タスク `12`〜`14` 完了後に起票)** |
| **P2 (ロバスト勾配最適化の実装・適用)** | 均一孔径・ノイズ注入型穴位置勾配最適化による $Q_{\text{ideal}}, V_m, Q_0/Q_1, \Gamma_{\text{GaN}}$ 実証 | 3 | **0 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | ⬜ **未着手 (P1 完了後)** |
| **P3 (加工誤差・下地基板ロバスト性実証)** | $\sigma=3\text{–}5\text{ nm}$ モンテカルロ＆下地（`Sac_t` / サファイア）耐性の従来構造比較総括 | 3 | **0 / 3** | 0 / 3 | 0 / 3 | **0 / 3** | ⬜ **未着手 (P2 完了後)** |
<!-- TODO-SUMMARY-END -->

---

## 2. ネクストアクション・キュー（今すぐ誰が何をすべきか）

<!-- TODO-NEXT-ACTIONS-START -->
### 🔄 ミュー (Muse) / 小型LLMエージェントのアクション
- [ ] **[EAT Iteration 14 事前理論オラクル Gタスク2件の実行 (`20261102-08`, `20261102-09`)]** `tasks/ready/` に起票された以下の2件（単一バンドル `.work/muse_bundles/task-08-bundle.md`, `task-09-bundle.md` 生成済み）を実行し、`outputs/<タスク名>/` へ格納する：
  - `tasks/ready/20261102-08-eat-muse-vm-localization-and-disorder-ansatz.yaml`（$V_m \in [1.5, 5.0]$ 局在と多リング外乱ピン止めを両立する新アンザッツの導出と実装）
  - `tasks/ready/20261102-09-eat-muse-evaluator-v3-goodhart-audit.yaml`（サロゲート評価機 `surrogate_v3.py` の非物理的段差・Goodhart 脆弱性の数理監査と v3.1 平滑化仕様策定）
- [x] **[新規Gタスク3件の回収完了]** `tasks/ready/` に起票された GaN 短波長マイクロ発振器向けの多角的考察・設計タスク3件（`20261027-12`〜`14`）について、成果物を `outputs/<タスク名>/` へ格納し `tasks/done/` へ移動完了。
- [x] **[EAT サロゲート評価機群（E1〜E6）および検証ハーネス（E7）の格納完了]** `tasks/done/20261030-01`〜`07` へ格納完了。

### 👤 人間 (User) のアクション
- [x] **[EAT FDTD検証ハーネス実走 (`20261030-07-human`)]** HP Z840 の `pmp` 環境にて 3D FDTD 実測（解像度収束確認、検証プール9件、Q_robust実測）および Antigravity による手順5比較器実行を完了し、`validation_pool.csv` と `weights.json` を取得完了。

### 🤖 Antigravity のアクション
- [x] **[EAT 検証ハーネス A-4 検収・配備完了]** 実行ファイル（`run.py`, `designs_pool.py`, `compare_evaluators.py`, `RUNBOOK.md`）を `sim_runs/20261030-07-eat-fdtd-validation-harness/` へ移動配備し、`human_tasks/ready/20261030-07-human-eat-fdtd-validation-harness.yaml`（`status: prepared`）を起票完了。
- [x] **[EAT 評価機モジュール配備完了]** E1〜E6 の各評価機コードを `eat/evaluators/` へコピー配置し、`compare_evaluators.py` からの動的検出を確認完了。
- [ ] **[A-4 検収・統合]** タスク `12`〜`14` で提案された新構造・ロバスト勾配最適化プロトタイプ・開発ストーリーを検収し、`research_policy.md` への統合と次フェーズ（P1 本番シミュレーション）タスクの起票を行う。
<!-- TODO-NEXT-ACTIONS-END -->

---

## 3. フラグ凡例（小型LLMエージェント・人間共通）

- `[ ]` **未着手 / 未完了**：該当ステップがまだ始まっていない、または前工程待ち
- `[~]` **進行中 (`running` / `draft`)**：現在作業中（`doing/` に存在、または Drive バンドル配布済み）
- `[x]` **完了 (`completed` / `prepared`)**：該当ステップの完了条件を達成済み
- `[!]` **要対応 (`partial` / `error`)**：途中切れ・実行時エラー・検収差し戻し等により修正対応が必要
- `[-]` **対象外 / 中止 (`superseded` / `canceled`)**：別タスクで置き換え済み、または実施不要（`archive/` 退避済み）

---

## 4. フェーズ別・詳細進行チェックリスト

### 【基盤】ワークスペース整備・前処理ダイジェスト・方針転換整理（Antigravity 専任: A-1〜A-5）

<!-- TODO-LIST-SETUP-START -->
- [x] `[ID:S-01]` **研究方針書の改訂（`research_policy.md` rev3）**：GaN 短波長マイクロ発振器（$\lambda_0 = 440\text{ nm}, n = 2.40$）の目標数値セット（§2.2）・物理的根拠（§2.1）・3ヶ月完全シミュレーション計画（§9）の策定完了
- [x] `[ID:S-02]` **運用・タスク管理規約の策定と2系統フォルダ分割**：`WORKFLOW.md`、`TASK_MANAGEMENT.md`、`WORKSPACE_RESTRUCTURE_PROCEDURE.md`（`tasks/`+`outputs/` と `human_tasks/`+`sim_runs/` の分離）の整備
- [x] `[ID:S-03]` **大型資料の構造化ダイジェスト作成（A-1）**：`materials/extracted/` 配下に `REF-01`〜`REF-09`, `SPEC-01`, `SPEC-02`, `research_policy` (rev3), `run_sim_interface` の各 `.summary.md` を作成完了
- [x] `[ID:S-04]` **旧前提タスク（InGaAsP 1550 nm・ボウタイ系 `01`〜`11`）の一括アーカイブ整理（A-5）**：`tasks/archive/`, `human_tasks/archive/`, `outputs/archive/`, `sim_runs/archive/` への退避完了
- [x] `[ID:S-05]` **進行管理 TODO リストと小型LLMフラグ管理手順書の整備**：`TODO.md` および `FLAG_MANAGEMENT.md` の更新
- [x] `[ID:S-06]` **包括的文献データベース構築・裏付け調査（A-2）**：`materials/LITERATURE_DATABASE.md` 新設および `research_policy.md` §10 の更新完了
- [x] `[ID:S-07]` **GaN 短波長発振器の構造監査・ロバスト勾配最適化・開発ストーリー構築タスクの一括起票（A-3）**：`20261027-12`〜`20261027-14`（計3件）の起票完了
<!-- TODO-LIST-SETUP-END -->

---

### 【P0】GaN 短波長マイクロ発振器の構造監査・ロバスト勾配最適化設計・3ヶ月開発ストーリー構築（RQ1, RQ2）
> **フェーズ完了条件**: Gemini（ミュー）による多角的考察タスク3件（`12`〜`14`）が完了し、①GaN ($\lambda_0=440\text{ nm}, n=2.40$) で目標数値を満たす最良の非ボウタイ構造候補と座標生成数式、②ノイズ注入型ロバスト穴位置勾配最適化の理論とプロトタイプコード、③3ヶ月間で全キラーフィギュアを揃える開発ストーリーと検証計画が確定すること。

<!-- TODO-LIST-P0-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P0-1]`** | **P0-① GaN短波長マイクロ発振器（440 nm）に向けた現在構造の目標適合性監査と新構造候補の多角的考案**<br>📄G: `20261027-12-gan-novel-structures-and-goal-audit` | Gemini (`G-1`)<br>理論考察・数式化 | - [x] `G:生成` (`completed`)<br>- [ ] `A4:検収`<br>- [-] `H:計算` (`不要:理論書`)<br>- [ ] `A5:昇格` (`方針反映`) | 🟨 **A4:検収待ち**<br>成果品格納済（`structure_audit_and_candidates.md`, `geometry_formulation_catalog.md`） |
| **`[ID:P0-2]`** | **P0-② GaN均一孔径共振器におけるノイズ注入型ロバスト勾配最適化（穴位置最適化）の数理設計と強化手法の構築**<br>📄G: `20261027-13-gan-robust-gradient-optimization-methodology` | Gemini (`G-1/G-2`)<br>＋ Local Python (`H-1`) | - [x] `G:生成` (`completed`)<br>- [ ] `A4:検収` (`prepared`)<br>- [ ] `H:計算` (`prototype実行`)<br>- [ ] `A5:昇格` (`手法確定`) | 🟨 **A4:検収待ち**<br>成果品格納済（`robust_optimization_theory.md`, `prototype_optimizer.py`） |
| **`[ID:P0-3]`** | **P0-③ GaN短波長マイクロ発振器プロジェクト（3ヶ月・完全シミュレーション完結）の洗練された開発ストーリー・物理仮説・検証実験設計**<br>📄G: `20261027-14-gan-development-story-and-3month-strategy` | Gemini (`G-1`)<br>戦略・実験設計 | - [x] `G:生成` (`completed`)<br>- [ ] `A4:検収`<br>- [-] `H:計算` (`不要:計画書`)<br>- [ ] `A5:昇格` (`計画確定`) | 🟨 **A4:検収待ち**<br>成果品格納済（`development_story_and_killer_figures.md`, `three_month_simulation_masterplan.md`） |
<!-- TODO-LIST-P0-END -->

---

### 【EAT】アンサンブルサロゲート評価機群（E1〜E6）＆ 3D FDTD 検証ハーネス（eat/run-gan-440nm）
> **フェーズ完了条件**: EAT（Evolving Agent Teams）の単一サロゲートへの過適合を防ぐため、異なる物理近似系統の評価機6件（E1〜E6）および FDTD 実測検証ハーネスが構築され、Z840 pmp 環境での検証実測（`validation_pool.csv`）に基づきアンサンブル重み（`weights.json`）が算出されること。

<!-- TODO-LIST-EAT-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:EAT-E1]`** | **E1: 有限差分固有モード系サロゲート評価機の作成**<br>📄G: `20261030-01-eat-evaluator-e1-fdfd` | Python 3<br>標準ライブラリ | - [x] `G:生成` (`completed`)<br>- [x] `A4:配備` (`eat/evaluators/`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | 🟩 **完了**<br>`evaluator_e1_fdfd.py` 配備済（py_compile / selftest OK） |
| **`[ID:EAT-E2]`** | **E2: 結合モード・格子摂動系サロゲート評価機の作成**<br>📄G: `20261030-02-eat-evaluator-e2-coupled-mode` | Python 3<br>標準ライブラリ | - [x] `G:生成` (`completed`)<br>- [x] `A4:配備` (`eat/evaluators/`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | 🟩 **完了**<br>`evaluator_e2_coupled_mode.py` 配備済（py_compile / selftest OK） |
| **`[ID:EAT-E3]`** | **E3: グリーン関数・多重散乱系サロゲート評価機の作成**<br>📄G: `20261030-03-eat-evaluator-e3-perturbation` | Python 3<br>標準ライブラリ | - [x] `G:生成` (`completed`)<br>- [x] `A4:配備` (`eat/evaluators/`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | 🟩 **完了**<br>`evaluator_e3_perturbation.py` 配備済（py_compile / selftest OK） |
| **`[ID:EAT-E4]`** | **E4: ガウシアン・ブラッグ包絡線系サロゲート評価機の作成**<br>📄G: `20261030-04-eat-evaluator-e4-gauss-bragg` | Python 3<br>標準ライブラリ | - [x] `G:生成` (`completed`)<br>- [x] `A4:配備` (`eat/evaluators/`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | 🟩 **完了**<br>`evaluator_e4_gauss_bragg.py` 配備済（py_compile / selftest OK） |
| **`[ID:EAT-E5]`** | **E5: 局所散乱・多重干渉系サロゲート評価機の作成**<br>📄G: `20261030-05-eat-evaluator-e5-multiscattering` | Python 3<br>標準ライブラリ | - [x] `G:生成` (`completed`)<br>- [x] `A4:配備` (`eat/evaluators/`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | 🟩 **完了**<br>`evaluator_e5_multiscattering.py` 配備済（py_compile / selftest OK） |
| **`[ID:EAT-E6]`** | **E6: 物理ガイド回帰・特徴量系サロゲート評価機の作成**<br>📄G: `20261030-06-eat-evaluator-e6-regression` | Python 3<br>標準ライブラリ | - [x] `G:生成` (`completed`)<br>- [x] `A4:配備` (`eat/evaluators/`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | 🟩 **完了**<br>`evaluator_e6_regression.py` 配備済（py_compile / selftest OK） |
| **`[ID:EAT-H]`** | **EAT評価機のFDTD検証ハーネス実走（Z840 pmp 環境）**<br>📄G: `20261030-07-eat-fdtd-validation-harness`<br>👤H: `20261030-07-human-eat-fdtd-validation-harness` | Z840 (`pmp`)<br>3D FDTD / MPB (20コアMPI) | - [x] `G:生成` (`completed`)<br>- [x] `A4:検収` (`prepared`)<br>- [x] `H:計算` (`completed`)<br>- [x] `A5:昇格` | 🟩 **完了**<br>`validation_pool.csv` および `weights.json` 生成完了 |
| **`[ID:EAT-M1]`** | **EAT理論オラクル①：モード体積局在（$V_m\in[1.5,5.0]$）と多リング外乱耐性を両立するGaN均一孔径共振器アンザッツの導出と実装**<br>📄G: `20261102-08-eat-muse-vm-localization-and-disorder-ansatz` | Gemini (`G-1/G-2`)<br>ミュー (Argon Chat) | - [ ] `G:生成` (`ready`)<br>- [ ] `A4:検収` (`Iter 14 投入`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **ミュー実行待ち**<br>`outputs/20261102-08-.../` 空フォルダ＆ `.work/muse_bundles/task-08-bundle.md` 作成済 |
| **`[ID:EAT-M2]`** | **EAT理論オラクル②：サロゲート評価機v3の非物理的段差・Goodhart脆弱性の数理監査と平滑化改修仕様（v3.1）の策定**<br>📄G: `20261102-09-eat-muse-evaluator-v3-goodhart-audit` | Gemini (`G-1/G-2`)<br>ミュー (Argon Chat) | - [ ] `G:生成` (`ready`)<br>- [ ] `A4:検収` (`v3.1 反映判断`)<br>- [-] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **ミュー実行待ち**<br>`outputs/20261102-09-.../` 空フォルダ＆ `.work/muse_bundles/task-09-bundle.md` 作成済 |
<!-- TODO-LIST-EAT-END -->

---

### 【P1】GaN 基準モデル（$V_m\text{–}Q$ トレードオフ）と非ボウタイ本命構造の初期 FDTD/MPB 検証（RQ1, RQ2）
> **フェーズ完了条件**: P0（タスク `12`〜`14`）で選定された構造および実験計画に基づき、GaN ($\lambda_0=440\text{ nm}, n=2.40$) における従来構造ベンチマークと非ボウタイ本命構造の初期 $Q_{\text{ideal}}, V_{m,\text{ideal}}, Q_0/Q_1, \Gamma_{\text{GaN}}$ が 3D FDTD / MPB で確認されること。

<!-- TODO-LIST-P1-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P1-1]`** | **P1-① GaN ($n=2.40$) vs 高屈折率 ($n=3.40$) における $V_m\text{–}Q$ トレードオフと従来型 GaN 共振器（L3・荒れディスク）基準計算**<br>📄 *（未起票：タスク `12`〜`14` 完了後に起票）* | Z840 (`pmp`)<br>MPB / 3D FDTD | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P0-1]`〜`[ID:P0-3]` 完了後に起票 |
| **`[ID:P1-2]`** | **P1-② GaN 2次元非ボウタイ均一孔径モアレ／トポロジカル共振器の初期ジオメトリ実装と 3D FDTD 検証**<br>📄 *（未起票：タスク `12` 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD (MPI) | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P0-1]` 完了後に起票 |
| **`[ID:P1-3]`** | **P1-③ GaN 1次元断熱アポダイズナノビーム／ハイブリッド共振器の初期ジオメトリ実装と 3D FDTD 検証**<br>📄 *（未起票：タスク `12` 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD (MPI) | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未起票**<br>`[ID:P0-1]` 完了後に起票 |
<!-- TODO-LIST-P1-END -->

---

### 【P2】ノイズ注入型ロバスト勾配最適化（穴位置最適化）の適用と 3D FDTD 実証（RQ2）
> **フェーズ完了条件**: タスク `13` で構築したロバスト勾配最適化手法を GaN 本命構造に適用し、均一孔径（$2r \ge 60\text{ nm}$）・最小壁厚（$w \ge 40\text{ nm}$）を守ったまま、表2.2-1の全理想指標（$Q_{\text{ideal}} = 5\times 10^4\sim 2\times 10^5$, $V_{m,\text{ideal}} = 1.5\sim 5.0\,(\lambda/n)^3$, $Q_0/Q_1 \ge 5$, $\Gamma_{\text{GaN}} \ge 80\%$）を達成すること。

<!-- TODO-LIST-P2-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P2-1]`** | **P2-① 波数空間ライトコーン漏洩 $\eta_{\text{LC}}$ ＆ $\sigma=3\text{ nm}$ ノイズ注入サロゲート勾配最適化による最適孔座標の導出**<br>📄 *（未起票：P1 完了後に起票）* | Local Python / Z840<br>勾配最適化 | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P1 完了後に着手 |
| **`[ID:P2-2]`** | **P2-② 勾配最適化前後における実空間包らか線・波数空間スペクトル・3D FDTD $Q, V_m, Q_0/Q_1, \Gamma_{\text{GaN}}$ の比較実証**<br>📄 *（未起票：P2-① 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD (MPI) | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2-① 完了後に着手 |
| **`[ID:P2-3]`** | **P2-③ 解像度・領域サイズ（$N_{\text{ring}}$）・PML距離の3点収束確認による `[E2]` 昇格検証**<br>📄 *（未起票：P2-② 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD (MPI) | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2-② 完了後に着手 |
<!-- TODO-LIST-P2-END -->

---

### 【P3】加工誤差（$\sigma = 3\text{–}5\text{ nm}$）および下地基板距離（`Sac_t` / サファイア）に対するロバスト性総合実証（長期・最終ゴール）
> **フェーズ完了条件**: 最適化された GaN 本命構造について、①加工誤差（$\sigma = 3.0\text{ / }5.0\text{ nm}$）下でのロバスト $Q$（$Q_{\text{robust}} \ge 1.5\times 10^4$）と $V_m$ 安定性（$|\Delta V_m|/V_{m,\text{ideal}} \le 20\%$）、および ②下地基板条件（エアブリッジ犠牲層 `Sac_t` $= 300\text{〜}500\text{ nm}$、サファイア/$\text{SiO}_2$ 下地）に対する優位性が、従来型 GaN 共振器（L3欠陥PhC・荒れマイクロディスク）との横並び比較で `[E2]` 実証されること。

<!-- TODO-LIST-P3-START -->
| ID | 課題名・対象タスクID | 計算環境 | 4段階パイプライン進行状況 | 現在の状態・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **`[ID:P3-1]`** | **P3-① 加工誤差（孔位置・孔径ゆらぎ $\sigma = 3.0\text{ / }5.0\text{ nm}$）に対する $Q_{\text{robust}}$ およびモード体積安定性 $|\Delta V_m|/V_{m,\text{ideal}}$ のモンテカルロ検証**<br>📄 *（未起票：P2 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD 統計解析 | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2 完了後に着手 |
| **`[ID:P3-2]`** | **P3-② 下地基板距離（エアブリッジ `Sac_t` $= 300\text{〜}500\text{ nm}$ ＆ サファイア/$\text{SiO}_2$ 下地）に対する $Q, V_m$ 維持特性の評価**<br>📄 *（未起票：P2 完了後に起票）* | Z840 (`pmp`)<br>3D FDTD | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P2 完了後に着手 |
| **`[ID:P3-3]`** | **P3-③ 従来型 GaN 共振器（L3欠陥PhC・荒れマイクロディスク・ボウタイPhC）との全指標横並び比較ベンチマークとキラーフィギュア完成**<br>📄 *（未起票：P3-①〜② 完了後に起票）* | Local Python / Z840<br>統合解析 (`G-4`) | - [ ] `G:生成`<br>- [ ] `A4:検収`<br>- [ ] `H:計算`<br>- [ ] `A5:昇格` | ⬜ **未着手**<br>P3-①〜② 完了後に着手 |
<!-- TODO-LIST-P3-END -->
