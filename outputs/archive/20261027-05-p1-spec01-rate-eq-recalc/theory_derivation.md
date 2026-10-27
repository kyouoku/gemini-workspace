# 新アーキテクチャ案1（SPEC-01）レート方程式・実効Purcell係数・発振閾値の理論再導出

> **対象仕様書**: `MPHC-DV-MBIC-2026-REV1`（均一孔径・物理情報逆設計による『Merging-BIC × ディラック渦』2次元モアレ超格子レーザー）
> **対応方針書**: `research_policy.md` §5.1, §5.3, §9（ロードマップ P1-① / タスク G-1）
> **エビデンス表記**: 本書で算出した理論値・再計算値はすべて未検算の理論推計であるため **`[E3:未検算]`** を付記する。

---

## 1. 発光体線幅を考慮した実効 Purcell 係数 $F_{p,\text{eff}}$ と自然放出結合係数 $\beta$ の厳密定式化

### 1.1 理想単色双極子における Purcell 係数と仕様書数値の不整合要因
共振器モード周波数 $\omega_{\text{cav}} = 2\pi c / \lambda_0$ に完全共鳴し、電界最大位置 $\mathbf{r}_{\max}$ に電界ベクトルと平行に配置された単色（デルタ関数スペクトル）双極子の理想 Purcell 係数 $F_{p,\text{ideal}}$ は次式で与えられる。

$$F_{p,\text{ideal}} = \frac{3}{4\pi^2} \frac{Q_{\text{cav}}}{\tilde{V}_m}, \qquad \tilde{V}_m \equiv \frac{V_m}{(\lambda_0 / n_{\text{eff}})^3}$$

SPEC-01 仕様書の設計目標値である基本ディラック渦モード（$m=0$）の無次元モード体積 $\tilde{V}_{m,0} = 0.45$（実体積 $V_{m,0} = 0.04189\ \mu\text{m}^3 = 4.189 \times 10^{-14}\ \text{cm}^3$ `[E3:未検算]`、ただし $\lambda_0 = 1550\ \text{nm}, n_{\text{eff}} = 3.420$）を代入すると、比例係数は以下の通りとなる。

$$\frac{3}{4\pi^2 \tilde{V}_{m,0}} = \frac{3}{4\pi^2 \times 0.45} \approx 0.16887 \quad \text{[E3:未検算]}$$

したがって、共振器品質係数 $Q_0$ に対する $F_{p,\text{ideal}}$ は次のように算出される。
- **$Q_0 = 2.5 \times 10^7$（Merging-BIC 理論上限目標）のとき**:
  $$F_{p,\text{ideal}} = 0.16887 \times 2.5 \times 10^7 = 4.222 \times 10^6 \quad \text{[E3:未検算]}$$
- **$Q_0 = 6.8 \times 10^6$（製造公差考慮時の実用目標）のとき**:
  $$F_{p,\text{ideal}} = 0.16887 \times 6.8 \times 10^6 = 1.148 \times 10^6 \quad \text{[E3:未検算]}$$

仕様書記載値 $F_p = 1.15 \times 10^5$ `[E3:未検算]` は、$Q_0 = 2.5 \times 10^7$ に対する理想値から約 $36.7$ 倍小さく、また $Q_0 = 6.8 \times 10^6$ に対する理想値 $1.148 \times 10^6$ `[E3:未検算]` とちょうど1桁ずれている。これは仕様書策定時に $Q_0 = 6.8 \times 10^6$ の計算結果の桁を取り違えたか、空間重なり因子 $\xi \approx 0.10$ を暗黙に乗じた一方で発光スペクトル線幅 $Q_{\text{em}}$ による減衰を全く考慮しなかったことに起因する。

### 1.2 発光スペクトル線幅 $Q_{\text{em}}$ と空間・偏光重なり因子 $\xi$ を含む一般式
有限の均一・不均一広がりを持つ半導体活性媒質（発光中心角周波数 $\omega_{\text{em}}$、半値全幅 $\Delta\omega_{\text{em}} = \omega_{\text{em}} / Q_{\text{em}}$）において、フェルミの黄金律に基づく自然放出レート増強比は、局所状態密度（LDOS）スペクトルと規格化発光スペクトル $L_{\text{em}}(\omega)$ の畳み込み積分で表される。共振器モードと発光スペクトルをともにローレンツ型と近似すると：

$$L_{\text{cav}}(\omega) = \frac{1}{\pi} \frac{(\Delta\omega_{\text{cav}}/2)}{(\omega - \omega_{\text{cav}})^2 + (\Delta\omega_{\text{cav}}/2)^2}, \qquad L_{\text{em}}(\omega) = \frac{1}{\pi} \frac{(\Delta\omega_{\text{em}}/2)}{(\omega - \omega_{\text{em}})^2 + (\Delta\omega_{\text{em}}/2)^2}$$

共鳴条件（$\omega_{\text{cav}} = \omega_{\text{em}} = \omega_0$）での畳み込み積分は解析的に評価でき、実効線幅は両者の和 $\Delta\omega_{\text{eff}} = \Delta\omega_{\text{cav}} + \Delta\omega_{\text{em}}$ となる。したがって実効品質係数 $Q_{\text{eff}}$ は調和平均で与えられる。

$$\frac{1}{Q_{\text{eff}}} = \frac{1}{Q_{\text{cav}}} + \frac{1}{Q_{\text{em}}} \quad \Longleftrightarrow \quad Q_{\text{eff}} = \frac{Q_{\text{cav}} Q_{\text{em}}}{Q_{\text{cav}} + Q_{\text{em}}}$$

さらに活性層体積 $V_a$ 内のキャリア分布に対する電界強度の空間平均および双極子偏光整合率をまとめた重なり因子 $\xi_m$：

$$\xi_m \equiv \left\langle \frac{\varepsilon(\mathbf{r}) |\mathbf{E}_m(\mathbf{r})|^2}{\max[\varepsilon(\mathbf{r}) |\mathbf{E}_m(\mathbf{r})|^2]} \right\rangle_{\mathbf{r} \in V_a} \cdot \eta_{\text{pol},m}$$

を導入すると、実効 Purcell 係数 $F_{p,m,\text{eff}}$ の厳密一般式は次式となる。

$$F_{p,m,\text{eff}} = \frac{3}{4\pi^2} \frac{Q_{\text{cav},m} Q_{\text{em}}}{Q_{\text{cav},m} + Q_{\text{em}}} \frac{(\lambda_0 / n_{\text{eff}})^3}{V_{m,m}} \cdot \xi_m \cdot \mathcal{L}_m(\Delta\omega_m)$$

ここで $\mathcal{L}_m(\Delta\omega_m) = [1 + (2\Delta\omega_m / \Delta\omega_{\text{eff}})^2]^{-1}$ はモード離調因子である。
基本モード（$m=0, \mathcal{L}_0 = 1$）において、ディラック渦モードの活性層内空間平均（約 $0.60$）と量子井戸面内 TE 双極子偏光ランダム配向因子（$0.50$）の積として $\xi_0 = 0.30$ を代表値にとると、比例係数は $\frac{3 \xi_0}{4\pi^2 \tilde{V}_{m,0}} \approx 0.05066$ `[E3:未検算]` となる。
- **室温 InGaAsP MQW（$T = 300\ \text{K}, \Delta\lambda_{\text{em}} \approx 15.5\text{〜}31\ \text{nm} \implies Q_{\text{em}} = 50\text{〜}100$）**:
  $Q_{\text{cav}} \ge 10^5 \gg Q_{\text{em}}$ であるため $Q_{\text{eff}} \approx Q_{\text{em}}$ に完全にクランプされる。
  - $Q_{\text{em}} = 50$ のとき：$F_{p,0,\text{eff}} = 2.533$ `[E3:未検算]`（$\xi_0 = 1$ の理想配置でも $8.443$ `[E3:未検算]`）
  - $Q_{\text{em}} = 100$ のとき：$F_{p,0,\text{eff}} = 5.066$ `[E3:未検算]`（$\xi_0 = 1$ の理想配置でも $16.89$ `[E3:未検算]`）
- **狭線幅量子ドット（QD）または極低温条件（$Q_{\text{em}} = 5000, \Delta\lambda_{\text{em}} \approx 0.31\ \text{nm}$）**:
  - $Q_0 = 2.5 \times 10^7$ のとき：$Q_{\text{eff}} = 4999.0$ `[E3:未検算]`、$F_{p,0,\text{eff}} = 253.3$ `[E3:未検算]`

### 1.3 自然放出結合係数 $\beta_0(Q_{\text{cav}}, Q_{\text{em}}, V_m)$ の導出
2次元フォトニック結晶スラブのバンドギャップ内では面内伝搬モードへの放出が禁止され、背景自然放出はライトコーン内の自由空間放射およびスラブ漏れモード（レート $\gamma_{\text{leaky}}$）と、共振器内の競合バンド端モード群（$m \ge 1$）への放出の和となる。均質媒質中の自然放出レート $\gamma_0$ で規格化した背景漏れ比を $F_{\text{bg}} \equiv \gamma_{\text{leaky}} / \gamma_0$（2D PhC スラブの典型値として $F_{\text{bg}} = 0.25$）とし、主たる競合バンド端モード（$m=1$: $Q_1 = 2.5 \times 10^4, \tilde{V}_{m,1} = 1.80, \xi_1 = 0.15, \mathcal{L}_1 = 0.85$）を考慮すると、モード $m$ への自然放出結合係数 $\beta_m$ は次式で導出される。

$$\beta_0(Q_0, Q_{\text{em}}, V_{m,0}) = \frac{F_{p,0,\text{eff}}}{F_{p,0,\text{eff}} + F_{p,1,\text{eff}} + F_{\text{bg}}}, \qquad \beta_1 = \frac{F_{p,1,\text{eff}}}{F_{p,0,\text{eff}} + F_{p,1,\text{eff}} + F_{\text{bg}}}$$

- $Q_{\text{em}} = 50, Q_0 = 2.5 \times 10^7$ のとき：$F_{p,0,\text{eff}} = 2.533$ `[E3:未検算]`、$F_{p,1,\text{eff}} = 0.2686$ `[E3:未検算]` より、**$\beta_0 = 0.8300$ `[E3:未検算]`**、$\beta_1 = 0.0880$ `[E3:未検算]` となる。
- $Q_{\text{em}} = 100, Q_0 = 2.5 \times 10^7$ のとき：$F_{p,0,\text{eff}} = 5.066$ `[E3:未検算]`、$F_{p,1,\text{eff}} = 0.5361$ `[E3:未検算]` より、**$\beta_0 = 0.8657$ `[E3:未検算]`** となる。
- 仕様書記載の $\beta_0 = 0.992$ が成立するのは $Q_{\text{em}} \gtrsim 5000$ の狭線幅発光体または極低温動作時（$\beta_0 \approx 0.961\text{〜}0.990$ `[E3:未検算]`）に限られる。

---

## 2. 活性層体積 $V_a$・表面再結合レート $A_{\text{surf}}$・閾値励起パワー $P_{\text{th}}$ の解析解導出

### 2.1 均一孔径エッチング孔による充填率 $f_{\text{fill}}$・活性層体積 $V_a$・表面再結合レート $A_{\text{surf}}$
半径 $R_{\text{cav}} = D_{\text{cav}} / 2 = 2.10\ \mu\text{m}$ の共振器領域内に半径 $R_0 = 95.0\ \text{nm}$ の円孔が $N_{\text{holes}}$ 個配置されているとする。面積充填率 $f_{\text{fill}}$ は次式で定義される。

$$f_{\text{fill}} = \frac{N_{\text{holes}} \pi R_0^2}{\pi R_{\text{cav}}^2} = N_{\text{holes}} \left(\frac{R_0}{R_{\text{cav}}}\right)^2$$

7層 MQW の総井戸厚を $d_{\text{QW}} = 7 \times 6.5\ \text{nm} = 45.5\ \text{nm}$ とすると、孔部分を除いた共振器全体の半導体活性層体積 $V_{a,\text{cav}}$ とエッチング側壁の活性層露出総面積 $S_{\text{sw}}$ はそれぞれ次式となる。

$$V_{a,\text{cav}} = \pi R_{\text{cav}}^2 (1 - f_{\text{fill}}) d_{\text{QW}}, \qquad S_{\text{sw}} = 2\pi R_0 N_{\text{holes}} d_{\text{QW}}$$

したがって、表面再結合速度 $v_s = 1.2 \times 10^4\ \text{cm/s}$ による実効表面再結合レート $A_{\text{surf}} = (S_{\text{sw}} / V_{a,\text{cav}}) v_s$ および全非放射再結合レート $A_{\text{nr}} = \tau_{\text{nr}}^{-1}$ は厳密に次式で表される。

$$\tau_{\text{nr}}^{-1} = A_{\text{nr}} = A_{\text{bulk}} + A_{\text{surf}} = A_{\text{bulk}} + \frac{2 R_0 N_{\text{holes}}}{R_{\text{cav}}^2 (1 - f_{\text{fill}})} v_s = A_{\text{bulk}} + \frac{2 f_{\text{fill}}}{R_0 (1 - f_{\text{fill}})} v_s$$

仕様書の孔数表記（「直径 $4.8\ \mu\text{m}$ 領域内で約 $312$ 孔」）に対する2通りの解釈について数値を算出する（$A_{\text{bulk}} = 1.0 \times 10^8\ \text{s}^{-1}$ とする）：
1. **面密度整合条件（標準採用：直径 $4.8\ \mu\text{m}$ で $312$ 孔 $\iff$ 共振器直径 $D_{\text{cav}} = 4.2\ \mu\text{m}$ 内で $N_{\text{holes}} = 239$ 孔）**:
   - $f_{\text{fill}} = 239 \times (95.0 / 2100.0)^2 = 0.4891$ `[E3:未検算]`（孔充填率 $48.9\%$）
   - 共振器活性層体積：$V_{a,\text{cav}} = \pi (2.10\ \mu\text{m})^2 (1 - 0.4891) \times 0.0455\ \mu\text{m} = 0.3221\ \mu\text{m}^3 = 3.221 \times 10^{-13}\ \text{cm}^3$ `[E3:未検算]`
   - 表面再結合レート：$A_{\text{surf}} = 2.419 \times 10^9\ \text{s}^{-1}$ `[E3:未検算]`
   - 全非放射再結合レート：$A_{\text{nr}} = 2.519 \times 10^9\ \text{s}^{-1}$ `[E3:未検算]`（非放射寿命 $\tau_{\text{nr}} = 397.0\ \text{ps}$ `[E3:未検算]`）
2. **共振器直径 $4.2\ \mu\text{m}$ 内に全 $N_{\text{holes}} = 312$ 孔が集中する場合（高充填極限）**:
   - $f_{\text{fill}} = 312 \times (95.0 / 2100.0)^2 = 0.6385$ `[E3:未検算]`（孔充填率 $63.9\%$）
   - 共振器活性層体積：$V_{a,\text{cav}} = 0.2279\ \mu\text{m}^3 = 2.279 \times 10^{-13}\ \text{cm}^3$ `[E3:未検算]`
   - 表面再結合レート：$A_{\text{surf}} = 4.462 \times 10^9\ \text{s}^{-1}$ `[E3:未検算]`、$A_{\text{nr}} = 4.562 \times 10^9\ \text{s}^{-1}$ `[E3:未検算]`（$\tau_{\text{nr}} = 219.2\ \text{ps}$ `[E3:未検算]`）

また、ガウシアン励起スポット直径 $D_{\text{spot}}$ に対する実効励起活性層体積 $V_a(D_{\text{spot}})$ は、励起スポット面積 $A_{\text{spot}} = \pi (D_{\text{spot}}/2)^2$ を用いて次式で与えられる（標準の $f_{\text{fill}} = 0.4891$ の場合）。
- **共振器全面励起（$D_{\text{spot}} = 4.2\ \mu\text{m}, A_{\text{spot}} = 13.85\ \mu\text{m}^2$ `[E3:未検算]`）**:
  $$V_a(4.2\ \mu\text{m}) = 3.221 \times 10^{-13}\ \text{cm}^3 \quad \text{[E3:未検算]}$$
- **ディラック渦コア局所励起（$D_{\text{spot}} = 1.2\ \mu\text{m}, A_{\text{spot}} = 1.131\ \mu\text{m}^2$ `[E3:未検算]`）**:
  $$V_a(1.2\ \mu\text{m}) = \pi (0.60\ \mu\text{m})^2 (1 - 0.4891) \times 0.0455\ \mu\text{m} = 2.629 \times 10^{-14}\ \text{cm}^3 \quad \text{[E3:未検算]}$$

### 2.2 多モード結合レート方程式の正規化と閾値解析解
仕様書原典のレート方程式では、$S_m$ を無次元のモード光子数と定義しながら自然放出項に $\beta_m B_{\text{rad}} N^2 (V_a / V_m)$（次元 $\text{cm}^{-3}\text{s}^{-1}$）を記述する次元不整合があった。総キャリア数 $N V_a$ と総光子数 $\sum_m S_m$ の粒子数保存則を満たす正しく正規化された多モード結合レート方程式は次式である。

$$\frac{dN}{dt} = \frac{\eta_{\text{inj}} P_{\text{pump}}}{\hbar\omega_p V_a} - \left(A_{\text{nr}} N + B_{\text{rad}} N^2 + C_{\text{aug}} N^3\right) - \sum_{m=0,1} \Gamma_{g,m} v_g g_m(N, S_0, S_1) \frac{S_m}{V_a}$$

$$\frac{dS_m}{dt} = \left[\Gamma_{g,m} v_g g_m(N, S_0, S_1) - \frac{\omega_m}{Q_m}\right] S_m + \beta_m B_{\text{rad}} N^2 V_a \qquad (m = 0, 1)$$

ここで、材料利得は非線形利得圧縮係数 $\epsilon_{mk}$ を含む線形微分利得モデル $g_m(N, S_0, S_1) = a_{0,m}(N - N_{\text{tr}}) / (1 + \epsilon_{m0} S_0 + \epsilon_{m1} S_1)$ とする。
定常状態（$dN/dt = dS_m/dt = 0$）における基本モード（$m=0$）の発振閾値キャリア密度 $N_{\text{th}}$ は、共振器損失とモード利得の釣り合い条件から導かれる。

$$N_{\text{th}} = N_{\text{tr}} + \frac{\omega_0}{\Gamma_{g,0} v_g a_{0,0} Q_0}$$

代表的な InGaAsP MQW パラメータ（$N_{\text{tr}} = 1.50 \times 10^{18}\ \text{cm}^{-3}$, $a_{0,0} = 5.0 \times 10^{-16}\ \text{cm}^2$, $\Gamma_{g,0} = 0.88$, $n_g = 3.650 \implies v_g = 8.2135 \times 10^9\ \text{cm/s}$ `[E3:未検算]`）を代入すると、第2項（共振器損失補償キャリア密度 $\Delta N_{\text{th}}$）は：
- $Q_0 = 2.5 \times 10^7$ のとき：$\Delta N_{\text{th}} = 1.35 \times 10^{13}\ \text{cm}^{-3}$ `[E3:未検算]` $\implies N_{\text{th}} = 1.50001 \times 10^{18}\ \text{cm}^{-3}$ `[E3:未検算]`
- $Q_0 = 1.0 \times 10^5$ のとき：$\Delta N_{\text{th}} = 3.36 \times 10^{15}\ \text{cm}^{-3}$ `[E3:未検算]` $\implies N_{\text{th}} = 1.50336 \times 10^{18}\ \text{cm}^{-3}$ `[E3:未検算]`

すなわち **$Q_0 \ge 10^5$ の高 $Q$ 領域では、$N_{\text{th}}$ はほぼ完全に透明キャリア密度 $N_{\text{tr}} = 1.50 \times 10^{18}\ \text{cm}^{-3}$ に律速される**。
閾値近傍（$\gamma_{c,0} S_0 \approx \beta_0 B_{\text{rad}} N_{\text{th}}^2 V_a$）における閾値ポンプパワー $P_{\text{th}}$ および閾値励起密度 $I_{\text{th}} = P_{\text{th}} / A_{\text{spot}}$ の解析解は次式となる。

$$P_{\text{th}} = \frac{\hbar\omega_p V_a(D_{\text{spot}})}{\eta_{\text{inj}}} \left[ A_{\text{nr}} N_{\text{th}} + \left(1 - \frac{\beta_0}{2}\right) B_{\text{rad}} N_{\text{th}}^2 + C_{\text{aug}} N_{\text{th}}^3 \right], \qquad I_{\text{th}} = \frac{P_{\text{th}}}{\pi (D_{\text{spot}}/2)^2}$$

$N_{\text{th}} \approx 1.50 \times 10^{18}\ \text{cm}^{-3}$ における各再結合レートの内訳（$B_{\text{rad}} = 1.0 \times 10^{-10}\ \text{cm}^3/\text{s}, C_{\text{aug}} = 3.5 \times 10^{-29}\ \text{cm}^6/\text{s}$）は：
- 非放射再結合：$A_{\text{nr}} N_{\text{th}} = 3.778 \times 10^{27}\ \text{cm}^{-3}\text{s}^{-1}$ `[E3:未検算]`（全体の **約 $91.7\%$** `[E3:未検算]`、うち表面再結合が $3.628 \times 10^{27}\ \text{cm}^{-3}\text{s}^{-1}$ `[E3:未検算]`）
- 自然放出再結合：$B_{\text{rad}} N_{\text{th}}^2 = 2.250 \times 10^{26}\ \text{cm}^{-3}\text{s}^{-1}$ `[E3:未検算]`（全体の約 $5.5\%$ `[E3:未検算]`）
- オージェ再結合：$C_{\text{aug}} N_{\text{th}}^3 = 1.181 \times 10^{26}\ \text{cm}^{-3}\text{s}^{-1}$ `[E3:未検算]`（全体の約 $2.9\%$ `[E3:未検算]`）

標準的な $\lambda_p = 980\ \text{nm}$ 光励起条件（$\hbar\omega_p = 2.027 \times 10^{-19}\ \text{J}$, メンブレン吸収・注入効率 $\eta_{\text{inj}} = 0.40$）での閾値は以下の通りとなる（カッコ内は $\eta_{\text{inj}}=1.0, \lambda_p=1550\ \text{nm}$ の内部吸収パワー基準値）：
- **$D_{\text{spot}} = 4.2\ \mu\text{m}$（共振器全面励起, $Q_0=6.8\times 10^6, Q_{\text{em}}=50$）**:
  $$P_{\text{th}} = 656.9\ \mu\text{W} \quad (\text{内部吸収基準: } 166.1\ \mu\text{W}) \quad \text{[E3:未検算]}, \qquad I_{\text{th}} = 4.74\ \text{kW/cm}^2 \quad \text{[E3:未検算]}$$
- **$D_{\text{spot}} = 1.2\ \mu\text{m}$（渦コア局所励起, $Q_0=6.8\times 10^6, Q_{\text{em}}=50$）**:
  $$P_{\text{th}} = 53.6\ \mu\text{W} \quad (\text{内部吸収基準: } 13.6\ \mu\text{W}) \quad \text{[E3:未検算]}, \qquad I_{\text{th}} = 4.74\ \text{kW/cm}^2 \quad \text{[E3:未検算]}$$

---

## 3. 仕様書記載値 vs 再計算値の対照比較表と改訂目標値

仕様書の記載値がどの物理的仮定の誤りによって乖離していたかを整理し、室温 MQW 条件および狭線幅 QD 条件での現実的な改訂目標値を以下に示す。

| 評価指標 | 仕様書記載値 `[E3]` | 仕様書値の不整合原因・暗黙の誤仮定 | 再計算値①：室温 7x MQW ($Q_{\text{em}}=50\text{〜}100, Q_0=6.8\times 10^6$) | 再計算値②：狭線幅 QD / 低温 ($Q_{\text{em}}=5000, Q_0=2.5\times 10^7$) |
| :--- | :--- | :--- | :--- | :--- |
| **理想 Purcell 係数 $F_{p,\text{ideal}}$** | $1.15 \times 10^5$ | $Q_0=6.8\times 10^6$ の理想値 $1.15\times 10^6$ から1桁誤記（$Q_0=2.5\times 10^7$ なら $4.22\times 10^6$） | **$1.15 \times 10^6$** `[E3:未検算]` | **$4.22 \times 10^6$** `[E3:未検算]` |
| **実効 Purcell 係数 $F_{p,\text{eff}}$** ($\xi_0=0.30$) | $1.15 \times 10^5$ （線幅減衰未考慮） | 室温発光線幅（$\Delta\lambda_{\text{em}} \approx 15\text{〜}30\ \text{nm} \implies Q_{\text{em}} \ll Q_0$）による $Q_{\text{eff}} \approx Q_{\text{em}}$ 律速を無視 | **$2.53 \sim 5.07$** `[E3:未検算]` （$\xi_0=1$ でも $8.44 \sim 16.9$ `[E3:未検算]`） | **$253.3$** `[E3:未検算]` （単色極限で $1.27\times 10^6$ `[E3:未検算]`） |
| **自然放出結合係数 $\beta_{\text{eff}}$** | $0.992$ | 上記の過大な $F_p$ をそのまま代入して算出 | **$0.830 \sim 0.866$** `[E3:未検算]` | **$0.989 \sim 0.990$** `[E3:未検算]` |
| **閾値キャリア密度 $N_{\text{th}}$** | 明記なし （暗黙に $N_{\text{th}} \ll N_{\text{tr}}$） | 透明キャリア密度 $N_{\text{tr}}=1.5\times 10^{18}\ \text{cm}^{-3}$ へのクランプを無視 | **$1.500 \times 10^{18}\ \text{cm}^{-3}$** `[E3:未検算]` | **$1.500 \times 10^{18}\ \text{cm}^{-3}$** `[E3:未検算]` （QDで $N_{\text{tr}}$ 低減時は $2\times 10^{17}\ \text{cm}^{-3}$） |
| **発振閾値パワー $P_{\text{th}}$** ($D_{\text{spot}}=4.2\ \mu\text{m}$) | $0.11\ \mu\text{W}$ | 直径 $0.42\ \mu\text{m}$ 相当の面積（$0.138\ \mu\text{m}^2$）で計算し、かつ表面再結合 $A_{\text{surf}}$ と $N_{\text{tr}}$ を無視 | **$656.9 \sim 655.5\ \mu\text{W}$** `[E3:未検算]` （内部吸収基準: $166\ \mu\text{W}$ `[E3:未検算]`） | **$650.2\ \mu\text{W}$** `[E3:未検算]` （表面パッシベーション併用で $\sim 120\ \mu\text{W}$ `[E3:未検算]`） |
| **発振閾値パワー $P_{\text{th}}$** ($D_{\text{spot}}=1.2\ \mu\text{m}$) | $0.11\ \mu\text{W}$ | 渦コア局所励起でも7QW透明化と表面再結合により数十 $\mu\text{W}$ が必要 | **$53.6 \sim 53.5\ \mu\text{W}$** `[E3:未検算]` （内部吸収基準: $13.6\ \mu\text{W}$ `[E3:未検算]`） | **$53.1\ \mu\text{W}$** `[E3:未検算]` （表面不活性化＋QD化で $\sim 2\ \mu\text{W}$ `[E3:未検算]`） |
| **閾値励起密度 $I_{\text{th}}$** | $0.08\ \text{kW/cm}^2$ | 表面再結合寿命 $\tau_{\text{nr}} \approx 0.40\ \text{ns}$ `[E3:未検算]` を無視し長寿命を仮定 | **$4.74 \sim 4.73\ \text{kW/cm}^2$** `[E3:未検算]` （内部吸収基準: $1.20\ \text{kW/cm}^2$ `[E3:未検算]`） | **$4.69\ \text{kW/cm}^2$** `[E3:未検算]` |
| **副モード抑圧比 $\text{SMSR}$** ($10 P_{\text{th}} / 50 P_{\text{th}}$) | $> 42\ \text{dB}$ | モード間利得飽和を考慮しても高 $Q_0/Q_1$ 比により達成可能 | **$56.3\ \text{dB} / 62.6\ \text{dB}$** `[E3:未検算]` （外部放射比: $32.0 / 38.3\ \text{dB}$ `[E3:未検算]`） | **$61.9\ \text{dB} / 68.2\ \text{dB}$** `[E3:未検算]` （外部放射比: $32.0 / 38.2\ \text{dB}$ `[E3:未検算]`） |

### 設計改訂への物理的指針
1. **閾値低減の最重要課題は $Q_0$ のさらなる向上ではなく表面再結合の抑制**: $Q_0 \ge 10^5$ で $N_{\text{th}} \approx N_{\text{tr}}$ に飽和するため、ALD $\text{Al}_2\text{O}_3 / \text{TiO}_2$ 表面パッシベーションによって $v_s$ を $1.2 \times 10^4\ \text{cm/s}$ から $1 \times 10^3\ \text{cm/s}$ 以下へ低減すること、および活性層を量子ドット（QD）化して $N_{\text{tr}}$ とキャリア拡散を抑えることが、サブマイクロワット閾値実現の必須条件である。
2. **励起スポットの最適化**: 共振器全面（$4.2\ \mu\text{m}$）ではなくディラック渦コア領域（$D_{\text{spot}} \approx 1.2\ \mu\text{m}$）を選択的に励起することで、閾値パワーを $1/12.25$（約 $53.6\ \mu\text{W}$ `[E3:未検算]`）へ直接低減できる。

