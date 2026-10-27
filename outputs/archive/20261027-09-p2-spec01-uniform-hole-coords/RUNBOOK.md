
# 手順書：20261027-09-p2-spec01-uniform-hole-coords

## 目的

`research_policy.md` §5.1, §9（ロードマップ P2、RQ2）および `SPEC-01_MPHC-DV-MBIC.summary.md` §1.2–1.5, §2.1 に基づき、案1（`MPHC-DV-MBIC-2026-REV1`）の**完全均一孔径（$R_0 = 95.0\ \text{nm}$、直径 $190.0\ \text{nm}$）2次元モアレ超格子＋ディラック渦（$w = +1$）共振器**の初期〜最終緩和孔座標を生成・検証する。

具体的には以下の4ステージ処理と逆格子空間解析を実行し、製造制約である最小半導体ブリッジ壁厚 $d_{\min} \ge 45.0\ \text{nm}$（中心間距離 $d_{ij} \ge 235.0\ \text{nm}$）が全孔ペアで 100% 満たされることを確認する：
1. **Stage 0 (`Stage0_Raw`)**: 10:11 ゼロツイストハニカムモアレ重畳（$a_1 = 480.0\ \text{nm}$, $a_2 = 436.3636\ \text{nm}$）＋ケクレ・ディラック渦変位場 $\pm 0.5\,\delta\mathbf{u}(r, \phi)$ ＋外周2周期反射ミラーリング（$a_{\text{mirror}} = 460.0\ \text{nm}$）の生成。
2. **Stage 1 (`Stage1_Coalesced`)**: $d_{ij} < 140.0\ \text{nm}$ の近接孔ペアの中点凝集（Coalescence）。
3. **Stage 2 (`Stage2_Repelled`)**: $140.0\ \text{nm} \le d_{ij} < 235.0\ \text{nm}$ の極薄ブリッジ領域に対する反復ペア反発シフト緩和（全ペア $d_{ij} \ge 235.0\ \text{nm}$ 達成）。
4. **Stage 3 (`Stage3_Final_C2`)**: 中心第1リング（6孔）への微弱 $C_2$ 対称性摂動（$\Delta_{\text{C2}} = 4.5\ \text{nm}$）の付与とブリッジ幅再検証、および2次元構造因子 $S(k_x, k_y)$ の算出。

## 実行環境

- マシン / OS：ローカル環境（Windows / macOS / Linux）または HP Z840 ワークステーション WSL Ubuntu
- 言語・Conda環境：Python 3.10 以上（Conda環境 `pmp` または標準科学計算環境）
- 追加ライブラリ：
  - 必須：`numpy`, `matplotlib`
  - 任意：`gdstk`（GDSII レイアウト `layout_preview.gds` を出力する場合。未導入でもスクリプトはフォールバックにより正常完走する。導入する場合は `pip install gdstk` または `conda install -c conda-forge gdstk`）
- 想定実行時間 / メモリ：単一コアで **約 2〜5 秒** / **約 200 MB**（H-1 軽量前処理タスク）

## 手順

1. リポジトリルートに移動し、出力ディレクトリを確認してスクリプトを実行する（ログを `run.log` に保存）：
```bash
cd /path/to/repo
python3 outputs/20261027-09-p2-spec01-uniform-hole-coords/run.py 2>&1 | tee outputs/20261027-09-p2-spec01-uniform-hole-coords/run.log
```

2. 生成された CSV ファイルと検証プロットを確認する：
```bash
ls -lh outputs/20261027-09-p2-spec01-uniform-hole-coords/results/
cat outputs/20261027-09-p2-spec01-uniform-hole-coords/results/summary.csv
head -n 15 outputs/20261027-09-p2-spec01-uniform-hole-coords/results/hole_coordinates.csv
```

## 出す必要がある成果物

| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV | Stage 0〜Stage 3 の孔数・最小中心間距離・最小ブリッジ幅・違反ペア数・コア充填率の統計要約 | `outputs/20261027-09-p2-spec01-uniform-hole-coords/results/` |
| `hole_coordinates.csv` | CSV | 最終確定した全孔の `hole_id, x_nm, y_nm, r_nm, radial_dist_nm, region_tag, nearest_neighbor_dist_nm, min_bridge_width_nm` | `outputs/20261027-09-p2-spec01-uniform-hole-coords/results/` |
| `geometry_and_bridge_verification.png` | PNG | ①全体孔配置とブリッジ幅マップ、②中心コア拡大図と渦ベクトル場、③壁厚ヒストグラム、④構造因子 $S(k_x, k_y)$ の4パネル図 | `outputs/20261027-09-p2-spec01-uniform-hole-coords/results/` |
| `layout_preview.gds` | GDSII | （`gdstk` 導入時のみ生成・Gitコミット対象外）EB描画/CAD確認用のマスクレイアウトデータ | `outputs/20261027-09-p2-spec01-uniform-hole-coords/results/` |

## 簡易チェック基準（実行直後の確認）

- `results/summary.csv` の `Stage2_Repelled` および `Stage3_Final_C2` の行において：
  - `n_violations_under_235nm` が **`0`** であること。
  - `min_center_dist_nm` が **`235.0` 以上**、かつ `min_bridge_width_nm` が **`45.0` 以上**であること。
  - 総孔数 `total_holes` がコア＋外周反射リング合計でおよそ `350〜420` 孔（コア内で約 `220〜260` 孔 `[E3:未検算]`）の範囲にあり、`NaN` や欠損値がないこと。
- `results/hole_coordinates.csv` の先頭6行（`hole_id = 0..5`）の `region_tag` が `inner_ring_C2` になっており、半径 `r_nm` がすべて `95.00` に統一されていること。
- `results/geometry_and_bridge_verification.png` が正常に描画されており、パネル(c)のヒストグラムで青色分布（Stage 3）がすべて赤破線（$45\ \text{nm}$ 制約ライン）より右側にあること。

## エラーが出たとき

1. 画面に出たエラー全文を `outputs/20261027-09-p2-spec01-uniform-hole-coords/error.log` に保存する。
2. `error.log` が長い場合は `tail -n 100 outputs/20261027-09-p2-spec01-uniform-hole-coords/error.log > outputs/20261027-09-p2-spec01-uniform-hole-coords/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `outputs/20261027-09-p2-spec01-uniform-hole-coords/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。タスクファイルは `status: error` にして `tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`input.files` に `run.py` と `error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。

## 計算が途中で止まったとき

1. 本タスクは数秒で完了する軽量スクリプトであるため、途中停止時は最初から再実行する。
2. 反復緩和ループが万が一収束せず `AssertionError` で停止した場合は、`outputs/20261027-09-p2-spec01-uniform-hole-coords/result.yaml` にその旨を記録し、タスクファイルの `status` を `error` にして相談する。

## 終わったら

1. 成果物（`summary.csv`、`hole_coordinates.csv`、`geometry_and_bridge_verification.png`）がすべて `outputs/20261027-09-p2-spec01-uniform-hole-coords/results/` にあることを確認する。
2. `.gds` ファイル等のバイナリが `.gitignore` で除外されているか、`git status` で不要な巨大ファイルが含まれていないか確認する。
3. `outputs/20261027-09-p2-spec01-uniform-hole-coords/result.yaml` を完成させる（`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. タスクファイルに `status: completed`、`completed_at`、`outputs` を書いて、`tasks/done/` へ移動し、コミット＆プッシュする。
