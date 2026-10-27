# 手順書：20261027-04-p0-ald-tio2-conformal-model
  `
## 目的
  `
`research_policy.md` §4.1 および §7.2-6（ロードマップ P0-④、RQ1）に基づき、ドライエッチング後の初期ボウタイギャップ $g_0 = 20\ \text{nm}$ に対して原子層堆積法（ALD）による高共形 $\text{TiO}_2$ 薄膜（$n_{\text{TiO}_2} = 2.28$）を全エッチング側壁（①周囲のツイスト格子空気孔内壁、②中心欠陥円柱内壁、③InGaAsP ボウタイくさび側面および先端）に付与する独立ジオメトリモジュール `ald_geometry.py` を構築する。さらに、ALD 膜厚 $t_{\text{ALD}} \in \{0.0, 3.0, 6.0, 8.0, 9.0\}\ \text{nm}$ をスイープし、3値誘電率プロファイル $\varepsilon(x,y)$・共振波長シフト・品質係数 $Q$・モード体積 $V_m$・InGaAsP 利得領域重なり率 $\Gamma_{\text{gain}}$・先端直径 $50\ \text{nm}$ 円内エネルギー割合の変化を定量検証する（REF-01 Nature 2024 Extended Data Fig. 4a–d に対応）。
  `
## 実行環境
  `
- マシン / OS：HP Z840 ワークステーション WSL Ubuntu / Linux 計算ノード
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10+、PyMeep、NumPy、Matplotlib）
- 追加ライブラリ：なし（標準ライブラリおよび `pmp` 既存パッケージのみで動作）
- 想定実行時間 / メモリ：20コア MPI 実行で約 8〜15 分（単一プロセス実行では約 25〜40 分）`[E3:未検算]` / 約 4〜8 GB `[E3:未検算]`
  `
## 手順
  `
1. リポジトリルートへ移動し、Conda 環境 `pmp` を有効化する。
  `ash
cd /path/to/repository
conda activate pmp
```
  `
2. `ald_geometry.py` の単体動作確認（ジオメトリ生成・実効ギャップ幅・縮小孔半径の検算）を実行する。
  `ash
python sim_runs/20261027-04-p0-ald-tio2-conformal-model/ald_geometry.py
```
  `
3. 本計算スクリプト `run.py` を MPI 並列（例：20プロセス）で実行し、標準出力・標準エラーを `run.log` に保存する。
  `ash
mpirun -np 20 python sim_runs/20261027-04-p0-ald-tio2-conformal-model/run.py 2>&1 | tee sim_runs/20261027-04-p0-ald-tio2-conformal-model/run.log
```
（※より広いリング数や高解像度で追加検証する場合は `--n-ring 8 --res 60` 等のオプション引数を指定可能。）
  `
## 出す必要がある成果物
  `
| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `ald_geometry.py` | Python | `build_ald_singular_bowtie_phc(...)` による共形 ALD $\text{TiO}_2$ 積層構造生成モジュール | `sim_runs/20261027-04-p0-ald-tio2-conformal-model/` |
| `run.py` | Python | $t_{\text{ALD}}$ スイープによる高解像度誘電率断面検証および 3D FDTD 電磁界・$V_m$・$\Gamma_{\text{gain}}$ 評価スクリプト | `sim_runs/20261027-04-p0-ald-tio2-conformal-model/` |
| `summary.csv` | CSV | `t_ald_nm, eff_air_gap_nm, hole_air_radius_nm, freq_um_inv, wavelength_nm, Q, Vm_lambda3, gamma_gain_pct, gap_area_energy_pct` の数値表 | `sim_runs/20261027-04-p0-ald-tio2-conformal-model/results/` |
| `ald_epsilon_cross_sections.png` | PNG | 各 `t_ald_nm` におけるボウタイ先端（$\pm 50\ \text{nm}$）および空気孔側壁の3値誘電率マップ比較図 | `sim_runs/20261027-04-p0-ald-tio2-conformal-model/results/` |
| `ald_sweep_metrics.png` | PNG | 実効空気ギャップ幅に対する $V_m / \lambda^3$、共振波長 $\lambda$・$Q$、$\Gamma_{\text{gain}}$・先端エネルギー割合のプロット | `sim_runs/20261027-04-p0-ald-tio2-conformal-model/results/` |
  `
## 簡易チェック基準（実行直後の確認）
  `
- `sim_runs/20261027-04-p0-ald-tio2-conformal-model/results/summary.csv` が生成されており、ヘッダー1行＋データ5行（`t_ald_nm = 0.0, 3.0, 6.0, 8.0, 9.0`）が欠損や `NaN` なく出力されていること。
- 幾何寸法が設計通り推移していること：
  - `eff_air_gap_nm` が `20.0 -> 14.0 -> 8.0 -> 4.0 -> 2.0 nm` と単調減少していること。
  - `hole_air_radius_nm` が `85.0 -> 82.0 -> 79.0 -> 77.0 -> 76.0 nm` と単調減少していること。
- `ald_epsilon_cross_sections.png` において、InGaAsP（$\varepsilon \approx 11.76$）、$\text{TiO}_2$（$\varepsilon \approx 5.20$）、Air（$\varepsilon = 1.00$）の3値階層がボウタイ先端および空気孔内壁に共形形成されていること。
- 物理指標のトレンド確認：
  - ALD $\text{TiO}_2$ 膜厚の増加に伴い、実効屈折率の上昇によって共振周波数 `freq_um_inv` がおよそ `0.60〜0.65 um^-1`（波長 `1540〜1660 nm`）`[E3:未検算]` の範囲で長波長側へレッドシフト（約 `1.5〜4.0 nm / nm_ALD` 程度 `[E3:未検算]`）すること。
  - 実効空気ギャップ `eff_air_gap_nm` の縮小（$20\ \text{nm} \to 2\ \text{nm}$）に伴い、`Vm_lambda3` がおよそ `0.0030 -> 0.0005` $\lambda^3$ オーダー `[E3:未検算]` へと単調減少する一方、利得媒質重なり率 `gamma_gain_pct` は `80〜92 %` 程度 `[E3:未検算]` の高い値でほぼ一定に維持されること。
  `
## エラーが出たとき
  `
1. 画面に出たエラー全文を `sim_runs/20261027-04-p0-ald-tio2-conformal-model/error.log` に保存する。
2. MPI実行等で `error.log` が長大（数百行以上）な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/20261027-04-p0-ald-tio2-conformal-model/error.log > sim_runs/20261027-04-p0-ald-tio2-conformal-model/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/20261027-04-p0-ald-tio2-conformal-model/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。
  `
## 計算が途中で止まったとき
  `
1. 途中までの出力ファイルとログファイルは消さずに残す（ただし大容量のチェックポイントは Git にはコミットしない）。
2. `sim_runs/20261027-04-p0-ald-tio2-conformal-model/result.yaml` に進捗（どの `t_ald_nm` まで進んだか）を書き、タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：本スクリプトは各 `t_ald_nm` を独立に計算するため、最初から再実行する。メモリ不足や計算時間超過が生じる場合は、`--n-ring 5 --res 45 --tmax 160` を付与して負荷を軽減できるか検討し、`result.yaml` にその旨を書いて相談する。
  `

## 終わったら

1. 成果物が `sim_runs/20261027-04-p0-ald-tio2-conformal-model/results/` にあることを確認する。
2. 一時的な大容量ファイル（*.h5、*checkpoint* 等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/20261027-04-p0-ald-tio2-conformal-model/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. **成果品の提出（自動完了連携）**:
   成果物（`summary.csv`、主要画像等）を提出用フォルダ `outputs/20261027-04-human-p0-ald-tio2-conformal-model/` へコピー（配置）する：
   ```bash
   cp sim_runs/20261027-04-p0-ald-tio2-conformal-model/results/* outputs/20261027-04-human-p0-ald-tio2-conformal-model/
   ```
   ※ `outputs/20261027-04-human-p0-ald-tio2-conformal-model/` に成果品が配置されると、資料整理エージェント（または `python scripts/sync_task_state.py`）が検知し、タスクの `status: completed` 化、`human_tasks/done/` への自動移動、および `TODO.md` の完了同期が自動実行されます。
