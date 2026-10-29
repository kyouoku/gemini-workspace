# `gemini-workspace` 用 EAT (Evolving Agent Teams) タスクパッケージ

本ディレクトリは、[`TODO.md`](../TODO.md) §0 の **GaN 短波長マイクロ発振器（$\lambda_0 = 440\text{ nm}, n_{\text{GaN}} = 2.40$、ボウタイ排除・均一孔径・ノイズロバスト穴位置最適化）** に対して、**Evolving Agent Teams (EAT)** をそのまま走らせるためのタスク仕様・評価ハーネス一式です。

> [!NOTE]
> 既存の `tasks/`・`human_tasks/`・`simulation/`・`TODO.md`・`WORKFLOW.md` は一切変更せず、独立した `eat/` 空間内で安全に反復進化を回せます。EAT で発見された高スコア構造（`eat/candidate/cavity_design.py`）を、`sim_runs/` や `simulation/my_geometry.py` へ昇格統合できます。

---

## 1. 2段階評価バックエンド (`EAT_EVAL_BACKEND`)

1. **`surrogate` モード（デフォルト・ローカル高速探索：約 0.5〜1.5 秒/回）**:
   - Python 標準ライブラリのみで動作し、以下を厳密に一括評価します：
     - **加工制約ゲート（違反時は即 `SCORE: 0`）**: 均一円孔径 $2r_0 \ge 60\text{ nm}$、全孔ペア間の最小壁厚 $w_{\min} \ge 40\text{ nm}$、素子外径 $D_{\text{device}} \le 5.0\ \mu\text{m}$、スラブ厚 $t \in [140, 160]\text{ nm}$。
     - **包絡線固有モード ＆ 波数空間ライトコーン漏洩 ($|\mathbf{k}_\parallel| < k_0$) 計算**: $Q_{\text{ideal}}, V_m, Q_0/Q_1, \Delta\lambda, \Gamma_{\text{GaN}}$ を算出。
     - **$\sigma = 3.0\text{ nm}$ モンテカルロ外乱テスト**: 孔位置・孔径ガウス誤差下での $Q_{\text{robust}}$ 維持率、$|\Delta V_m/V_m|$、モード重心ドリフトを評価。
2. **`wsl_pmp` モード（HP Z840 `pmp` 環境での本番 PyMeep / MPB 評価）**:
   - 環境変数 `EAT_EVAL_BACKEND=wsl_pmp` を設定すると、`conda` 環境 `pmp` 上で `eat/candidate/run_fdtd_eval.py` を駆動して本番 FDTD / MPB スコアを計測します。

---

## 2. 使い方

### ベースライン評価の確認
```powershell
& "..\eat-antigravity\scripts\run_py.cmd" scripts/eat_ctl.py --repo "." eval
```

### Antigravity チャットからの EAT 起動プロンプト例
> 「`gemini-workspace` で EAT を起動して、`eat/candidate/cavity_design.py` の GaN 440nm 共振器スコアを最大化して。最大 10 イテレーション、最大チーム人数 3 人で進めて」
