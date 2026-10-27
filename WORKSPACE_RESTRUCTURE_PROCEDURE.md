# ワークスペース2系統フォルダ分割・実行コード移動手順書（WORKSPACE_RESTRUCTURE_PROCEDURE.md）

> **対象読者**: 本ドキュメントは、**ミュー (Muse)** または **小型LLMエージェント** が、現在 `tasks/` に混在している「ミュー用タスク（`executor: gemini`）」と「人間用シミュレーションタスク（`executor: human`）」を別フォルダへ分割し、あわせて `outputs/` 内の実行するべきコード一式（`run.py`, 補助 `.py`, `RUNBOOK.md`）を実行専用フォルダ `sim_runs/` へ移動・整備するための**完全作業マニュアル**である。

---

## 1. フォルダ分割・ファイル再配置の全体設計（Before / After）

### 1.1 なぜ分割するのか
1. **タスクキューの分離**: `tasks/ready/` にミュー用タスクと人間用タスクが混在していると、ミューの自動スキャン時に不要なコンテキストを消費し、人間にとっても「今すぐ計算できるタスク」が判別しにくい。
2. **成果物（Frozen）と実行環境（Active）の分離**: `outputs/<タスク名>/` にミューの生成記録（`result.yaml`, `theory_derivation.md`）と人間がこれから実行・出力するコード（`run.py`, `RUNBOOK.md`, `results/summary.csv`）が同居していると、`outputs/` の不変性（Frozen 原則）が崩れ、ミューの `result.yaml` と人間の `result.yaml` が競合する。
3. **相対パス・ディレクトリ階層の完全互換性維持**: `outputs/<タスク名>/run.py` と同じ階層深さ（リポジトリルート直下から2階層目）の **`sim_runs/<タスク名>/run.py`** に移動することで、`RESULTS_DIR = Path(__file__).resolve().parent / "results"` および `REPO_ROOT = SCRIPT_DIR.parents[1]`（`simulation/` 参照用）が**Python コードを1行も書き換えることなくそのまま動作**する。

---

### 1.2 分割後の2系統ディレクトリ構成図

```mermaid
flowchart LR
    subgraph MuseDomain["【系統1】ミュー (executor: gemini) 専用領域"]
        direction TB
        T["tasks/\n├── ready/ (09〜11)\n├── doing/\n├── done/ (01〜08)\n├── archive/\n├── template.yaml\n└── runbook-template.md"]
        O["outputs/<タスク名>/\n├── result.yaml (生成台帳・Frozen)\n└── theory_derivation.md (理論書)"]
        T -->|G:生成完了| O
    end

    subgraph HumanDomain["【系統2】人間 (executor: human) 計算専用領域"]
        direction TB
        HT["human_tasks/\n├── ready/ (01-human〜08-human)\n├── doing/\n├── done/\n├── archive/\n├── template-human.yaml\n└── PREPARE_HUMAN_TASKS_PROCEDURE.md"]
        SR["sim_runs/<タスク名>/\n├── run.py (実行スクリプト)\n├── ald_geometry.py (04のみ)\n├── RUNBOOK.md (実行手順書)\n├── results/ (summary.csv, *.png)\n└── result.yaml (人間計算台帳)"]
        HT -->|H:計算実行| SR
    end

    O ==>|A-4 検収・移動配備\n(run.py, *.py, RUNBOOK.md)| SR
```

---

### 1.3 ファイル配置の振り分け一覧表（何をどこに残し、何をどこへ移すか）

| 対象種別 | 移動前（現状のパス） | 移動後（新しいパス） | 操作区分 |
| :--- | :--- | :--- | :--- |
| **ミュー完了タスク (8件)** | `tasks/done/20261027-01-*.yaml` 〜 `08-*.yaml` | **`tasks/done/20261027-01-*.yaml` 〜 `08-*.yaml`** | 🔒 **移動しない（現状維持）** |
| **ミュー未着手タスク (3件)** | `tasks/ready/20261027-09-*.yaml` 〜 `11-*.yaml` | **`tasks/ready/20261027-09-*.yaml` 〜 `11-*.yaml`** | 🔒 **移動しない（現状維持）** |
| **ミュー用タスク雛形** | `tasks/template.yaml`, `tasks/template.md` | **`tasks/template.yaml`, `tasks/template.md`** | 🔒 **移動しない（現状維持）** |
| **手順書雛形** | `tasks/runbook-template.md` | **`tasks/runbook-template.md`** ＋ **`human_tasks/runbook-template.md`** | 📄 **`tasks/` に残しつつ `human_tasks/` にもコピー**（※`09〜11` の `input.files` 互換性維持のため） |
| **人間用タスク雛形・手順書** | `tasks/template-human.yaml`<br>`tasks/PREPARE_HUMAN_TASKS_PROCEDURE.md` | **`human_tasks/template-human.yaml`**<br>**`human_tasks/PREPARE_HUMAN_TASKS_PROCEDURE.md`** | 🚚 **`human_tasks/` へ移動** |
| **人間実行タスク YAML (8件)** | `tasks/ready/20261027-01-human-*.yaml` 〜 `08-human-*.yaml` | **`human_tasks/ready/20261027-01-human-*.yaml` 〜 `08-human-*.yaml`** | 🚚 **`human_tasks/ready/` へ移動＋内部パス更新** |
| **ミュー生成マニフェスト (8件)** | `outputs/20261027-01-.../result.yaml` 〜 `08-.../result.yaml` | **`outputs/20261027-01-.../result.yaml` 〜 `08-.../result.yaml`** | 🔒 **`outputs/` に残す＋`summary` の配備先表記のみ更新** |
| **ミュー理論導出書 (2件)** | `outputs/20261027-05-.../theory_derivation.md`<br>`outputs/20261027-06-.../theory_derivation.md` | **`outputs/20261027-05-.../theory_derivation.md`**<br>**`outputs/20261027-06-.../theory_derivation.md`** | 🔒 **`outputs/` に残す（現状維持）** |
| **実行すべきコード (9件)** | `outputs/20261027-01-.../run.py` 〜 `08-.../run.py` (8件)<br>`outputs/20261027-04-.../ald_geometry.py` (1件) | **`sim_runs/20261027-01-.../run.py` 〜 `08-.../run.py`**<br>**`sim_runs/20261027-04-.../ald_geometry.py`** | 🚚 **`sim_runs/<タスク名>/` へ移動** |
| **実行手順書 (8件)** | `outputs/20261027-01-.../RUNBOOK.md` 〜 `08-.../RUNBOOK.md` | **`sim_runs/20261027-01-.../RUNBOOK.md` 〜 `08-.../RUNBOOK.md`** | 🚚 **`sim_runs/<タスク名>/` へ移動＋内部パス更新** |

---

## 2. 作業時の厳守事項（アンチパターン防止ガードレール）

1. **`tasks/` 内のミュータスクを絶対に動かさない**:
   - `tasks/done/20261027-01`〜`08` および `tasks/ready/20261027-09`〜`11` は `executor: gemini` タスクであるため、削除・移動してはならない。
2. **`tasks/runbook-template.md` を削除しない**:
   - `tasks/ready/20261027-09`〜`11.yaml` の `input.files` が `tasks/runbook-template.md` を参照しているため、`tasks/runbook-template.md` はそのまま残し、`human_tasks/runbook-template.md` へは**コピー**とすること。
3. **`outputs/<タスク名>/result.yaml` と `theory_derivation.md` を移動しない**:
   - これらはミュー（`executor: gemini`）の生成完了証拠・理論成果物であるため、`outputs/<タスク名>/` に残すこと。また、`result.yaml` に `status:` キーを追加してはならない。
4. **`run.py` および `ald_geometry.py` のコード中身を改変しない**:
   - 全9本の `.py` ファイルはすでに A-4 Pre-flight 構文検査・相対パス検査に合格しているため、中身のコードは一切変更せずそのまま `sim_runs/<タスク名>/` へ移動すること。

---

## 3. 具体的な作業手順（STEP 1 〜 STEP 6）

作業エージェントは、以下の **STEP 1 〜 STEP 6** を順番に実行すること。

---

### 【STEP 1】新規ディレクトリ（`human_tasks/` および `sim_runs/`）の作成

`gemini-workspace/` 直下に以下のディレクトリと `.gitkeep` を作成する：

1. **人間用タスク管理フォルダ `human_tasks/`**:
   - `human_tasks/ready/.gitkeep`
   - `human_tasks/doing/.gitkeep`
   - `human_tasks/done/.gitkeep`
   - `human_tasks/archive/.gitkeep`
2. **シミュレーション実行パッケージフォルダ `sim_runs/`**:
   - `sim_runs/.gitkeep`
   - `sim_runs/20261027-01-p0-bowtie-local-convergence/`
   - `sim_runs/20261027-02-p0-cavity-global-convergence/`
   - `sim_runs/20261027-03-p0-ref01-benchmark-driver/`
   - `sim_runs/20261027-04-p0-ald-tio2-conformal-model/`
   - `sim_runs/20261027-05-p1-spec01-rate-eq-recalc/`
   - `sim_runs/20261027-06-p1-spec02-modulation-kfactor/`
   - `sim_runs/20261027-07-p1-mpb-moire-slowlight-bands/`
   - `sim_runs/20261027-08-p1-cavity-waveguide-coupling/`

---

### 【STEP 2】人間用タスク YAML（8件）とテンプレート類の `human_tasks/` への移動

以下のファイルを `tasks/` から `human_tasks/` へ移動（`runbook-template.md` のみコピー）し、移動元のファイルを削除する：

| # | 移動元パス (`tasks/`) | 移動先パス (`human_tasks/`) | 操作 |
| :---: | :--- | :--- | :---: |
| 1 | `tasks/template-human.yaml` | `human_tasks/template-human.yaml` | **移動 (Move)** |
| 2 | `tasks/PREPARE_HUMAN_TASKS_PROCEDURE.md` | `human_tasks/PREPARE_HUMAN_TASKS_PROCEDURE.md` | **移動 (Move)** |
| 3 | `tasks/runbook-template.md` | `human_tasks/runbook-template.md` | **複製 (Copy)** ※元も残す |
| 4 | `tasks/ready/20261027-01-human-p0-bowtie-local-convergence.yaml` | `human_tasks/ready/20261027-01-human-p0-bowtie-local-convergence.yaml` | **移動 (Move)** |
| 5 | `tasks/ready/20261027-02-human-p0-cavity-global-convergence.yaml` | `human_tasks/ready/20261027-02-human-p0-cavity-global-convergence.yaml` | **移動 (Move)** |
| 6 | `tasks/ready/20261027-03-human-p0-ref01-benchmark-driver.yaml` | `human_tasks/ready/20261027-03-human-p0-ref01-benchmark-driver.yaml` | **移動 (Move)** |
| 7 | `tasks/ready/20261027-04-human-p0-ald-tio2-conformal-model.yaml` | `human_tasks/ready/20261027-04-human-p0-ald-tio2-conformal-model.yaml` | **移動 (Move)** |
| 8 | `tasks/ready/20261027-05-human-p1-spec01-rate-eq-recalc.yaml` | `human_tasks/ready/20261027-05-human-p1-spec01-rate-eq-recalc.yaml` | **移動 (Move)** |
| 9 | `tasks/ready/20261027-06-human-p1-spec02-modulation-kfactor.yaml` | `human_tasks/ready/20261027-06-human-p1-spec02-modulation-kfactor.yaml` | **移動 (Move)** |
| 10 | `tasks/ready/20261027-07-human-p1-mpb-moire-slowlight-bands.yaml` | `human_tasks/ready/20261027-07-human-p1-mpb-moire-slowlight-bands.yaml` | **移動 (Move)** |
| 11 | `tasks/ready/20261027-08-human-p1-cavity-waveguide-coupling.yaml` | `human_tasks/ready/20261027-08-human-p1-cavity-waveguide-coupling.yaml` | **移動 (Move)** |

---

### 【STEP 3】移動した `human_tasks/ready/20261027-01〜08-human-*.yaml` 内のパス更新

`human_tasks/ready/` に移動した全8件の YAML ファイルについて、内部のパス記述を以下の2点置換する（※`depends_on: - tasks/done/20261027-XX-...yaml` はミューの完了タスクを指しているため**変更しない**）：

1. 冒頭コメント行の置換：
   - 置換前: `# ファイル名: tasks/ready/20261027-`
   - 置換後: `# ファイル名: human_tasks/ready/20261027-`
2. 実行パッケージ・手順書パスの置換（`simulation.description`, `notes`, `package:` の3箇所すべて）：
   - 置換前: `outputs/20261027-`
   - 置換後: `sim_runs/20261027-`

> **確認例（`human_tasks/ready/20261027-01-human-p0-bowtie-local-convergence.yaml` の末尾）**:
> ```yaml
> notes: |
>   A-4 Pre-flight 静的検収合格済（構文検査・相対パス・MPIガード・HDF5削除・10000字完結性OK）。
>   実行手順の詳細は sim_runs/20261027-01-p0-bowtie-local-convergence/RUNBOOK.md を参照。
>
> # ↓準備・検収フェーズ（ミュー生成 ➔ Antigravity 検収）が更新する
> prepared_at: 2026-10-27 14:15 JST
> package: sim_runs/20261027-01-p0-bowtie-local-convergence/
> status: prepared
> ```

---

### 【STEP 4】実行コード・手順書（計17ファイル）の `outputs/` ➔ `sim_runs/` への移動

`outputs/20261027-01...` 〜 `08...` から、以下の **実行コード（`.py` 計9ファイル）** と **手順書（`RUNBOOK.md` 計8ファイル）** を `sim_runs/<タスク名>/` へ移動（移動元の `outputs/` からは削除）する。

| 対象タスクフォルダ名 (`<タスク名>`) | `outputs/<タスク名>/` から `sim_runs/<タスク名>/` へ**移動するファイル** | `outputs/<タスク名>/` に**そのまま残すファイル** |
| :--- | :--- | :--- |
| `20261027-01-p0-bowtie-local-convergence` | `run.py`, `RUNBOOK.md` | `result.yaml` |
| `20261027-02-p0-cavity-global-convergence` | `run.py`, `RUNBOOK.md` | `result.yaml` |
| `20261027-03-p0-ref01-benchmark-driver` | `run.py`, `RUNBOOK.md` | `result.yaml` |
| `20261027-04-p0-ald-tio2-conformal-model` | `run.py`, **`ald_geometry.py`**, `RUNBOOK.md` | `result.yaml` |
| `20261027-05-p1-spec01-rate-eq-recalc` | `run.py`, `RUNBOOK.md` | `result.yaml`, **`theory_derivation.md`** |
| `20261027-06-p1-spec02-modulation-kfactor` | `run.py`, `RUNBOOK.md` | `result.yaml`, **`theory_derivation.md`** |
| `20261027-07-p1-mpb-moire-slowlight-bands` | `run.py`, `RUNBOOK.md` | `result.yaml` |
| `20261027-08-p1-cavity-waveguide-coupling` | `run.py`, `RUNBOOK.md` | `result.yaml` |

---

### 【STEP 5】`sim_runs/*/RUNBOOK.md` と `outputs/*/result.yaml` のパス記述更新

#### 5.1 `sim_runs/20261027-01〜08-*/RUNBOOK.md`（全8件）の文字列一括置換
人間が `RUNBOOK.md` のコマンドをそのままコピー＆ペーストして `sim_runs/<タスク名>/run.py` を実行できるよう、全8件の `sim_runs/<タスク名>/RUNBOOK.md` 内で以下の3つの文字列置換を行う：

1. `outputs/20261027-` ➔ **`sim_runs/20261027-`**
2. `tasks/doing/` ➔ **`human_tasks/doing/`**
3. `tasks/done/` ➔ **`human_tasks/done/`**

#### 5.2 `outputs/20261027-01〜08-*/result.yaml`（全8件）の `summary:` 更新
各 `outputs/<タスク名>/result.yaml` の `summary:` 末尾の「次工程: ...」行に、実行コード一式を `sim_runs/<タスク名>/` に配備し、人間タスクを `human_tasks/ready/` に配置した旨を反映する（すなわち `result.yaml` 内の `tasks/ready/20261027-` を `human_tasks/ready/20261027-` に置換し、`実行コード一式は sim_runs/<タスク名>/ へ移動配備済。` を付記する）。
※ `result.yaml` に `status:` キーは絶対に追加しないこと。

---

### 【STEP 6】`TODO.md` と `logs/2026-10-27.md` の完了記録更新

1. **`TODO.md` の更新**:
   - `2. ネクストアクション・キュー` の `- [ ] **[フォルダ分割・ファイル移動の実行]**` を **`- [x]`** に更新する。
   - `4. フェーズ別・詳細進行チェックリスト`（P0・P1 の全8課題）の「現在の状態・備考」欄にある `` `human_tasks/ready/` ＆ `sim_runs/` へ移動対象 `` を **`` `human_tasks/ready/` ＆ `sim_runs/` 配備完了 ``** に更新する。
   - 冒頭の `> **最終更新**:` を作業完了時刻に更新する。
2. **`logs/2026-10-27.md` への追記**:
   - 末尾に以下のセクションを追記する：
     ```markdown
     ## ワークスペース2系統フォルダ分割・実行コード移動完了 YYYY-MM-DD HH:MM JST

     - 手順書: `WORKSPACE_RESTRUCTURE_PROCEDURE.md` に準拠
     - 実施内容:
       1. 人間用タスク管理フォルダ `human_tasks/{ready,doing,done,archive}/` を新設し、`20261027-01-human-*.yaml` 〜 `08-human-*.yaml`（計8件）および `template-human.yaml`・`PREPARE_HUMAN_TASKS_PROCEDURE.md` を移動（`tasks/ready/` はミュー用タスク `09`〜`11` のみに整理）。
       2. シミュレーション実行パッケージフォルダ `sim_runs/20261027-01`〜`08/` を新設し、`outputs/` から実行コード（`run.py` 8件、`ald_geometry.py` 1件）および `RUNBOOK.md`（8件）を移動（`outputs/` には `result.yaml` 8件と `theory_derivation.md` 2件を不変台帳として保持）。
       3. `human_tasks/ready/*.yaml`、`sim_runs/*/RUNBOOK.md`、`outputs/*/result.yaml` 内のパス参照を `human_tasks/` および `sim_runs/` に一括更新し、全 `.py` の構文チェック（`py_compile`）合格を確認。
     ```

---

## 4. 【参考】Python による一括自動実行スクリプト（コマンド実行可能なエージェント用）

ターミナル（Python）を実行できるエージェントまたは人間が作業を行う場合、`gemini-workspace/` 直下で以下のスクリプトを実行することで、**STEP 1 〜 STEP 5 をすべて安全・冪等に一括完了**できる。

```python
# gemini-workspace 直下で実行: python -c "<下記コード>"
from pathlib import Path
import shutil

root = Path(".").resolve()
task_ids = [
    "20261027-01-p0-bowtie-local-convergence",
    "20261027-02-p0-cavity-global-convergence",
    "20261027-03-p0-ref01-benchmark-driver",
    "20261027-04-p0-ald-tio2-conformal-model",
    "20261027-05-p1-spec01-rate-eq-recalc",
    "20261027-06-p1-spec02-modulation-kfactor",
    "20261027-07-p1-mpb-moire-slowlight-bands",
    "20261027-08-p1-cavity-waveguide-coupling",
]

# STEP 1: ディレクトリ作成
for sub in ("ready", "doing", "done", "archive"):
    d = root / "human_tasks" / sub
    d.mkdir(parents=True, exist_ok=True)
    (d / ".gitkeep").touch()

sim_runs = root / "sim_runs"
sim_runs.mkdir(parents=True, exist_ok=True)
(sim_runs / ".gitkeep").touch()

# STEP 2: テンプレート類の移動・複製
for fname in ("template-human.yaml", "PREPARE_HUMAN_TASKS_PROCEDURE.md"):
    src = root / "tasks" / fname
    dst = root / "human_tasks" / fname
    if src.exists():
        shutil.move(str(src), str(dst))

rb_tpl_src = root / "tasks" / "runbook-template.md"
rb_tpl_dst = root / "human_tasks" / "runbook-template.md"
if rb_tpl_src.exists():
    shutil.copy2(str(rb_tpl_src), str(rb_tpl_dst))

# STEP 2 & 3: human タスク YAML の移動とパス更新
for tid in task_ids:
    num, rest = tid.split("-", 2)[1], tid.split("-", 2)[2]
    h_name = f"20261027-{num}-human-{rest}.yaml"
    src_yaml = root / "tasks" / "ready" / h_name
    dst_yaml = root / "human_tasks" / "ready" / h_name
    if src_yaml.exists():
        shutil.move(str(src_yaml), str(dst_yaml))
    if dst_yaml.exists():
        txt = dst_yaml.read_text(encoding="utf-8")
        txt = txt.replace("# ファイル名: tasks/ready/", "# ファイル名: human_tasks/ready/")
        txt = txt.replace("outputs/20261027-", "sim_runs/20261027-")
        dst_yaml.write_text(txt, encoding="utf-8")

# STEP 4 & 5: 実行コード・RUNBOOK の移動とパス更新
for tid in task_ids:
    out_dir = root / "outputs" / tid
    run_dir = sim_runs / tid
    run_dir.mkdir(parents=True, exist_ok=True)

    for fname in ("run.py", "ald_geometry.py", "RUNBOOK.md"):
        src_f = out_dir / fname
        dst_f = run_dir / fname
        if src_f.exists():
            shutil.move(str(src_f), str(dst_f))

    rb_file = run_dir / "RUNBOOK.md"
    if rb_file.exists():
        rb_txt = rb_file.read_text(encoding="utf-8")
        rb_txt = rb_txt.replace("outputs/20261027-", "sim_runs/20261027-")
        rb_txt = rb_txt.replace("tasks/doing/", "human_tasks/doing/")
        rb_txt = rb_txt.replace("tasks/done/", "human_tasks/done/")
        rb_file.write_text(rb_txt, encoding="utf-8")

    res_yaml = out_dir / "result.yaml"
    if res_yaml.exists():
        r_txt = res_yaml.read_text(encoding="utf-8")
        r_txt = r_txt.replace("tasks/ready/20261027-", "human_tasks/ready/20261027-")
        if f"sim_runs/{tid}/" not in r_txt:
            r_txt = r_txt.rstrip() + f" 実行コード一式は sim_runs/{tid}/ へ移動配備済。\n"
        res_yaml.write_text(r_txt, encoding="utf-8")

print("Restructure Steps 1-5 completed successfully.")
```

---

## 5. 完了確認チェックリスト（作業エージェントの自己検証用）

作業完了後、エージェントは以下の10項目をすべて確認してから完了報告を行うこと：

- [ ] **1.** `tasks/ready/` にはミュー用タスク 3件（`20261027-09`, `10`, `11`）と `.gitkeep` のみが存在し、`human` タスクが1件も残っていないこと。
- [ ] **2.** `tasks/done/` にはミュー完了タスク 8件（`20261027-01`〜`08`）が無傷で存在すること。
- [ ] **3.** `tasks/runbook-template.md` が `tasks/` 内に残存していること（`09`〜`11` の `input.files` 参照切れ防止）。
- [ ] **4.** `human_tasks/ready/` に人間実行タスク 8件（`20261027-01-human-*.yaml` 〜 `08-human-*.yaml`）が存在し、各 YAML の `package:` が `sim_runs/20261027-XX-.../` になっていること。
- [ ] **5.** `human_tasks/template-human.yaml` および `human_tasks/PREPARE_HUMAN_TASKS_PROCEDURE.md` が配置されていること。
- [ ] **6.** `sim_runs/20261027-01-.../` 〜 `08-.../` の全8フォルダに `run.py` と `RUNBOOK.md`（および `04` に `ald_geometry.py`）が移動されていること。
- [ ] **7.** `sim_runs/*/RUNBOOK.md` 内の実行コマンドパスがすべて `sim_runs/20261027-XX-.../` および `human_tasks/{doing,done}/` に更新されていること。
- [ ] **8.** `outputs/20261027-01-.../` 〜 `08-.../` から `run.py`, `ald_geometry.py`, `RUNBOOK.md` が消えており、`result.yaml`（全8件）および `theory_derivation.md`（`05`, `06` の2件）のみが保持されていること。
- [ ] **9.** 移動後の `sim_runs/*/*.py`（計9ファイル）に `__pycache__` 等のゴミが残っておらず、ファイル破損がないこと。
- [ ] **10.** `TODO.md` と `logs/2026-10-27.md` にフォルダ分割・ファイル移動完了が記録されていること。

---

## 6. コピペ用：ミュー / 小型LLMエージェント起動プロンプト

人間（User）がミューや小型LLMエージェントにファイル整理を実行させる際は、以下のプロンプトをそのままコピー＆ペーストして指示してください。

```text
あなたは本プロジェクト（gemini-workspace）のファイル整理・構成管理エージェントです。
リポジトリ直下の `WORKSPACE_RESTRUCTURE_PROCEDURE.md` を読み込み、その手順（STEP 1 〜 STEP 6）と厳守事項（§2）に100%従って、ミュー用タスク（`tasks/`・`outputs/`）と人間用シミュレーションタスク（`human_tasks/`・`sim_runs/`）のフォルダ分割およびファイル移動を実行してください。

【厳守事項】
1. `tasks/done/20261027-01`〜`08` や `tasks/ready/20261027-09`〜`11`（ミュー用タスク）、および `tasks/runbook-template.md` は削除・移動しないでください。
2. `outputs/20261027-01`〜`08/` 内の `result.yaml`（8件）と `theory_derivation.md`（05, 06の2件）は `outputs/` に残し、実行すべきコード（`run.py` 8件、`ald_geometry.py` 1件）と手順書（`RUNBOOK.md` 8件）のみを `sim_runs/<タスク名>/` へ移動してください。
3. 移動した `human_tasks/ready/20261027-01〜08-human-*.yaml` と `sim_runs/*/RUNBOOK.md`、および `outputs/*/result.yaml` のパス記述を STEP 3・STEP 5 の通りに更新してください。
4. STEP 6 に従って `TODO.md` と `logs/2026-10-27.md` を更新し、最後に §5 の完了確認チェックリスト全10項目の検証結果を簡潔に報告してください。
```

