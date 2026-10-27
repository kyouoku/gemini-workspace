
# 手順書：20261027-10-p2-spec02-bowtie-singularity-contrast

## 目的

`research_policy.md` §3.2, §5.2, §5.3 および §9（ロードマップ P2-②、RQ2）に基づき、新アーキテクチャ案2（SPEC-02）の埋め込みヘテロ（BH）ボウタイ構造における以下の2点を数値的に検証・解明する：
1. **誘電率コントラスト $(n_1, n_2)$ と特異性指数 $l$ の関係**: Case A（InGaAsP/Air）、Case B（InGaAsP/$\text{Al}_2\text{O}_3$：SPEC-02）、Case C（InGaAsP/$\text{TiO}_2$）、Case D（InGaAsP/InP）の4材料系について、超越固有値方程式を解き、くさび角 $\theta_{\text{bt}} \in [15^\circ, 165^\circ]$ に対する特異性指数 $l(\theta_{\text{bt}})$ を定量化する。
2. **Slot 配置 vs Anti-Slot 配置の電界集中機構と実効モード体積 $V_m$ の比較**: 先端幅 $w_{\text{tip}} \in \{1.0, 2.0, 5.0, 10.0\}\ \text{nm}$ において、SPEC-02 現行記述の Slot 配置（法線電束密度 $D_y$ 連続により低屈折率 $\text{Al}_2\text{O}_3$ ギャップへエネルギーが逃げる配置）と、修正後の Anti-Slot 配置（接線電界 $E_y$ 連続により高屈折率 InGaAsP ブリッジ内に最大エネルギー密度が集中する配置）の2D静電界・エネルギー密度分布 $\varepsilon|\mathbf{E}|^2$ を比較し、コア内エネルギー重なり率 $\Gamma_{\text{core}}$ およびモード体積 $V_{m,\text{core}}/\lambda^3$ が改善されることを確認する。

## 実行環境

- マシン / OS：ローカル Windows / Mac / Linux または WSL Ubuntu（軽量スタンドアロン計算 H-1）
- 言語・Conda環境：Python 3.10 以上（標準的な科学計算環境または Conda 環境 `pmp`）
- 追加ライブラリ：`numpy`, `scipy`, `pandas`, `matplotlib`（標準構成に含まれているため追加導入不要）
- 想定実行時間 / メモリ：単一コアで約 15〜30 秒 / 約 500 MB 以下

## 手順

1. リポジトリルートから以下のコマンドを実行し、計算スクリプト `run.py` を走らせてログを保存する：
```bash
python3 outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/run.py 2>&1 | tee outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/run.log
```

2. 生成された成果物一覧と CSV の内容を確認する：
```bash
ls -lh outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/
head -n 20 outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/summary.csv
```

## 出す必要がある成果物

| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 4材料系 × 2角度（$60^\circ, 95^\circ$）× 2偏光配置（Anti-Slot / Slot）× 4先端幅（$1, 2, 5, 10\ \text{nm}$）の全64条件に対する `singularity_l`, `alpha_coeff`, `max_Ue_in_core_ratio`, `gamma_core_pct`, `Vm_core_lambda3`, `Vm_global_lambda3` | `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/` |
| `singularity_index_l_vs_angle.png` | PNG | Case A〜D の4材料系におけるくさび角 $\theta_{\text{bt}}$ vs 特異性指数 $l$ のプロット（$\theta_{\text{bt}} = 60^\circ, 95^\circ$ マーカー付き） | `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/` |
| `slot_vs_antislot_energy_profiles.png` | PNG | SPEC-02（InGaAsP/$\text{Al}_2\text{O}_3$, $w_{\text{tip}}=5\ \text{nm}$, $\theta_{\text{bt}}=95^\circ$）における Slot 配置 vs Anti-Slot 配置の 2D エネルギー密度分布と 1D 断面プロファイル比較図 | `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/` |

## 簡易チェック基準（実行直後の確認）

- `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/summary.csv` が生成されており、ヘッダ行を含めて 65 行（データ 64 行）が存在し、`NaN` や空行がないこと。
- `summary.csv` において、各材料系の特異性指数 `singularity_l` が Case A ($\approx 0.33\text{〜}0.37$) > Case B ($\approx 0.21\text{〜}0.24$) > Case C ($\approx 0.11\text{〜}0.13$) > Case D ($\approx 0.032\text{〜}0.036$) の順に単調減少していること。
- `polarization_mode == "Anti-Slot"` のすべての行で `max_Ue_in_core_ratio` が `1.0`（最大エネルギー密度が半導体コア内に存在）である一方、`polarization_mode == "Slot"` では `max_Ue_in_core_ratio` が $(n_2/n_1)^2 < 1.0$（Case B で `0.216029`）となっており、`Vm_core_lambda3` が Anti-Slot 配置で $(n_1/n_2)^2 \approx 4.63$ 倍小さく改善されていること。

## エラーが出たとき

1. 画面に出たエラー全文を `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/error.log` に保存する。
2. `error.log` が長大な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/error.log > outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。

## 計算が途中で止まったとき

1. 本タスクは十数秒〜数十秒で完了する軽量計算であるため、中断した場合は最初から再実行する。
2. 万一メモリ不足等で停止した場合は、`outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/result.yaml` に状況を記録し、タスクファイルの `status` を `partial` にして `tasks/doing/` に残して相談する。

## 終わったら

1. 成果物（`summary.csv`, `singularity_index_l_vs_angle.png`, `slot_vs_antislot_energy_profiles.png`）がすべて `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/results/` にあることを確認する。
2. 不要な一時ファイルが含まれていないか `git status` で確認する。
3. `outputs/20261027-10-p2-spec02-bowtie-singularity-contrast/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. タスクファイルに `status: completed`、`completed_at`、`outputs` を書いて、`tasks/done/` へ移動し、コミット＆プッシュする。
