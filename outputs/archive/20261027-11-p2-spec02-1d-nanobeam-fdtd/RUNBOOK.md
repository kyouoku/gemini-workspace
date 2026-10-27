
# 手順書：20261027-11-p2-spec02-1d-nanobeam-fdtd（案2：1次元モアレナノビーム共振器 3D-FDTD・運動量空間検証）

## 目的

`research_policy.md` §5.2, §7.1, §9（ロードマップ P2、RQ2）および `SPEC-02_AML-EB-MPhC.summary.md` §1.2 に基づき、新アーキテクチャ案2（1次元モアレ超格子ナノビーム共振器＋中心埋め込みヘテロ BH ボウタイ）の要素機構を段階的に3D-FDTD検証する。具体的には以下の4構成について、共振周波数 $f$・品質係数 $Q$・規格化モード体積 $V_m / \lambda^3$・活性コア重なり率 $\Gamma_g$・および波数空間 $(k_x, k_y)$ におけるライトコーン内エネルギー漏れ率 $\eta_{\text{LC}}$ を定量比較し、断熱アポダイゼーションとSSH位相ピン留めによる散乱抑制効果および中心BHボウタイ導入時のモード局在特性を明らかにする。

1. `CFG1_UNAPODIZED_N10`: 断熱アポダイズなし（一様モアレ）、$N=10$（予想 $Q \sim 10^3 \sim 10^4$ `[E3:未検算]`）
2. `CFG2_APODIZED_N10`: 断熱ガウシアンアポダイズ＋等開口面積スリット運動量同期＋SSH位相ピン留め、$N=10$（予想 $Q \sim 10^4 \sim 5\times 10^4$ `[E3:未検算]`、$\eta_{\text{LC}}$ 低減 `[E3:未検算]`）
3. `CFG3_APODIZED_N20`: 断熱アポダイズ＋SSH位相ピン留め、$N=20$（高 $Q$ キャビティ仕様、予想 $Q \sim 5\times 10^4 \sim 10^6$ `[E3:未検算]`）
4. `CFG4_APODIZED_N20_WITH_BH_BOWTIE`: `CFG3` に中心 BH ボウタイ特異点コア（InP埋め込み＋InGaAsP再成長コア＋$\text{Al}_2\text{O}_3$ くさび）を統合した構成（予想 $V_m \sim 10^{-3} \sim 10^{-2} \lambda^3$ `@ res=40` `[E3:未検算]`）

## 実行環境

- マシン / OS：HP Z840 ワークステーション (20コア / 40スレッド) WSL Ubuntu
- 言語・Conda環境：Conda環境 `pmp`（Python 3.10、PyMeep、NumPy、Matplotlib）
- 追加ライブラリ：なし（標準ライブラリおよび `pmp` 環境既存の `numpy`, `matplotlib` のみ使用）
- 想定実行時間 / メモリ：20コア MPI 並列実行（デフォルト `res=40`、鏡映対称 $1/8$ 領域削減有効時）で4構成合計 約10〜20分 `[E3:未検算]` / メモリ使用量 約4〜8 GB `[E3:未検算]`

## 手順

1. Conda 環境 `pmp` をアクティベートし、ワークスペースルートへ移動する。
```bash
conda activate pmp
cd /path/to/gemini-workspace
```

2. 20コア MPI 並列で全4構成（`--config ALL`）を一括実行し、標準出力を `run.log` に保存する。
```bash
mpirun -np 20 python outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/run.py \
  --config ALL --res 40 --harminv-time 180 --mode-time 90 \
  2>&1 | tee outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/run.log
```

3. （オプション）下部 $\text{SiO}_2$ 接合基板を含めた非対称クラッド条件や、高解像度（`--res 60`）での単一構成検証を行う場合は以下のコマンドを使用する。
```bash
mpirun -np 20 python outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/run.py \
  --config CFG4_APODIZED_N20_WITH_BH_BOWTIE --res 60 --substrate \
  2>&1 | tee -a outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/run.log
```

## 出す必要がある成果物

| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | 4構成の `freq_um_inv, wavelength_nm, Q_total, harminv_error, Vm_lambda3, Gamma_g_pct, eta_lightcone_fraction, runtime_sec` | `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/results/` |
| `nanobeam_real_and_kspace_profiles.png` | PNG | アポダイズなし vs アポダイズありの実空間包絡線 $\vert{}E_y(x,0)\vert{}^2$ と波数空間スペクトル $\vert{}\tilde{E}_y(k_x,k_y)\vert{}^2$（ライトコーン円明示）比較図 | `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/results/` |
| `nanobeam_config_comparison.png` | PNG | 4構成の品質係数 $Q$・ライトコーン内漏れ率 $\eta_{\text{LC}}$・規格化モード体積 $V_m/\lambda^3$ の比較棒グラフ | `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/results/` |

## 簡易チェック基準（実行直後の確認）

- `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/results/summary.csv` が生成されており、ヘッダ行＋4データ行が揃っていて `NaN` や空行がないこと。
- 共振周波数 `freq_um_inv` が `0.60〜0.69`（波長 `1450〜1660 nm`）の範囲にあり、`harminv_error` が `1e-2` 以下であること。
- アポダイズ導入構成（`CFG2_APODIZED_N10`）のライトコーン漏れ率 `eta_lightcone_fraction` が未アポダイズ構成（`CFG1_UNAPODIZED_N10`）と比較して低減し、$Q$ 値が向上していること `[E3:未検算]`。
- 2枚の PNG 画像ファイルが正常に生成され、破損していないこと。

## エラーが出たとき

1. 画面に出たエラー全文を `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/error.log` に保存する。
2. MPI実行等で `error.log` が長大（数百行以上）な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/error.log > outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。

## 計算が途中で止まったとき

1. 途中までの出力ファイルとログ（`run.log`）は消さずに残す（ただし大容量の一時ファイルは Git にはコミットしない）。
2. `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/result.yaml` に進捗（4構成のうちどこまで進んだか）を書き、タスクファイルの `status` を `partial` にして `tasks/doing/` に残す。
3. 再開方法：`--config <未完了の構成名>` を指定して単一構成ごとに個別実行できる。メモリ不足や計算時間超過で止まった場合は、`--res 32` や `--harminv-time 120` に軽減して実行し、`result.yaml` にその旨を記録する。

## 終わったら

1. 成果物（`summary.csv`、`nanobeam_real_and_kspace_profiles.png`、`nanobeam_config_comparison.png`）がすべて `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/results/` にあることを確認する。
2. 一時的な大容量ファイル（`*.h5` 等）が自動削除されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `outputs/20261027-11-p2-spec02-1d-nanobeam-fdtd/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. タスクファイルに `status: completed`、`completed_at`、`outputs` を書いて、`tasks/done/` へ移動し、コミット＆プッシュする。
