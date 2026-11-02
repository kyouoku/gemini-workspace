# GaN短波長均一孔マイクロオシレータにおけるモード体積局在（$V_m \in [1.5, 5.0]$）と順序統計ロバスト高$Q$の両立理論およびアンザッツ導出

対象系は $\lambda_0 = 440\text{ nm}$、屈折率 $n_{\text{GaN}} = 2.40$、スラブ厚 $t = 150.0\text{ nm}$、均一円孔半径 $r_0 \ge 30.0\text{ nm}$（直径 $2r_0 \ge 60.0\text{ nm}$）、最小誘電体壁厚 $w_{\min} \ge 40.0\text{ nm}$（推奨 $\ge 50.0\text{ nm}$）を満たす三角格子フォトニック結晶マイクロ共振器である。本稿では、Epoch 2（`surrogate_v3`, 3D FDTD 順位相関 $\rho_S = 0.90$）で顕在化した **「$V_m \approx 23\,(\lambda_0/n)^3$ の広域断熱チャープ局所解」** と **「$V_m \approx 3.62\,(\lambda_0/n)^3$・低$Q$（$Q_{\text{ideal}} \approx 112$）の急峻コンパクトテーパ解」** のパレート障壁、ならびに **「12孔順序統計クリフ」** を同時に打破する数理設計則を導出する。

---

## 1. モード体積 $V_m \in [1.5, 5.0]\,(\lambda_0/n)^3$ と高 $Q$ の両立条件

### 1.1 2次元バンド端包絡線方程式とフーリエ不確定性パレート障壁の起源

無摂動三角格子の格子ベクトルを $\mathbf{a}_1 = a(1,0)$, $\mathbf{a}_2 = a(1/2, \sqrt{3}/2)$ とすると、第1ブリルアンゾーン（BZ）の対称点波数は以下で与えられる：

$$\vert{}\mathbf{M}\vert{} = \frac{2\pi}{\sqrt{3}a}, \qquad \vert{}\mathbf{K}\vert{} = \frac{4\pi}{3a}, \qquad k_0 = \frac{2\pi}{\lambda_0} \approx 0.014280\text{ nm}^{-1}$$

$a \in [192, 197]\text{ nm}$ において $\vert{}\mathbf{M}\vert{} \approx 0.01842\text{--}0.01885\text{ nm}^{-1} > k_0$、$\vert{}\mathbf{K}\vert{} \approx 0.02126\text{--}0.02176\text{ nm}^{-1} > k_0$ であり、バンド端からライトコーン境界 $\vert{}\mathbf{k}_\parallel\vert{} = k_0$ までの波数マージンは特に $\Gamma\text{--}M$ 方向で最小となる：

$$\Delta k_M = \vert{}\mathbf{M}\vert{} - k_0 \approx 0.00414\text{--}0.00457\text{ nm}^{-1}, \qquad \Delta k_K = \vert{}\mathbf{K}\vert{} - k_0 \approx 0.00698\text{--}0.00748\text{ nm}^{-1}$$

各孔位置 $\mathbf{r}_i^{(0)}$ に対して緩やかな面内変位場 $\mathbf{u}(\mathbf{r}) = u_r(r,\theta)\hat{\mathbf{r}}$ を与えたとき、ブロッホ基本モードの電場 $\mathbf{E}_\parallel(\mathbf{r}) = \sum_{j=1}^6 \mathbf{e}_j \psi(\mathbf{r}) e^{i\mathbf{k}_{B,j}\cdot\mathbf{r}}$ の包絡線 $\psi(\mathbf{r})$ は有効質量近似下の2次元 Helmholtz / Schrödinger 型包絡線方程式に従う：

$$\left[ -\frac{1}{2m_{\text{eff}}} \nabla_\parallel^2 + V_{\text{eff}}(\mathbf{r}) \right] \psi(\mathbf{r}) = \Delta \omega_0 \, \psi(\mathbf{r})$$

ここで有効閉じ込めポテンシャル $V_{\text{eff}}(\mathbf{r})$ は、局所的な格子膨張ひずみ（空孔希薄化による実効誘電率上昇）と半径方向シフトによるブラッグ位相整合バリアの和として記述される：

$$V_{\text{eff}}(r,\theta) = -\alpha_{\text{shift}} u_r(r,\theta) + \beta_{\text{strain}} \left(\frac{\partial u_r}{\partial r} + \frac{u_r}{r} - \bar{\varepsilon}_{\text{core}}\right)^2$$

このとき、規格化モード体積 $\tilde{V}_m \equiv V_m / (\lambda_0 / n_{\text{GaN}})^3$ と垂直放射損失率 $\gamma_{\text{rad}} \propto Q_{\text{rad}}^{-1}$ はそれぞれ実空間および運動量空間（2D FFT ライトコーン積分）の汎関数として決まる：

$$\tilde{V}_m = \frac{t_{\text{eff}}}{\eta_{\text{GaN}}(\lambda_0/n_{\text{GaN}})^3} A_{\text{eff}}, \qquad A_{\text{eff}} = \frac{\int_{\mathbb{R}^2} \vert{}\psi(\mathbf{r})\vert{}^2 \, d^2r}{\max_{\mathbf{r}} \vert{}\psi(\mathbf{r})\vert{}^2}$$

$$Q_{\text{rad}}^{-1} \propto \int_{\vert{}\mathbf{k}_\parallel\vert{} < k_0} W_{\text{pol}}(\mathbf{k}_\parallel) \left\vert{} \sum_{j=1}^6 c_j \hat{\psi}(\mathbf{k}_\parallel - \mathbf{k}_{B,j}) \right\vert{}^2 d^2k_\parallel$$

ここで円対称包絡線 $\psi(r)$ に対する2次元フーリエ変換（0次 Hankel 変換）は

$$\hat{\psi}(q) = 2\pi \int_0^\infty \psi(r) J_0(qr) r \, dr, \qquad q = \vert{}\mathbf{k}_\parallel - \mathbf{k}_{B,j}\vert{} \in [q_{\min}, q_{\max}], \quad q_{\min} = \Delta k_M$$

である。単一スケールのガウス包絡線 $\psi(r) = \exp(-r^2 / (2\sigma_{\text{env}}^2))$ を仮定すると、$A_{\text{eff}} = \pi \sigma_{\text{env}}^2$ かつ $\hat{\psi}(q) = 2\pi \sigma_{\text{env}}^2 \exp(-\sigma_{\text{env}}^2 q^2 / 2)$ となり、以下の背反が生じる：

1. **広域スーパーガウス領域（現行チャンピオン $\sigma_d = 502\text{ nm}, p = 1.521$）**：
   $u_r(r)$ の裾野が $r \approx 1500\text{ nm}$ まで残存するため、ポテンシャル井戸が浅い皿状に広がり $\sigma_{\text{env}} \approx 650\text{ nm}$ となる。このとき $\sigma_{\text{env}} \Delta k_M \approx 2.7 \gg 1$ によりライトコーン漏れは抑制され $Q_{\text{ideal}} = 1980.8$ を得るが、$\tilde{V}_m = 22.96 \gg 5.0$ となり体積報酬係数 $f_{vm} \approx 5.0 / 22.96 = 0.218$ の大ペナルティを受ける。
2. **単一コンパクト3次テーパ領域（Iteration 12 コンパクト候補）**：
   $\tilde{V}_m \in [1.5, 5.0]$ を満たすには $A_{\text{eff}} \in [0.045, 0.150]\ \mu\text{m}^2$、すなわち実効コア包絡線幅を $\sigma_{\text{core}} \in [190, 310]\text{ nm} \approx [1.0a, 1.6a]$ に絞る必要がある。しかし単一スケールのコンパクト多項式で $\max(u_r) \approx 36.7\text{ nm}$ に留めた場合、①バンドギャップ内への周波数引き込み不足により面内ブラッグ反射が弱く、②境界での高次導関数不連続が $\hat{\psi}(q) \propto q^{-3}$ の代数的裾野をライトコーン領域 $q \in [\Delta k_M, k_B + k_0]$ に生み出すため、$Q_{\text{ideal}} \approx 111.7$ に崩壊する。

---

### 1.2 2スケール（Bichromatic）アポダイズド包絡線によるライトコーン相殺条件

上記パレート障壁を解く鍵は、**「モード体積 $A_{\text{eff}}$ は原点近傍のピーク強度 $\max\vert{}\psi(0)\vert{}^2$（コア曲率）で決まる一方、ライトコーン放射 $\hat{\psi}(q)$ は $q \in [\Delta k_M, \Delta k_K + k_0]$ における振動積分の相殺で決まる」** という自由度の分離にある。

包絡線 $\psi(r)$ を、急峻なコア局在成分 $\psi_1(r)$（幅 $\sigma_1 \approx 220\text{--}280\text{ nm}$）と、中間ブラッグ位相整合ハロー成分 $\psi_2(r)$（幅 $\sigma_2 \approx 480\text{--}560\text{ nm}$）の2スケール重ね合わせとして構成する：

$$\psi(r) = \psi_1(r) + \eta_{\text{halo}} \psi_2(r) = e^{-r^2/(2\sigma_1^2)} + \eta_{\text{halo}} \left(1 - \frac{r^2}{2\sigma_2^2}\right) e^{-r^2/(2\sigma_2^2)}$$

このとき Hankel 変換は解析的に求まる：

$$\hat{\psi}(q) = 2\pi \sigma_1^2 e^{-\sigma_1^2 q^2 / 2} + 2\pi \eta_{\text{halo}} \sigma_2^2 \left(\frac{\sigma_2^2 q^2}{2}\right) e^{-\sigma_2^2 q^2 / 2}$$

ライトコーン最近接波数 $q = q_{\text{LC}} \approx \Delta k_M \approx 0.0043\text{ nm}^{-1}$ の近傍において、第1項のコア局在成分が持つ高波数裾野を第2項（または $C^2$ コンパクト打ち切り窓の負サイドローブ）で相殺・減衰させつつ、原点ピーク強度 $\psi(0) = 1 + \eta_{\text{halo}}$ を高めることで、実効モード面積 $A_{\text{eff}}$ は以下の通り縮小する：

$$A_{\text{eff}} = \frac{2\pi \int_0^\infty \vert{}\psi(r)\vert{}^2 r \, dr}{\vert{}\psi(0)\vert{}^2} = \pi \sigma_1^2 \frac{1 + \frac{2\eta_{\text{halo}} \sigma_2^4}{(\sigma_1^2 + \sigma_2^2)^2} + \frac{\eta_{\text{halo}}^2 \sigma_2^2}{2\sigma_1^2}}{(1 + \eta_{\text{halo}})^2}$$

$\sigma_1 \approx 240\text{ nm}$, $\sigma_2 \approx 510\text{ nm}$, $\eta_{\text{halo}} \approx 0.35$ において $A_{\text{eff}} \approx 1.12 \pi \sigma_1^2 \approx 0.20\ \mu\text{m}^2$ となり、目標モード体積領域 $\tilde{V}_m \in [1.5, 5.0]$（予測値 $\tilde{V}_m \approx 3.4\text{--}4.8$ **`[E3:未検算]`**）に収まりながら、ブラッグ反射に必要なピーク変位 $\max(u_r) \in [65.0, 69.0]\text{ nm}$ を維持できる。

これを実現するハイブリッド変位場 $u_r(r)$ の3段結合関数形を以下のように導出する：

$$u_r(r) = \left[ A_{\text{core}} \frac{r}{\sigma_1} \exp\!\left(-\left(\frac{r}{\sigma_1}\right)^{p_1}\right) + A_{\text{halo}} \left(\frac{r}{\sigma_2}\right)^2 \exp\!\left(-\left(\frac{r}{\sigma_2}\right)^{p_2}\right) \right] W_{C^2}(r; R_{\text{tap}}, R_{\text{cut}})$$

ここで外側アポダイゼーション窓 $W_{C^2}(r; R_{\text{tap}}, R_{\text{cut}})$ は $r \le R_{\text{tap}}$ で $1$、$r \ge R_{\text{cut}}$ で厳密に $0$（無摂動ブラッグ鏡クラッド）、遷移区間 $\xi = (r - R_{\text{tap}}) / (R_{\text{cut}} - R_{\text{tap}}) \in (0, 1)$ で $C^2$ 連続（2階導関数までゼロ接続）を満たす Wendland 多項式または4乗余弦窓とする：

$$W_{C^2}(\xi) = (1 - \xi^2)^3 \quad \text{または} \quad \cos^4\!\left(\frac{\pi \xi}{2}\right)$$

$W_{C^2}(1) = W_{C^2}'(1) = W_{C^2}''(1) = 0$ により、打ち切り半径 $R_{\text{cut}} \approx 1100\text{--}1200\text{ nm}$ でのステップ不連続に起因する Gibbs ライトコーン散乱（$\propto q^{-2}$）が完全に消滅し、同時に外周領域 $r \in [R_{\text{cut}}, R_{\max}]$（$R_{\max} \le 1640\text{ nm}$）の3〜4リングが純粋な周期ブラッグ反射鏡として機能するため、外周へのモード漏洩と $\tilde{V}_m$ の膨張が遮断される。

---

## 2. 多リング変位ピン止め（順序統計クリフの解消）と重心安定化

### 2.1 ガウス位置外乱下の極値順序統計とクリフ回避則

製造誤差として各孔に独立な2次元ガウス位置外乱 $\boldsymbol{\delta}_i \sim \mathcal{N}(\mathbf{0}, \sigma^2 \mathbf{I}_2)$（$\sigma = 3.0\text{ nm}$）が印加されたとき、動径方向変位の摂動成分 $\delta r_i = \boldsymbol{\delta}_i \cdot \hat{\mathbf{r}}_i$ は近似的に標準正規分布 $\delta r_i \sim \mathcal{N}(0, \sigma^2)$ に従う。

ピーク変位近傍に $M$ 個の孔が存在し、それらの公称変位が $u_{\text{nom}}$ で揃っている場合、摂動後のサンプル最大変位 $U_{\max} = \max_{1 \le i \le M} (u_{\text{nom}} + \delta r_i)$ の期待値および分位点 $q_\alpha$ は正規順序統計量により以下で与えられる：

$$\mathbb{E}[U_{\max}] = u_{\text{nom}} + \sigma \, \mu_M, \qquad \mu_M \approx \sqrt{2\ln M} - \frac{\ln(4\pi\ln M) - 2\gamma_{\text{E}}}{2\sqrt{2\ln M}}$$

$$Q_\alpha(U_{\max}) = u_{\text{nom}} + \sigma \, \Phi^{-1}\!\left(\alpha^{1/M}\right)$$

ここで $\gamma_{\text{E}} \approx 0.5772$ はオイラー定数、$\Phi^{-1}$ は標準正規分布の逆累積分布関数である。具体的に $\sigma = 3.0\text{ nm}$ に対して計算すると：
- $M = 12$（第2・第3リングのみがピークを担う場合）：期待バイアス $\sigma \mu_{12} = +4.89\text{ nm}$、上側85%点 $+6.72\text{ nm}$。
- $M = 24$（第1〜第4リングにフラットトップを拡張した場合）：期待バイアス $\sigma \mu_{24} = +5.85\text{ nm}$、上側85%点 $+7.56\text{ nm}$。

Epoch 2 評価機において、共振器の崩壊クリフが $u_{\text{cliff}} \approx 73.1\text{ nm}$（安全上限 $u_{\text{safe}} \approx 71.5\text{ nm}$）に存在するため、公称最大変位 $u_{\text{top}}$ は以下の **順序統計安全マージン不等式** を満たさねばならない：

$$u_{\text{top}} \le u_{\text{cliff}} - \sigma \, \Phi^{-1}\!\left(0.50^{1/M}\right) \implies u_{\text{top}} \in [64.5, 67.5]\text{ nm} \quad (M \in [18, 30])$$

### 2.2 フラットトップ多リングピン止めによる実効バネ定数強化と重心ドリフト抑制

公称ピークを上記安全窓 $u_{\text{top}} \approx 66.5\text{--}67.2\text{ nm}$ にクランプした上で、単一リングではなく複数リング $r \in [a, 2.7a]$（Shell 1: $r=a$ の6孔、Shell 2: $r=\sqrt{3}a$ の6孔、Shell 3: $r=2a$ の6孔、Shell 4: $r=\sqrt{7}a$ の12孔、計30孔）にわたって平坦頂部（フラットトップ：$u_r'(r) \approx 0$）を形成する。

外乱 $\boldsymbol{\delta}_i$ による基本モードの双極子摂動（重心ドリフト $\mathbf{r}_{\text{cm}}$）は、1次摂動論より各孔のポテンシャル勾配寄与のベクトル和と中心復元バネ定数 $k_{\text{spring}}$ の比で表される：

$$\mathbf{r}_{\text{cm}} \approx \frac{1}{k_{\text{spring}}} \sum_{i=1}^N w_i \left( u_r'(r_i) \delta r_i + \frac{u_r(r_i)}{r_i} \delta r_i \right) \hat{\mathbf{r}}_i, \qquad k_{\text{spring}} = \left. \frac{\partial^2 V_{\text{eff}}}{\partial r^2} \right\vert{}_{r \to 0}$$

この式から、重心ドリフト $\mathbb{E}[r_{\text{cm}}/a]$ を最小化する2つの設計則が導かれる：
1. **最内周（$r \le a$）の急峻な立ち上がりによる $k_{\text{spring}}$ 最大化**：
   原点から第1リング（$r = a$）にかけて $u_r(r)$ を急峻に立ち上げ（$u_r(a) / u_{\text{top}} \ge 0.90$）、中心孔と第1リング間の誘電体ポテンシャル曲率 $k_{\text{spring}}$ を増大させることで、分母を大きくしてドリフトを抑える。
2. **高電場強度リング（$r \in [a, 2.2a]$）における勾配消去（$u_r'(r_i) \approx 0$）と多リング分散**：
   モード電場強度 $w_i = \vert{}\psi(\mathbf{r}_i)\vert{}^2$ が最大となる第1〜第3リング（18孔）および第4リング（12孔）で動径微係数 $u_r'(r_i) \approx 0$ のフラットトップにすることで、上式の勾配雑音項 $u_r'(r_i)\delta r_i$ を消去する。結果として有効ピン止め孔数が $M_{\text{eff}} \approx 12 \to 28$ へ拡大し、重心ドリフトは $\mathbb{E}[r_{\text{cm}}/a] \propto (k_{\text{spring}} \sqrt{M_{\text{eff}}})^{-1}$ に従って $0.394 \to 0.22\text{--}0.30$ **`[E3:未検算]`** へ低減される。

---

### 2.3 $C_{6v}$ 対称角度高調波 $\cos(6\theta)$ 変調のバンド端結合と最小壁厚 $w_{\min}$ 解析

$C_{6v}$ 点群対称性を厳密に保存する最低次の角度高調波変調を導入する：

$$u_r(r, \theta) = u_{\text{rad}}(r) \left[ 1 + \epsilon_6 \, g_6(r) \cos(6\theta) \right], \qquad g_6(r) = \left(\frac{r}{\sigma_6}\right)^2 \exp\!\left(1 - \left(\frac{r}{\sigma_6}\right)^2\right)$$

三角格子の離散孔座標 $(r_k, \theta_{k,m})$ において、$\cos(6\theta)$ は各リング上で以下の厳密な代数的値をとる：
- **$\Gamma\text{--}K$ 軸上リング**（Shell 1: $r=a$, Shell 3: $r=2a$, Shell 5: $r=3a$；$\theta = n\pi/3$）：$\cos(6\theta) = +1$
- **$\Gamma\text{--}M$ 軸上リング**（Shell 2: $r=\sqrt{3}a$, Shell 6: $r=2\sqrt{3}a$；$\theta = \pi/6 + n\pi/3$）：$\cos(6\theta) = -1$
- **第4リング**（Shell 4: $r=\sqrt{7}a$, 12孔；$\theta = \pm\arctan(\sqrt{3}/5) + n\pi/3$）：$\cos(6\theta) = -11/14 \approx -0.7857$

ここで負の六重極係数 $\epsilon_6 \in [-0.035, -0.015] < 0$ を選ぶと、以下の3つの物理的利点が同時に得られる：
1. **異方性ライトコーン漏洩の補償**：ライトコーン境界に最も近い $\Gamma\text{--}M$ 方向（Shell 2, $\cos 6\theta = -1$）の変位が $(1 + \vert{}\epsilon_6\vert{}g_6)$ 倍に増強され、$\Gamma\text{--}M$ 方向のブラッグ反射障壁が深まる。
2. **離散リング間の完全フラットトップ等化**：単峰性の $u_{\text{rad}}(r)$ では Shell 3（$r=2a$）が最大になり Shell 2（$r=\sqrt{3}a$）と Shell 4（$r=\sqrt{7}a$）がやや低くなるが、$\epsilon_6 < 0$ により Shell 3 が $(1 - \vert{}\epsilon_6\vert{}g_6)$ 倍に抑制され、Shell 2 と Shell 4 が引き上げられるため、Shell 1〜4 の計30孔の離散変位値が均一なプラトーに整列する。
3. **最小誘電体壁厚 $w_{\min}$ の拡大**：
   外向き変位が減衰する領域（$\partial u_r/\partial r < 0$）において、最近接孔間距離 $d_{ij} = \Vert{}\mathbf{r}_i - \mathbf{r}_j\Vert{}$ が最も縮むのは動径方向に直列に並ぶ $\Gamma\text{--}K$ 軸上の隣接ペア（距離 $a + u_r((k+1)a, 0) - u_r(ka, 0)$）である。$\epsilon_6 < 0$ は $\Gamma\text{--}K$ 軸上（$\cos 6\theta = +1$）のピーク変位振幅を $(1 - \vert{}\epsilon_6\vert{}g_6)$ 倍に緩和するため、動径方向の最大圧縮勾配 $\vert{}\partial u_r/\partial r\vert{}_{\max}$ が減少し、最小壁厚の下界は次式で保証される：

$$w_{\min} = \min_{i \neq j}\Vert{}\mathbf{r}_i - \mathbf{r}_j\Vert{} - 2r_0 \ge a\left(1 - \left\vert{}\frac{\partial u_{\text{rad}}}{\partial r}\right\vert{}_{\max}(1 - \vert{}\epsilon_6\vert{})\right) - 2r_0$$

本設計パラメータ範囲（$a \in [192.5, 196.0]\text{ nm}$, $r_0 \in [38.8, 39.1]\text{ nm}$, $\vert{}\partial u_r/\partial r\vert{}_{\max} \le 0.16$）では $w_{\min} \in [85.0, 98.0]\text{ nm} \gg 50.0\text{ nm} \ge 40.0\text{ nm}$ が幾何学的に100%保証される。

---

## 3. Iteration 14 検証用構造化仮説（`HYPOTHESES.jsonl` 追記用）

```json
{"id": "H_muse_01", "iter": 14, "eval_epoch": 2, "status": "proposed", "claim": "A flat-top multi-ring radial displacement profile (locking Shells 1-4, M=30 holes in r in [a, 2.7a], near a stationary plateau u_top in [66.0, 67.5] nm) combined with a C^2 Wendland compact outer cutoff at R_cut=1120 nm eliminates the 12-hole extreme-value order-statistics cliff while cutting the outer envelope tail.", "prediction": "Under eat/eval.py (Epoch 2, surrogate_v3), build_ansatz_flat_top_hybrid achieves gate_ok=True with w_min >= 85 nm, improves disorder retention to Q_retention >= 0.60 [E3:未検算], lowers centroid drift to r_cm/a <= 0.30 [E3:未検算], and reduces mode volume to V_m <= 9.5 (lambda_0/n)^3 [E3:未検算].", "evidence": "Pending black-box probe evaluation via eat_ctl.py probe in Iteration 14; grounded in normal order-statistics bound E[max_{1..M} delta_r] + u_top < 73.1 nm and first-order dipole perturbation cancellation u_r'(r_i) -> 0 across core shells."}
{"id": "H_muse_02", "iter": 14, "eval_epoch": 2, "status": "proposed", "claim": "A bichromatic two-scale envelope combining a tight core pinning component (sigma_1=330 nm, p_1=1.75) with an intermediate Bragg phase-matching halo (sigma_2=520 nm, p_2=2.60) and a C^2 cos^4 outer cutoff at R_cut=1180 nm decouples peak core intensity (which sets V_m) from k-space light-cone leakage (|k_parallel| < k_0).", "prediction": "Under eat/eval.py (Epoch 2, surrogate_v3), build_ansatz_bichromatic_apodized brings mode volume into or near the target window V_m in [3.5, 6.5] (lambda_0/n)^3 [E3:未検算] (boosting f_vm by >3.2x [E3:未検算]) while maintaining Q_ideal >= 1200 [E3:未検算], Q_retention >= 0.50 [E3:未検算], and total SCORE >= 0.25 [E3:未検算].", "evidence": "Pending black-box probe evaluation via eat_ctl.py probe in Iteration 14; derived from 0th-order Hankel transform destructive sidelobe cancellation at q_min = |M| - k_0 = 0.0043 nm^-1."}
{"id": "H_muse_03", "iter": 14, "eval_epoch": 2, "status": "proposed", "claim": "Adding a localized C_6v-symmetric hexapole modulation epsilon_6 * g_6(r) * cos(6*theta) with epsilon_6 = -0.028 to an apodized radial chirp selectively enhances Gamma-M Bragg confinement (cos 6*theta = -1 on Shell 2) while reducing Gamma-K radial compression (cos 6*theta = +1 on Shell 3), equalizing discrete shell displacements across 24-30 core holes.", "prediction": "Under eat/eval.py (Epoch 2, surrogate_v3), build_ansatz_c6_multipole_pinned achieves w_min >= 92 nm [E3:未検算], reduces centroid drift r_cm/a by >= 15% relative to the isotropic super-gaussian baseline (to r_cm/a <= 0.33 [E3:未検算]), and achieves Q_robust >= 1150 [E3:未検算] with V_m <= 12.0 (lambda_0/n)^3 [E3:未検算].", "evidence": "Pending black-box probe evaluation via eat_ctl.py probe in Iteration 14; analytical hexagonal shell identity cos(6*theta) = +1 on Shells 1,3 and -1 on Shell 2, and -11/14 on Shell 4."}
```
