# 論文構造化ダイジェスト (`REF-09_Farjadpour2006_SubpixelSmoothing.summary.md`)

> **書誌情報**: Ardavan Farjadpour, David Roundy, Peter Bermel, Geoffrey W. Burr, John D. Joannopoulos & Steven G. Johnson, *"Improving accuracy by subpixel smoothing in the finite-difference time domain"*, **Optics Letters** Vol. 31, Issue 20, pp. 2972–2974 (15 October 2006). DOI: `10.1364/OL.31.002972`
> **対象原典**: 査読論文 (`[E2]` 数値計算アルゴリズム・PyMeep標準搭載理論)
> **作成主体**: Antigravity (分類 A-1: 論文テキスト・数値計算理論の構造化ダイジェスト)

---

## 1. 研究概要と達成性能ベンチマーク `[E2]`

時間領域差分法（FDTD: Finite-Difference Time-Domain）において、境界面の階段状近似（staircasing error）によって解の収束次数が本来の2次 $O(\Delta x^2)$ から1次 $O(\Delta x)$ に劣化する問題を根本解決。
境界面法線ベクトルに基づく**異方性実効誘電率テンソル（Anisotropic subpixel permittivity tensor）**をグリッドセル内で定式化し、曲面や微細ギャップを含む誘電体構造でも厳密な2次収束を回復。
本アルゴリズムは、オープンソースFDTDソルバー **Meep** のコア機能（`eps_averaging = True`）として完全実装されている。

| 指標 | 論文報告値 `[E2]` | 備考 |
| :--- | :--- | :--- |
| **誤差収束次数** | **厳密な2次収束 $O(\Delta x^2)$** | 単純階段近似や単純算術平均は1次収束 $O(\Delta x)$ |
| **周波数シフト誤差** | 従来の階段近似比で **1桁〜2桁低減** | 同一グリッド解像度において |
| **実装環境** | **Meep（PyMeep）標準機能** | `Simulation(eps_averaging=True)` |
| **適用限界** | 滑らかな誘電体境界面 | 界面が交差する鋭利な頂点（特異点）では注意が必要 |

---

## 2. 物理メカニズム・理論導出

### 2.1 界面境界条件の非対称性
誘電率 $\epsilon_1, \epsilon_2$ の境界において、電磁場の境界条件は方向によって異なる：
1. **界面に平行な電界成分 $E_\parallel$**: 連続であるため、実効誘電率は**算術平均（Arithmetic mean）**に従う：
   $$\epsilon_\parallel = \langle \epsilon \rangle = f \epsilon_1 + (1-f) \epsilon_2$$
2. **界面に垂直な電束密度成分 $D_\perp$**: 連続であるため、実効誘電率は**調和平均（Harmonic mean）**に従う：
   $$\epsilon_\perp^{-1} = \langle \epsilon^{-1} \rangle = f \epsilon_1^{-1} + (1-f) \epsilon_2^{-1}$$

単一のグリッドセルが境界面を含む場合、等方的なスカラー誘電率として算術平均や調和平均のどちらか一方を代入すると、必ず一方の境界条件が破綻し、収束次数が1次（$O(\Delta x)$）に落ちる。

### 2.2 異方性サブピクセル誘電率テンソル
Farjadpourらは、グリッドセル内の局所的な界面単位法線ベクトル $\mathbf{n}$ を用いて射影テンソル $P = \mathbf{n}\mathbf{n}^T$ を定義し、実効逆誘電率テンソル $\boldsymbol{\epsilon}_{\text{eff}}^{-1}$ を次のように構成した：

$$\boldsymbol{\epsilon}_{\text{eff}}^{-1} = P \langle \epsilon^{-1} \rangle + (I - P) \langle \epsilon \rangle^{-1}$$

- 法線方向 $\mathbf{n}$ に沿った成分には調和平均 $\langle \epsilon^{-1} \rangle$ が作用。
- 接線平面 $(I - P)$ に沿った成分には算術平均の逆数 $\langle \epsilon \rangle^{-1}$ が作用。
これにより、電界・電束密度の両方の境界条件がグリッドレベルで同時に満足され、空間ステップ $\Delta x \to 0$ において周波数誤差が $(\Delta x)^2$ に比例して高速収束する。

---

## 3. 本研究室プロジェクト（P0フェーズ課題）への直接の処方箋

### 3.1 現状コードの警告点（`research_policy.md` §4.2 参照）
本研究室の日常シミュレーションコード `simulation/my_mp_setup.py` では、現在：
```python
sim = mp.Simulation(..., eps_averaging=False)
```
と設定されている。
- Meep の長さ単位は $1\ \mu\text{m}$。
- `res=55`（格子 $18.2\text{ nm}$）や `res=80`（格子 $12.5\text{ nm}$）において、ボウタイギャップ $g = 4.5\text{--}9\text{ nm}$ は **1格子未満** である。
- `eps_averaging=False` ではボウタイ先端が「完全に繋がっている（ギャップなし）」か「1グリッド分（12.5 nm）開いている」かの2値（階段状）でしか表現されず、**ギャップ依存性や特異点電界増強が一切解像されていない**。

### 3.2 P0課題（ボウタイギャップ解像）の解決手順
1. **サブピクセルスムージングの有効化**:
   - `eps_averaging = True` を有効化する。
   - セル内に界面法線が定義され、1格子未満のギャップ（4.5 nm）でも調和平均を介して実効的な容量性結合（ギャップ効果）が滑らかに評価されるようになる。
2. **鋭利な頂点（Corner）の正則化**:
   - 論文中で指摘されている通り、ボウタイの先端（頂点）は法線 $\mathbf{n}$ が一意に定まらない特異点である。
   - 形状生成関数（`my_geometry.py`）において、先端にわずかな丸め半径 $r_{\text{tip}} \sim 1\text{ nm}$ を明示的に与えることで、法線の特異性を正則化し、サブピクセルスムージングの2次収束性を完全に引き出す。
3. **収束テストの手順**:
   - `res = 55, 80, 120, 160, 200` の各解像度において、共振周波数 $f$ と $Q$ 値が $(\Delta x)^2$ に沿って直線的に収束することを確認する（P0完了条件）。
