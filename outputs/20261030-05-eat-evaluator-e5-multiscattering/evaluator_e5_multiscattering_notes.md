# E5 多重散乱系サロゲート評価機 技術ノート (`evaluator_e5_multiscattering`)

## 1. 手法の概要と物理定式化

本評価機は、GaN 短波長（$\lambda_0 = 440\text{ nm}, n_{\text{GaN}} = 2.40$）均一孔径フォトニック結晶スラブ共振器に対して、`eat/eval.py` の包絡線近似を一切流用せず、**2次元円柱多重散乱法（Foldy-Lax 理論）** に基づいて物理量を予測する独立サロゲートである。

### 1.1 スラブの 2D 有効屈折率化と Mie 散乱係数（$m = 0, \pm 1, \pm 2$）
1. 厚さ $t \in [140, 160]\text{ nm}$ の対称 GaN スラブ導波路の偶対称基本導波モード分散式
   $$u \tan u = w, \quad u = \frac{k_0 t}{2}\sqrt{n_{\text{GaN}}^2 - n_{\text{eff}}^2}, \quad w = \frac{k_0 t}{2}\sqrt{n_{\text{eff}}^2 - n_{\text{air}}^2}$$
   を二分法で解き、有効屈折率 $n_{\text{eff}}(\lambda, t)$ と垂直方向閉じ込め率 $\Gamma_z$、有効モード厚 $L_{z,\text{eff}}$ を得る（$t=150\text{ nm}, \lambda=440\text{ nm}$ で $n_{\text{eff}} \approx 2.138$）。
2. 各空気円孔（半径 $r_i$, 内部屈折率 $n_{\text{air}}=1.0$）を背景媒質 $n_{\text{eff}}$ 中の 2D 円柱散乱体として扱い、円筒ベッセル・ハンケル関数 $J_m, H_m^{(1)}$ を用いて角運動量 $m \in \{-2, -1, 0, 1, 2\}$ の Mie T 行列要素
   $$T_{i, m}(k_b) = -\frac{n_{\text{eff}} J_{\vert{}m\vert{}}'(k_b r_i) J_{\vert{}m\vert{}}(k_0 r_i) - n_{\text{air}} J_{\vert{}m\vert{}}(k_b r_i) J_{\vert{}m\vert{}}'(k_0 r_i)}{n_{\text{eff}} H_{\vert{}m\vert{}}^{(1)\prime}(k_b r_i) J_{\vert{}m\vert{}}(k_0 r_i) - n_{\text{air}} H_{\vert{}m\vert{}}^{(1)}(k_b r_i) J_{\vert{}m\vert{}}'(k_0 r_i)}$$
   を計算する。

### 1.2 包絡線重みによる代表孔集合への縮約手順
全孔（最大 $N_{\text{holes}} = 900$）を直接連立させると計算量が $\mathcal{O}(N^2)$〜$\mathcal{O}(N^3)$ となるため、以下の手順でモード局在コア領域の代表孔集合 $\mathcal{S}_{\text{rep}}$（既定 $N_{\text{rep}} = 37$ 孔、中心＋3リング相当）に縮約する：
1. 各孔 $i$ の最近接 6 孔までの平均距離 $d_i$ を算出し、外周部のメディアンから基準格子定数 $a_{\text{eff}}$ を推定する。
2. 局所格子歪み $\varepsilon_i = (d_i - a_{\text{eff}}) / a_{\text{eff}}$ と中心距離 $r_i = \|\mathbf{r}_i\|$ から、包絡線重み
   $$W_i = \exp\!\left(-\frac{r_i^2}{(3.25\,a_{\text{eff}})^2}\right)\bigl(1 + 1.8\,|\varepsilon_i|\bigr)$$
   を計算し、$W_i$ 上位 $N_{\text{rep}}$ 孔を $\mathcal{S}_{\text{rep}}$ として選択する。
3. **ロバスト MC 時の動的再選択**: $\sigma = 3\text{ nm}$ 外乱評価では、seed ごとに摂動後の孔座標・半径に対して `select_representative_holes()` を再実行し、摂動後の重み順序に基づいて $\mathcal{S}_{\text{rep}}^{(s)}$ を再選択する。

### 1.3 相互作用打ち切り Foldy-Lax 方程式とブロック緩和反復
代表孔集合 $\mathcal{S}_{\text{rep}}$ 上で、相互作用半径 $R_{\text{cut}} = 2.75\,a_{\text{eff}}$ 以内の孔ペア $(i, j)$ のみを結合させた Foldy-Lax 線形系を構築する。Graf の加法定理により孔間グリーン関数ブロックは
$$G_{im, jm'}(k_b) = w_{\text{cut}}(r_{ij})\,H_{m-m'}^{(1)}(k_b r_{ij})\,e^{-i(m-m')\phi_{ij}}$$
で与えられる。この疎ブロック系 $(I - T G)\mathbf{c} = \mathbf{b}$ を、Python 標準ライブラリのみによる減衰ブロック Gauss-Seidel 反復（緩和係数 $\omega = 0.58$, 14 反復）で解く。

### 1.4 共鳴探索・ライトコーン積分による損失分離・第2モード評価
- 散乱行列の最小特異値指標 $\sigma_{\min}(\lambda) = \|(I - TG)\mathbf{c}\|_2 / \|\mathbf{c}\|_2$ が極小となる波長を探索して基本共鳴 $\lambda_0$ を特定し、直交四重極パリティ励起から第2共鳴 $\lambda_1$ を求めて $Q_0/Q_1$ と $\Delta\lambda$ を算出する。
- 面外放射損失 $Q_{\text{vert}}^{-1}$ は、励起係数 $c_{i,m}$ が作る波数空間の遠方場パターン
  $$F(\mathbf{k}_\parallel) = \sum_{i \in \mathcal{S}_{\text{rep}}} \sum_{m=-2}^{2} c_{i,m}\,(-i)^m e^{im\theta_k} e^{-i\mathbf{k}_\parallel \cdot \mathbf{r}_i}$$
  をライトコーン内部（$|\mathbf{k}_\parallel| < k_0$）と導波帯で数値積分して分離する。面内損失 $Q_{\text{in}}^{-1}$ は $\mathcal{S}_{\text{rep}}$ 外縁への振幅漏れと外側クラッド孔リングのブラッグ減衰から算出し、$Q_{\text{ideal}} = (Q_{\text{in}}^{-1} + Q_{\text{vert}}^{-1})^{-1}$ を得る。

---

## 2. 既知の弱点と近似の限界

1. **相互作用半径の打ち切り（$R_{\text{cut}} = 2.75\,a_{\text{eff}}$）**:
   2D 自由空間ハンケル関数 $H_n^{(1)}(k_b r)$ は $r^{-1/2}$ でゆっくり減衰するため、急激な切断は人工的な回折極を生む。本実装では超ガウス窓 $w_{\text{cut}}(r) = \exp(-(r/R_{\text{cut}})^4)$ で滑らかに減衰させているが、長距離のコヒーレントな多重ブラッグ反射位相は直接解かれず、クラッドリング数による解析的ブラッグ減衰因子で補完している。
2. **代表孔集合への縮約の偏り（$N_{\text{rep}} = 37$）**:
   中心付近に局在する単一欠陥・チャープ包絡線モードには高い精度を持つ一方、外周リング（$r > 1000\text{ nm}$）に意図的な欠陥やリング共振器を配置した設計では、代表孔集合から漏れて局所モードを見落とす偏りがある。
3. **高 $Q$ 領域での線幅分解能**:
   反復法（14 回ブロック緩和）の打ち切り誤差と波長グリッドの離散化により、$\sigma_{\min}(\lambda)$ の直接的なローレンツ半値幅追跡だけでは $Q > 10^5$ の超高 $Q$ 差を分解しにくい。そのため、ライトコーン内のフーリエ積分比 $\eta_{\text{LC}}$ と局所ラプラシアン滑らかさを併用して $Q_{\text{vert}}$ の分解能を補っている。

---

## 3. 計算量の見積り

- **ハードゲート検査**: 孔座標を $x$ でソートしたスイープライン枝刈りにより、$N_{\text{holes}} = 400$ で約 $3\times 10^3$ ペア評価（約 $0.002\text{ s}$）。
- **1 構成あたりの Foldy-Lax 求解**: 代表孔 $N_{\text{rep}} = 37$、近傍ペア数 $\approx 180$、各ブロック $5\times 5$。1 波長あたりベッセル関数計算 180 回＋複素積和 $14 \times 370 \times 25 \approx 1.3\times 10^5$ 回（約 $0.012\text{ s}$）。基本モード 3 波長＋第2モード 1 波長＋ライトコーン積分で約 $0.06\text{ s}$。
- **全体実行時間（理想評価 1 回 ＋ MC 8 seeds）**: 合計 9 構成の評価で約 **$0.5\sim 0.8\text{ s}$ / 設計** であり、目標の 5 秒以内を十分に満たす。
