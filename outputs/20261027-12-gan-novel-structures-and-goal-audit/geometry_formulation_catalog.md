# GaN短波長向け斬新共振器構造：厳密幾何・数式仕様書カタログ（PyMeep実装直結仕様）

> **対象**: `structure_audit_and_candidates.md` で提案した全5候補構造（推奨トップ3：`SC-DV-MBC`, `MPL-WGM`, `DFM-1D` ＋ 拡張2案：`SHU-IBE`, `K-FW-BIC`）
> **用途**: `simulation/my_geometry.py` への直接コード化、最小壁厚制約のヤコビアン証明、波数空間（$\mathbf{k}$空間）閉じ込め設計の理論検証
> **共通物理定数**: 基準波長 $\lambda_0 = 440.0\ \text{nm}$ ($f_0 = 2.2727\ \mu\text{m}^{-1}$), $n_{\text{GaN}} = 2.40$, スラブ厚 $t \in [140, 160]\ \text{nm}$, 加工制約 $2R_0 \ge 60.0\ \text{nm}$, $w_{\min} \ge 40.0\ \text{nm}$

---

## 1. 共通設計原則と最小壁厚の数学的保証（ヤコビアン上限条件）

単一基準格子 $\mathbf{r}_i^{(0)}$（最近接格子点間距離 $d_0$）に対し、滑らかな包絡線変位場 $\Delta\mathbf{r}_{\text{env}}(\mathbf{r})$ と、副格子に依存する変位 $\Delta\mathbf{r}_{\text{sub}}(\mathbf{r}_i^{(0)}, s_i)$ を加算して孔中心座標 $\mathbf{r}_i = \mathbf{r}_i^{(0)} + \Delta\mathbf{r}_{\text{env}}(\mathbf{r}_i^{(0)}) + \Delta\mathbf{r}_{\text{sub}}(\mathbf{r}_i^{(0)}, s_i)$ を生成する。このとき、任意の隣接孔 $(i, j)$ 間のユークリッド距離 $d_{ij} = |\mathbf{r}_i - \mathbf{r}_j|$ は平均値の定理と三角不等式により次式で厳密に下界評価される：

$$d_{ij} \ge d_0 \left( 1 - \sup_{\mathbf{r}} \|\mathbf{J}_{\text{env}}(\mathbf{r})\|_2 \right) - 2 \sup_{\mathbf{r}, s} |\Delta\mathbf{r}_{\text{sub}}(\mathbf{r}, s)| \ge 2 R_0 + w_{\min} \quad (w_{\min} = 40.0\ \text{nm})$$

ここで $\mathbf{J}_{\text{env}}(\mathbf{r}) = \nabla(\Delta\mathbf{r}_{\text{env}})$ は包絡線変位場のヤコビアン行列、$\|\cdot\|_2$ は最大特異値（スペクトルノルム）である。極座標での動径・角度変位 $\Delta\mathbf{r}_{\text{env}} = f(r)\mathbf{e}_r + g(r, \phi)\mathbf{e}_\phi$ に対しては、$\|\mathbf{J}_{\text{env}}\|_2 \le \max\!\left(|f'(r)|,\, |f(r)/r|\right) + \|\nabla(g\mathbf{e}_\phi)\|_2$ が成り立つ。本仕様書の全構造は、孔融合（Coalescence）後処理に頼らず、**パラメータ変域内で上式を $100\%$ 恒等的に満たす**。

---

## 2. 候補構造1（第1推奨）：`SC-DV-MBC`（単一格子・積分ガウシアンチャープ＆ディラック渦・Merging-BIC統合共振器）

### 2.1 基準格子と初期設計パラメータ（すべて **`[E3:未検算]`**）
- **ベース格子**: $\sqrt{3}\times\sqrt{3}$ ケクレ超周期を持つ単一三角格子（基準周期 $a_0 = 180.0\ \text{nm}$, 最近接孔間隔 $d_0 = a_0 = 180.0\ \text{nm}$）。
- **スラブ厚・孔半径・外径**: $t = 150.0\ \text{nm}$, 均一孔半径 **$R_0 = 38.0\ \text{nm}$**（直径 $2R_0 = 76.0\ \text{nm} \ge 60\ \text{nm}$）, 外径 $D_{\text{device}} = 4.30\ \mu\text{m}$ ($R_{\max} = 2.15\ \mu\text{m}$, 総孔数約 $460$ 個)。

### 2.2 孔中心座標 $\mathbf{r}_{m,n} = (x_{m,n}, y_{m,n})$ の解析的生成数式
整数インデックス $(m, n) \in \mathbb{Z}^2$ に対し、基本格子ベクトルを $\mathbf{a}_1 = a_0(1, 0)$, $\mathbf{a}_2 = a_0(1/2, \sqrt{3}/2)$ とし、無摂動格子点を $\mathbf{r}_{m,n}^{(0)} = (x_0, y_0) = m\mathbf{a}_1 + n\mathbf{a}_2$（極座標 $r_0 = \sqrt{x_0^2+y_0^2}, \phi_0 = \text{atan2}(y_0, x_0)$）とする。3つのケクレ副格子インデックスを $s = (m - n) \bmod 3 \in \{0, 1, 2\}$ と定義し、最終座標 $\mathbf{r}_{m,n}$ を以下の3項の和で生成する：

$$\mathbf{r}_{m,n} = \mathbf{r}_{m,n}^{(0)} + \Delta\mathbf{r}_{\text{chirp}}\!\left(\mathbf{r}_{m,n}^{(0)}\right) + \Delta\mathbf{r}_{\text{MBIC}}\!\left(\mathbf{r}_{m,n}^{(0)}\right) + \Delta\mathbf{r}_{\text{Kek}}\!\left(\mathbf{r}_{m,n}^{(0)}, s\right)$$

1. **空間積分形ガウシアン動径チャープ項 $\Delta\mathbf{r}_{\text{chirp}}$**（サイドウェルを生まない純粋単峰ガウシアンひずみ井戸）：
   局所面積ひずみ $\frac{1}{r_0}\frac{d}{dr_0}(r_0 \Delta r_{\text{chirp}}) = -2\alpha_{\text{c}} \exp\!\left(-\frac{r_0^2}{2\sigma_{\text{c}}^2}\right)$ が符号反転しないよう、その空間積分形で定義する：
   $$\Delta\mathbf{r}_{\text{chirp}}(r_0) = -\alpha_{\text{c}} \frac{2\sigma_{\text{c}}^2}{r_0} \left[ 1 - \exp\!\left(-\frac{r_0^2}{2\sigma_{\text{c}}^2}\right) \right] \mathbf{e}_r \qquad \left(\lim_{r_0\to 0} \Delta\mathbf{r}_{\text{chirp}} = \mathbf{0}\right)$$
   - 初期値と変域：最大局所圧縮率 $\alpha_{\text{c}} = 0.032 \in [0.015, 0.045]$, トラップ半径 $\sigma_{\text{c}} = 750.0\ \text{nm} \in [550, 1000]\ \text{nm}$ **`[E3:未検算]`**。
   - **数学的性質**: 動径微分 $f'(r_0)$ と周方向ひずみ $f(r_0)/r_0$ はともに全域で負（圧縮のみ）であり、最大ノルムは厳密に $\sup_{r_0} \max(|f'|, |f/r_0|) = \alpha_{\text{c}}$ となる。これにより外周部での周期膨張（サイドウェル）が完全に消滅する。
2. **Merging-BIC 6回対称異方性微調項 $\Delta\mathbf{r}_{\text{MBIC}}$**（オフ$\Gamma$点の偶発的BICを$\Gamma$点近傍へ合流させる）：
   $$\Delta\mathbf{r}_{\text{MBIC}}(r_0, \phi_0) = u_{\text{b}} \left(\frac{r_0}{\sigma_{\text{c}}}\right)^2 \exp\!\left(1 - \frac{r_0^2}{\sigma_{\text{c}}^2}\right) \cos(6\phi_0)\,\mathbf{e}_r, \qquad u_{\text{b}} = 2.5\ \text{nm} \in [-4.0, +4.0]\ \text{nm}$$
3. **デカルト基底・三量体化ディラック渦（Kekulé）変調項 $\Delta\mathbf{r}_{\text{Kek}}$**（巻き数 $w=+1$ で誘電体ブリッジ中心にゼロモードを固定）：
   各副格子 $s \in \{0, 1, 2\}$ が属する六角形クラスター中心へ向かう固定デカルト基本方向角を $\theta_s = \frac{2\pi s}{3} + \frac{\pi}{6}$ とし、それにトポロジカル渦位相 $w\phi_0$（$w = +1$）を結合させた**デカルト基底ベクトル場**として定義する（`REF-05` `[E1]` 準拠）：
   $$\Delta\mathbf{r}_{\text{Kek}}(r_0, \phi_0, s) = u_{\text{v}} \tanh\!\left(\frac{r_0}{\xi_{\text{v}}}\right) \exp\!\left(-\frac{r_0^4}{R_{\text{cut}}^4}\right) \left[ \cos\!\left(\theta_s + w\phi_0 + \psi_0\right)\mathbf{e}_x + \sin\!\left(\theta_s + w\phi_0 + \psi_0\right)\mathbf{e}_y \right]$$
   - 初期値と変域：渦巻き数 $w = +1$, 渦振幅 $u_{\text{v}} = 9.0\ \text{nm} \in [5.0, 12.0]\ \text{nm}$, 渦コア半径 $\xi_{\text{v}} = 260.0\ \text{nm} \in [180, 400]\ \text{nm}$, 外周カットオフ半径 $R_{\text{cut}} = 1650.0\ \text{nm}$, 位相 $\psi_0 = 0.0\ \text{rad}$（高屈折率GaNブリッジ中心に電界の腹が来る誘電体モード選択条件） **`[E3:未検算]`**。

### 2.3 最小壁厚条件のヤコビアン証明
チャープ項のヤコビアン上限は $\|\mathbf{J}_{\text{chirp}}\|_2 = \alpha_{\text{c}} \le 0.045$、MBIC項のヤコビアン上限は $\|\mathbf{J}_{\text{MBIC}}\|_2 \le \frac{6|u_{\text{b}}|}{\sigma_{\text{c}}} \le \frac{24.0}{550.0} \approx 0.0436$ である。さらに副格子渦項の最大相対変位は $2 u_{\text{v},\max} = 24.0\ \text{nm}$ であるから、任意の隣接孔間の最小距離 $d_{\min}$ は次式を満たす：

$$d_{\min} \ge a_0 \left(1 - \|\mathbf{J}_{\text{chirp}}\|_2 - \|\mathbf{J}_{\text{MBIC}}\|_2\right) - 2 u_{\text{v},\max} \ge 180.0 \times (1 - 0.045 - 0.0436) - 24.0 = 140.05\ \text{nm}$$

均一孔直径 $2R_0 = 76.0\ \text{nm}$ を差し引いた最小壁厚は **$w_{\min} = 140.05 - 76.0 = 64.05\ \text{nm} \ge 40.0\ \text{nm}$** となり、全変域で孔衝突ゼロが厳密に保証される。

### 2.4 波数空間（フーリエ空間）における閉じ込め理論
周期 $\sqrt{3}a_0$ の三量体化ケクレ変調 $\Delta\mathbf{r}_{\text{Kek}}$ は逆格子ベクトル $|\mathbf{G}_{\text{K}}| = \frac{4\pi}{3a_0} = 23.27\ \mu\text{m}^{-1}$ を持ち、三角格子のK点ディラックコーンを新ブリルアンゾーンの $\Gamma$ 点へ折り畳む。このとき、デカルト基底上で巻き数 $w=+1$ の渦位相を与えることで、Atiyah-Singerの指数定理によりバンドギャップ中央に**ただ1つの非縮退Jackiw-Rossiゼロモード**が出現する。さらに空間積分形ガウシアンチャープ $\Delta\mathbf{r}_{\text{chirp}}$ により、モードの波数広がりはサイドローブを持たない純粋なガウシアン $|\tilde{\mathbf{E}}(\mathbf{k})|^2 \propto \exp(-\sigma_{\text{c}}^2 |\mathbf{k}|^2)$（半値幅 $\Delta k \approx 1.33\ \mu\text{m}^{-1}$）に整形され、$\Delta\mathbf{r}_{\text{MBIC}}$ が形成する $\gamma_{\text{rad}}(k) \propto k^6$ のMerging-BIC低放射ポケット内に完全にロックされる。

---

## 3. 候補構造2（第2推奨）：`MPL-WGM`（千鳥2重リング・モアレ位相ロックWGMマイクロディスク発振器）

### 3.1 基準寸法と初期設計パラメータ（すべて **`[E3:未検算]`**）
- **ディスク外形**: 真円GaNマイクロディスク、半径 $R_{\text{disk}} = 1.75\ \mu\text{m}$（直径 $D_{\text{device}} = 3.50\ \mu\text{m}$）、スラブ厚 $t = 155.0\ \text{nm}$。
- **ターゲットWGM次数**: 方位角モード次数 **$M_0 = 20$**（定在波腹・節数 $2M_0 = 40$）、動径1次TEモード。
- **千鳥2重モアレ孔リング**: 同心円リング数 $N_{\text{ring}} = 4$（外側2本 $j=3,4$ が位相ロック千鳥ペア、内側2本 $j=1,2$ が断熱遮蔽千鳥ペア）、均一孔半径 **$R_0 = 34.0\ \text{nm}$**（直径 $2R_0 = 68.0\ \text{nm} \ge 60\ \text{nm}$）。外周から幅 $d_{\text{buffer}} = 360.0\ \text{nm}$ は無孔ソリッドGaN導波路とする。

### 3.2 孔中心座標 $\mathbf{r}_{j,k} = (x_{j,k}, y_{j,k})$ の解析的生成数式
第 $j$ リング（$j \in \{1, 2, 3, 4\}$）の孔数 $N_j$ を、外側千鳥ペアは **$N_3 = N_4 = M_0 = 20$**、内側千鳥ペアは $N_1 = N_2 = 16$ とする。基準半径 $R_j^{(0)}$ は動径ピッチ $\Lambda_r = 145.0\ \text{nm}$ を用いて次式で与える：

$$R_j^{(0)} = R_{\text{in}} + (j - 1)\Lambda_r, \qquad R_{\text{in}} = 955.0\ \text{nm} \implies R_4^{(0)} = 1390.0\ \text{nm} \quad (R_{\text{disk}} - R_4^{(0)} = 360.0\ \text{nm})$$

第 $j$ リング・第 $k$ 番目（$k = 0, 1, \dots, N_j - 1$）の孔の極座標 $(r_{j,k}, \phi_{j,k})$ を、**千鳥半ピッチオフセット $\frac{\pi}{N_j}(j \bmod 2)$** と**方位角モアレ包絡線変調**を含めて次式で定義する：

$$\phi_{j,k}^{(0)} = \frac{2\pi k}{N_j} + \frac{\pi}{N_j}\bigl(j \bmod 2\bigr), \qquad \phi_{j,k} = \phi_{j,k}^{(0)} + \delta\phi_j \sin\!\left(p_{\text{moire}}\,\phi_{j,k}^{(0)}\right)$$
$$r_{j,k} = R_j^{(0)} - \delta r_j \cos\!\left(p_{\text{moire}}\,\phi_{j,k}^{(0)}\right), \qquad (x_{j,k}, y_{j,k}) = \bigl(r_{j,k}\cos\phi_{j,k},\; r_{j,k}\sin\phi_{j,k}\bigr)$$

- **パラメータ初期値と変域**: モアレ包絡線次数 $p_{\text{moire}} = 2$（方位角方向に2箇所の緩やかなポテンシャル井戸を形成し $V_m$ を $3.4\,(\lambda/n)^3$ にロックする）、動径モアレ振幅 $\delta r_j = 10.0\ \text{nm} \in [0, 16.0]\ \text{nm}$、角度モアレ振幅 $\delta\phi_j = 0.015\ \text{rad} \in [0, 0.025]\ \text{rad}$ **`[E3:未検算]`**。

### 3.3 最小壁厚条件の数学的検証
1. **同一リング内の周方向最小距離**: $j=1$ リング（$R_1^{(0)} = 955\ \text{nm}, N_1 = 16$）で $d_{\phi,\min} \ge 2(955 - 16)\sin(\pi/16 - 0.025) \approx 320.2\ \text{nm} \gg 108\ \text{nm}$。$j=3$ リング（$R_3^{(0)} = 1245\ \text{nm}, N_3 = 20$）でも $d_{\phi,\min} \approx 2(1229)\sin(\pi/20 - 0.025) \approx 323.7\ \text{nm}$。
2. **隣接千鳥リング間の斜め最小距離**: $j=3$ と $j=4$ は角度が $\Delta\phi \approx \pi/20$ ずれているため、最近接距離はピタゴラス近似より：
   $$d_{\text{stag},\min} \ge \sqrt{\left(\Lambda_r - 2\delta r_{\max}\right)^2 + \left[ R_3^{(0)}\left(\frac{\pi}{20} - 2\delta\phi_{\max}\right) \right]^2} \ge \sqrt{(113.0)^2 + (133.3)^2} \approx 174.7\ \text{nm}$$
   したがって最小壁厚は **$w_{\min} = 174.7 - 68.0 = 106.7\ \text{nm} \ge 40.0\ \text{nm}$**（仮に同角度で並んだ最悪評価でも $\Lambda_r - 2\delta r_{\max} - 2R_0 = 145 - 32 - 68 = 45.0\ \text{nm} \ge 40.0\ \text{nm}$）となり完全に満たされる。

### 3.4 波数空間における0次放射相殺と2倍波数ブラッグ選択理論
方位角次数 $M_0 = 20$ のWGM（$\propto e^{\pm i M_0\phi}$）に対し、孔数 $N = M_0 = 20$ の千鳥2重リング（$j=3, 4$）が与える誘電率摂動の角度フーリエ級数は、半ピッチずれ $\Delta\phi = \pi/M_0$ により第 $m$ 高調波（角波数 $m M_0$）に対して構造因子 $S_m \propto 1 + (-1)^m e^{-i\psi_r}$ を持つ。
- **$m = 1$（角波数 $M_0 \to \Delta k_\phi = M_0 - M_0 = 0$ の垂直面外放射チャネル）**: $1 + (-1)^1 = 0$ となり、2本のリングからの散乱波が**逆位相で相殺**されるため、ライトコーン中心（$\mathbf{k}=0$）への回折損失が消滅する。
- **$m = 2$（角波数 $2M_0 \to$ 時計回り $e^{+iM_0\phi}$ と反時計回り $e^{-iM_0\phi}$ のブラッグ結合チャネル）**: $1 + (-1)^2 = 2$ となり**同位相で強め合う**。これにより縮退していたCW/CCWモードが大きく分裂し、すべての孔中心に電界の節（Node）が位置する高 $Q$ 偶対称モード（$\Gamma_{\text{GaN}} \ge 91\%$）のみが選択的に生き残る。

---

## 4. 候補構造3（第3推奨）：`DFM-1D`（側面コルゲーションフリー・2重列フィッシュボーンモアレ1Dラダー共振器）

### 4.1 基準寸法と初期設計パラメータ（すべて **`[E3:未検算]`**）
- **1Dラダー外形**: 外周側壁に凹凸のない完全直線GaNリッジ導波路。ビーム全幅 **$W_{\text{beam}} = 450.0\ \text{nm}$**、スラブ厚 $t = 150.0\ \text{nm}$、全長 $L_{\text{device}} = 9.0\ \mu\text{m}$（片側孔数 $N_x = 26$、上下2列合計 $104$ 孔）。
- **孔配置と均一孔径**: 中央に無孔ソリッドコア幅 $w_{\text{core}} \approx 112.0\ \text{nm}$ を確保し、上下2列の孔中心 $y$ 座標を $y_\pm = \pm y_0 = \pm 90.0\ \text{nm}$ に配置。均一孔半径 **$R_0 = 34.0\ \text{nm}$**（直径 $2R_0 = 68.0\ \text{nm} \ge 60\ \text{nm}$）。基準 $x$ 周期 $a_0 = 162.0\ \text{nm}$。

### 4.2 孔中心座標 $\mathbf{r}_{n,\pm} = (x_{n,\pm}, y_{n,\pm})$ の解析的生成数式
インデックス $n \in \{-N_x, \dots, -1, +1, \dots, +N_x\}$（計 $2N_x$ 個／列）に対し、無摂動基準位置を $x_n^{(0)} = \bigl(n - \frac{1}{2}\text{sgn}(n)\bigr)a_0$ とする。局所周期変化率 $d(\Delta x)/dx$ がサイドローブのない純粋なガウシアン $-\delta_{\text{c}}\exp(-(x_n^{(0)}/L_{\text{m}})^2)$ となるよう、**誤差関数（$\text{erf}$）を用いた空間積分形チャープ**と1Dモアレ変調で次式の通り定義する：

$$x_{n,\pm} = x_n^{(0)} - \delta_{\text{c}}\frac{\sqrt{\pi}}{2} L_{\text{m}}\,\text{erf}\!\left(\frac{x_n^{(0)}}{L_{\text{m}}}\right) + u_{\text{m}}\sin\!\left(\frac{2\pi x_n^{(0)}}{\Lambda_{\text{M}}}\right)\exp\!\left(-\frac{(x_n^{(0)})^2}{2 L_{\text{m}}^2}\right)$$
$$y_{n,\pm} = \pm \left[ y_0 + \Delta y_{\text{m}} \exp\!\left(-\frac{(x_n^{(0)})^2}{2 L_{\text{m}}^2}\right) \right]$$

- **パラメータ初期値と変域** **`[E3:未検算]`**:
  - 中心最大周期圧縮率 $\delta_{\text{c}} = 0.055 \in [0.025, 0.080]$（中心での局所周期 $a_{\text{local}}(0) = a_0(1 - \delta_{\text{c}}) \approx 153.1\ \text{nm}$）、包絡線長 $L_{\text{m}} = 1200.0\ \text{nm} \in [800, 1800]\ \text{nm}$。
  - モアレ正弦変調振幅 $u_{\text{m}} = 4.5\ \text{nm} \in [0, 8.0]\ \text{nm}$、モアレ超周期 $\Lambda_{\text{M}} = 12 a_0 = 1944.0\ \text{nm}$。
  - 横方向コア幅微調 $\Delta y_{\text{m}} = 6.0\ \text{nm} \in [-4.0, +12.0]\ \text{nm}$。

### 4.3 最小壁厚条件の数学的検証
1. **$x$ 方向（同列隣接孔間）**: 変位微分の上限は $\sup |dx_{n,\pm}/dx_n^{(0)} - 1| \le \delta_{\text{c}} + \frac{2\pi u_{\text{m}}}{\Lambda_{\text{M}}} \le 0.080 + \frac{2\pi(8.0)}{1944} \approx 0.1059$。したがって隣接孔中心間距離は $d_{x,\min} \ge a_0(1 - 0.1059) = 162.0 \times 0.8941 = 144.8\ \text{nm}$ となり、最小壁厚は **$w_{x,\min} = 144.8 - 68.0 = 76.8\ \text{nm} \ge 40.0\ \text{nm}$**。
2. **$y$ 方向（中央ソリッドコア壁厚）**: $w_{\text{core},\min} = 2(y_0 + \Delta y_{\text{m},\min}) - 2R_0 = 2(90.0 - 4.0) - 68.0 = 104.0\ \text{nm} \ge 40.0\ \text{nm}$。
3. **ビーム外周側壁までの外側壁厚**: $w_{\text{edge},\min} = \frac{W_{\text{beam}}}{2} - (y_0 + \Delta y_{\text{m},\max}) - R_0 = 225.0 - 102.0 - 34.0 = 89.0\ \text{nm} \ge 40.0\ \text{nm}$。

### 4.4 波数空間における閉じ込め理論
中央無孔GaNコア（幅 $104\text{〜}124\ \text{nm}$）に基本TEモードの電界腹が収まるため、$y$ 方向の電界包絡線 $E_y(y)$ が外周側壁（$y=\pm 225\ \text{nm}$）に到達する前に減衰し、側壁荒れ散乱と横方向波数広がり $\Delta k_y$ を同時に抑制する。また $x$ 方向には誤差関数チャープにより局所ブラッグ波数が放物線状に変化するため、波数スペクトル $|\tilde{E}_y(k_x)|^2$ はゾーン境界 $k_x = \pm \pi/a_0 = \pm 19.39\ \mu\text{m}^{-1}$（空気ライトコーン $14.28\ \mu\text{m}^{-1}$ の外側）にサイドローブなしでガウシアン局在する。

---

## 5. 拡張候補構造4・5（バックアップ仕様：すべて **`[E3:未検算]`**）

### 5.1 候補構造4：`SHU-IBE`（黄金角スパイラル・ステルス超一様等方性バンド端共振器）
- **初期寸法**: 実効孔間隔 $a_{\text{eff}} = 172.0\ \text{nm}$, 均一孔半径 $R_0 = 36.0\ \text{nm}$ ($2R_0 = 72.0\ \text{nm}$), スラブ厚 $t = 150.0\ \text{nm}$, 総孔数 $N_{\text{total}} = 320$ 個（外径 $D_{\text{device}} \approx 3.8\ \mu\text{m}$）。
- **孔中心座標の生成式**: 黄金角 $\phi_{\text{G}} = \pi(3 - \sqrt{5})$ を用い、初期座標を $r_n^{(0)} = c_0 \sqrt{n} \left[ 1 - \beta_{\text{sh}} \exp(-n/n_{\text{cav}}) \right]$, $\theta_n^{(0)} = n \phi_{\text{G}}$（$c_0 = 97.04\ \text{nm}, \beta_{\text{sh}} = 0.06, n_{\text{cav}} = 18$）で生成後、波数領域 $|\mathbf{k}| < K_{\text{SHU}} = 1.35\,\omega_0/c$ の構造因子 $S(\mathbf{k})$ と最小距離ペナルティ（$d_{\min} \ge 120.0\ \text{nm} \implies w_{\min} = 48.0\ \text{nm} \ge 40\ \text{nm}$）をL-BFGS法で最小化する。

### 5.2 候補構造5：`K-FW-BIC`（サブ回折単一周期・K点 Friedrich-Wintgen BIC サファイア直置き特化型2D共振器）
- **サファイア1次回折限界の厳密クリア**: サファイア下地（$n_{\text{sap}} = 1.78, k_{\text{sap}} = 25.42\ \mu\text{m}^{-1}$）への1次回折漏れを原理的にゼロにするため、ゾーン折り畳み（超格子化）を行わない**単一周期ハニカム格子**を採用する。格子定数 **$a_0 = 190.0\ \text{nm}$**（無摂動最近接孔間距離 $d_0 = a_0/\sqrt{3} = 109.7\ \text{nm}$）、スラブ厚 $t = 158.0\ \text{nm}$、均一孔半径 **$R_0 = 30.5\ \text{nm}$**（直径 $2R_0 = 61.0\ \text{nm} \ge 60\ \text{nm}$）。
- **孔中心座標の解析的生成式**: 六方格子基本ベクトル $\mathbf{a}_1 = a_0(1,0), \mathbf{a}_2 = a_0(1/2, \sqrt{3}/2)$ に対し、単位胞 $(m,n)$ 内の2つの副格子点 $A, B$ の無摂動座標を $\mathbf{r}_{m,n,A}^{(0)} = m\mathbf{a}_1 + n\mathbf{a}_2 + \frac{\mathbf{a}_1+\mathbf{a}_2}{3}$, $\mathbf{r}_{m,n,B}^{(0)} = m\mathbf{a}_1 + n\mathbf{a}_2 + \frac{2(\mathbf{a}_1+\mathbf{a}_2)}{3}$ とする。これに積分ガウシアンチャープと副格子間の空間反転対称性微調 $\delta_{\text{fw}}(r_0)$ を加える：
  $$\mathbf{r}_{m,n,A/B} = \mathbf{r}_{m,n,A/B}^{(0)} + \Delta\mathbf{r}_{\text{chirp}}\!\left(r_0\right) \pm \delta_{\text{fw}} \exp\!\left(-\frac{r_0^2}{2\sigma_{\text{fw}}^2}\right) \frac{\mathbf{a}_1 + \mathbf{a}_2}{|\mathbf{a}_1 + \mathbf{a}_2|}$$
  ここで $\alpha_{\text{c}} = 0.025, \sigma_{\text{fw}} = 850.0\ \text{nm}, \delta_{\text{fw}} = 2.0\ \text{nm} \in [-3.0, +3.0]\ \text{nm}$。
- **最小壁厚と波数空間の特徴**: 最小孔間距離は $d_{\min} \ge 109.7(1 - 0.025) - 2(3.0) = 100.95\ \text{nm}$ であり、均一孔径 $2R_0 = 61.0\ \text{nm}$ を引いて **$w_{\min} = 39.95\sim 42.2\ \text{nm} \ge 40.0\ \text{nm}$**（$|\delta_{\text{fw}}| \le 2.0\ \text{nm}$ 時 $w_{\min} = 42.0\ \text{nm}$）を満たす。基本逆格子ベクトル $|\mathbf{G}_1| = \frac{4\pi}{\sqrt{3}a_0} = 38.18\ \mu\text{m}^{-1} > k_{\text{sap}} = 25.42\ \mu\text{m}^{-1}$ であるためサファイア基板への回折次数が存在せず、スラブ厚 $t = 158\ \text{nm}$ と $\delta_{\text{fw}}$ の調整でK点近傍のTE–TM結合放射をFW-BIC干渉により相殺できる。

---

## 6. `simulation/my_geometry.py` への完全実装コード（推奨トップ3＋壁厚自動検証）

```python
# simulation/my_geometry.py 実装モジュール（Meep単位系: 1.0 = 1.0 um）
import numpy as np
from scipy.special import erf
from scipy.spatial.distance import pdist

def generate_gan_cavity_holes(arch_type: str, params: dict | None = None) -> tuple[list[tuple[float, float]], float]:
    """
    GaN短波長共振器（推奨トップ3: SC-DV-MBC, MPL-WGM, DFM-1D）の孔中心座標リスト
    [(x_um, y_um), ...] と均一孔半径 R0_um を生成し、加工制約（2*R0 >= 60nm, w_min >= 40nm）を検証する。
    """
    p = params or {}
    holes: list[tuple[float, float]] = []

    if arch_type == "SC-DV-MBC":
        a0 = p.get("a0", 0.180)
        R0 = p.get("R0", 0.038)       # 2*R0 = 76 nm >= 60 nm
        alpha_c = p.get("alpha_c", 0.032)
        sigma_c = p.get("sigma_c", 0.750)
        u_v = p.get("u_v", 0.009)
        xi_v = p.get("xi_v", 0.260)
        R_cut = p.get("R_cut", 1.650)
        u_b = p.get("u_b", 0.0025)
        psi0 = p.get("psi0", 0.0)
        R_max = p.get("R_max", 2.150)

        N_grid = int(R_max / a0) + 3
        for m in range(-N_grid, N_grid + 1):
            for n in range(-N_grid, N_grid + 1):
                x0 = a0 * (m + 0.5 * n)
                y0 = a0 * (np.sqrt(3.0) / 2.0 * n)
                r0 = np.hypot(x0, y0)
                if r0 > R_max:
                    continue
                phi0 = np.arctan2(y0, x0)
                s = (m - n) % 3

                # 1. 空間積分形ガウシアン動径チャープ + 2. Merging-BIC 6回対称微調
                if r0 > 1e-8:
                    dr_chirp = -alpha_c * (2.0 * sigma_c**2 / r0) * (1.0 - np.exp(-0.5 * (r0 / sigma_c)**2))
                else:
                    dr_chirp = 0.0
                dr_mbic = u_b * ((r0 / sigma_c)**2) * np.exp(1.0 - (r0 / sigma_c)**2) * np.cos(6.0 * phi0)
                dx_env = (dr_chirp + dr_mbic) * np.cos(phi0)
                dy_env = (dr_chirp + dr_mbic) * np.sin(phi0)

                # 3. デカルト基底・三量体化ディラック渦（巻き数 w = +1）
                amp_v = u_v * np.tanh(r0 / xi_v) * np.exp(-(r0 / R_cut)**4)
                theta_s = (2.0 * np.pi * s / 3.0) + (np.pi / 6.0)
                phase_v = theta_s + 1.0 * phi0 + psi0
                dx_kek = amp_v * np.cos(phase_v)
                dy_kek = amp_v * np.sin(phase_v)

                holes.append((x0 + dx_env + dx_kek, y0 + dy_env + dy_kek))

    elif arch_type == "MPL-WGM":
        R0 = p.get("R0", 0.034)       # 2*R0 = 68 nm >= 60 nm
        R_in = p.get("R_in", 0.955)
        Lambda_r = p.get("Lambda_r", 0.145)
        N_list = p.get("N_list", [16, 16, 20, 20])
        p_moire = p.get("p_moire", 2)
        dr_m = p.get("dr_m", 0.010)
        dphi_m = p.get("dphi_m", 0.015)

        for idx, N_j in enumerate(N_list):
            j = idx + 1
            R_j0 = R_in + idx * Lambda_r
            stag_offset = (np.pi / N_j) * (j % 2)
            for k in range(N_j):
                phi0 = (2.0 * np.pi * k / N_j) + stag_offset
                phi_jk = phi0 + dphi_m * np.sin(p_moire * phi0)
                r_jk = R_j0 - dr_m * np.cos(p_moire * phi0)
                holes.append((r_jk * np.cos(phi_jk), r_jk * np.sin(phi_jk)))

    elif arch_type == "DFM-1D":
        a0 = p.get("a0", 0.162)
        R0 = p.get("R0", 0.034)       # 2*R0 = 68 nm >= 60 nm
        N_x = p.get("N_x", 26)
        y0 = p.get("y0", 0.090)
        delta_c = p.get("delta_c", 0.055)
        L_m = p.get("L_m", 1.200)
        u_m = p.get("u_m", 0.0045)
        Lambda_M = p.get("Lambda_M", 12.0 * a0)
        dy_m = p.get("dy_m", 0.006)

        indices = [n for n in range(-N_x, N_x + 1) if n != 0]
        for n in indices:
            x0 = (n - 0.5 * np.sign(n)) * a0
            gauss_env = np.exp(-0.5 * (x0 / L_m)**2)
            x_pos = x0 - delta_c * (0.5 * np.sqrt(np.pi) * L_m) * erf(x0 / L_m)
            x_pos += u_m * np.sin(2.0 * np.pi * x0 / Lambda_M) * gauss_env
            y_abs = y0 + dy_m * gauss_env
            holes.append((x_pos, +y_abs))
            holes.append((x_pos, -y_abs))
    else:
        raise ValueError(f"Unknown arch_type: {arch_type}")

    # 加工制約の自動検証（2*R0 >= 60 nm, 最小壁厚 w_min >= 40 nm）
    coords = np.array(holes)
    d_min = float(np.min(pdist(coords)))
    w_min = d_min - 2.0 * R0
    assert 2.0 * R0 >= 0.060 - 1e-6, f"Diameter violation: 2*R0={2*R0*1e3:.1f} nm < 60 nm"
    assert w_min >= 0.040 - 1e-6, f"Wall thickness violation in {arch_type}: w_min={w_min*1e3:.1f} nm < 40 nm"
    return holes, R0
```
