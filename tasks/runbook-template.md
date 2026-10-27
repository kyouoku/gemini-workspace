# 手順書：<タスク名>

## 目的

（何を計算し、何が分かれば成功か。`research_policy.md` の対応箇所を明記）

## 実行環境

- マシン / OS：（例: HP Z840 ワークステーション WSL Ubuntu / ローカル Windows）
- 言語・Conda環境：（例: Conda環境 `pmp`、Python 3.10、PyMeep 1.24.0）
- 追加ライブラリ：（無ければ「なし」。ある場合は名前・バージョン・導入コマンド）
- 想定実行時間 / メモリ：（例: 20コアMPIで約15分 / 約8 GB）

## 手順

1. （コピペできるコマンドを番号付きで書く。ログ保存のため `2>&1 | tee sim_runs/<タスク名>/run.log` 等を推奨）
2. …

## 出す必要がある成果物

| ファイル名 | 形式 | 中身 | 置き場所 |
|---|---|---|---|
| `summary.csv` | CSV |  | `sim_runs/<タスク名>/results/` |

## 簡易チェック基準（実行直後の確認）

- （例: `sim_runs/<タスク名>/results/summary.csv` が生成されており、NaN や空行がないこと）
- （例: 共振周波数 `freq` が `0.55〜0.75` の範囲にあり、Harminv `error` が `1e-3` 以下であること）

## エラーが出たとき

1. 画面に出たエラー全文を `sim_runs/<タスク名>/error.log` に保存する。
2. MPI実行等で `error.log` が長大（数百行以上）な場合は、ミュー（`gemini` タスク）に渡せるよう `tail -n 100 sim_runs/<タスク名>/error.log > sim_runs/<タスク名>/error_excerpt.log` で末尾の Traceback 部分を切り出す（5KB以内）。
3. `sim_runs/<タスク名>/result.yaml` にエラーの要約（いつ・どの手順で・何が起きたか）を書く（`result.yaml` に `status` は書かない）。人間タスクファイルは `status: error` にして `human_tasks/doing/` に残したままにする。
4. コードは自分で直さないのが原則。直した場合は、変更点を `sim_runs/<タスク名>/result.yaml` に必ず記録する。
5. 修正は新しい `gemini` タスク（パターン G-5：コード修正、`tasks/ready/` に起票し `input.files` に `sim_runs/<タスク名>/run.py` と `sim_runs/<タスク名>/error_excerpt.log` を指定）として起票するか Antigravity に依頼する。修正版が用意されたら、この手順書の手順から再実行する。

## 計算が途中で止まったとき

1. 途中までの出力ファイルとチェックポイントファイルは消さずに残す（ただし大容量のチェックポイントは Git にはコミットしない）。
2. `sim_runs/<タスク名>/result.yaml` に進捗（どこまで進んだか、チェックポイントの状態）を書き、人間タスクファイルの `status` を `partial` にして `human_tasks/doing/` に残す。
3. 再開方法：（チェックポイントから再開する手順をここに書く。再開できない場合は「最初から再実行」。解像度やパラメータを変えて軽くする等の判断が必要なら、`sim_runs/<タスク名>/result.yaml` にその旨を書いて相談する）

## 終わったら

1. 成果物（`summary.csv` や主要プロット `.png`）がすべて `sim_runs/<タスク名>/results/` にあることを確認する。
2. 一時的な大容量ファイル（`*.h5`、`*checkpoint*`、巨大な生ログ等）が削除またはローカル退避されていることを確認する（`git status` で不要な巨大ファイルが含まれていないか確認）。
3. `sim_runs/<タスク名>/result.yaml` を完成させる（`task: human_tasks/done/<人間タスク名>.yaml`、`executor: human`、`assignee: user`、`artifacts`、`environment`、`duration`、`summary`。`status` は書かない）。
4. 人間タスクファイルに `status: completed`、`completed_at`、`outputs: sim_runs/<タスク名>/results/` を書いて、`human_tasks/doing/` から `human_tasks/done/` へ移動し、コミット＆プッシュする。
