# SPEC-02（1次元モアレナノビーム＋埋め込みボウタイ共振器）小信号変調理論導出・K因子限界証明および目標性能再設定

> **対応方針書**: `research_policy.md` §5.2, §5.3, §9（ロードマップ P1-② / タスク G-1）
> **対象仕様書**: `SPEC-02_AML-EB-MPhC.summary.md`（デバイスID: `AML-EB-MPhC-1550-v1`）
> **エビデンス表記**: 本稿で導出・算出する理論計算値はすべて **`[E3:未検算]`** である。

---

## 1. 結合レート方程式の平衡点とヤコビ行列（小信号線形化）の導出

### 1.1 基礎レート方程式と粒子数保存則の整合化
中心波長 $\lambda_0 = 1550.0\ \text{nm}$（共振周波数 $f_0 = c/\lambda_0 = 193.414\ \text{THz}$ `[E3:未検算]`、角周波数 $\omega_0 = 2\pi f_0 = 1.2153 \times 10^{15}\ \text{rad/s}$ `[E3:未検算]`）で動作する埋め込みヘテロ（BH）ボウタイ1次元モアレナノビームレーザーを考える。活性コア体積を $V_a$、光学モード体積を $V_m$、活性コア重なり係数を $\Gamma_g = V_a / V_m = 0.95$ `[E3:未検算]` とする。キャリア密度 $N_c(t)$ $[\text{cm}^{-3}]$ と共振器内光子数 $S(t)$ $[-]$ の結合レート方程式は次式で与えられる：

$$\frac{dN_c}{dt} = \frac{\eta_i I(t)}{q V_a} - R_{\text{sp}}(N_c) - v_g g(N_c, S)\frac{S}{V_m}$$

$$\frac{dS}{dt} = \left(\Gamma_g v_g g(N_c, S) - \frac{1}{\tau_p}\right)S + \beta R_{\text{rad}}(N_c) V_a$$

ここで各物理量の定義は以下の通りである：
- $\eta_i = 0.90$ `[E3:未検算]`: 内部電流注入効率、$q = 1.6022 \times 10^{-19}\ \text{C}$: 素電荷、$v_g = c/n_g = 8.445 \times 10^9\ \text{cm/s}$ `[E3:未検算]` ($n_g \approx n_{\text{core}} = 3.550$): 群速度。
- $\tau_p = Q / \omega_0$: 光子寿命。
- $R_{\text{sp}}(N_c) = A_{\text{nr}} N_c + B_{\text{eff}} N_c^2 + C_{\text{Aug}} N_c^3$: 全自然再結合レート（非発光 $A_{\text{nr}} = 2.0 \times 10^8\ \text{s}^{-1}$ `[E3:未検算]`、オージェ $C_{\text{Aug}} = 3.5 \times 10^{-29}\ \text{cm}^6/\text{s}$ `[E3:未検算]`）。
- $R_{\text{rad}}(N_c) = B_{\text{eff}} N_c^2$: Purcell増強を含む全自然放出レート。自由空間自然放出係数を $B_0 = 1.0 \times 10^{-10}\ \text{cm}^3/\text{s}$ `[E3:未検算]` とすると、実効自然放出係数は次式で表される：
  $$B_{\text{eff}}(F_{p,\text{eff}}) = B_0 \left(1 - \Gamma_g + F_{p,\text{eff}} \Gamma_g\right)$$
- $\beta$: 共振器モードへの自然放出結合係数。共振器モード発光と背景モード発光の比より次式で定まる：
  $$\beta(F_{p,\text{eff}}) = \frac{F_{p,\text{eff}} \Gamma_g}{1 - \Gamma_g + F_{p,\text{eff}} \Gamma_g}$$
  仕様書の $F_{p,\text{eff}} = 120.0$、$\Gamma_g = 0.95$ において $\beta = \frac{114.0}{114.05} = 0.99956 \approx 0.999$ `[E3:未検算]` となる。
- $g(N_c, S)$: 非線形利得圧縮係数 $\varepsilon_{\text{gain}}$ $[\text{cm}^3]$ を含む材料利得：
  $$g(N_c, S) = \frac{g_0 (N_c - N_{\text{tr}})}{1 + \varepsilon_{\text{gain}} S / V_m}$$
  ここで $g_0 = dg/dN = 1.2 \times 10^{-15}\ \text{cm}^2$ `[E3:未検算]` は線形微分利得、$N_{\text{tr}} = 1.2 \times 10^{18}\ \text{cm}^{-3}$ `[E3:未検算]` は透明キャリア密度である。

### 1.2 定常平衡点 $(N_{c0}, S_0)$ の導出
定常バイアス電流 $I(t) = I_0$ のもとで $dN_c/dt = 0$ および $dS/dt = 0$ を課すと、平衡点 $(N_{c0}, S_0)$ は以下の連立代数方程式を満たす：

$$\frac{\eta_i I_0}{q V_a} = R_{\text{sp}}(N_{c0}) + v_g g(N_{c0}, S_0)\frac{S_0}{V_m}$$

$$\left(\frac{1}{\tau_p} - \Gamma_g v_g g(N_{c0}, S_0)\right) S_0 = \beta R_{\text{rad}}(N_{c0}) V_a$$

第2式より、定常状態では常に $\Gamma_g v_g g(N_{c0}, S_0) < 1/\tau_p$ が成り立ち、次の恒等関係が得られる：

$$\frac{1}{\tau_p} - \Gamma_g v_g g(N_{c0}, S_0) = \frac{\beta R_{\text{rad}}(N_{c0}) V_a}{S_0} > 0$$

また、$\beta \to 0$ 極限におけるクランプキャリア密度（名目閾値キャリア密度）$N_{\text{th}}$ および閾値電流 $I_{\text{th}}$ は次式で定義される：

$$N_{\text{th}} = N_{\text{tr}} + \frac{1}{\Gamma_g v_g g_0 \tau_p}, \qquad I_{\text{th}} = \frac{q V_a}{\eta_i} R_{\text{sp}}(N_{\text{th}})$$

### 1.3 ヤコビ行列と小信号伝達関数 $H(\omega)$ の導出
平衡点まわりに微小変調 $I(t) = I_0 + \Delta I e^{i\omega t}$、$N_c(t) = N_{c0} + \Delta N_c e^{i\omega t}$、$S(t) = S_0 + \Delta S e^{i\omega t}$ を与え、1次項まで展開する。平衡点における利得の偏微分と微分キャリア寿命 $\tau_d$、微分輻射寿命 $\tau_{\text{rad},d}$ を以下のように定義する：

$$g_N \equiv \left.\frac{\partial g}{\partial N_c}\right|_0 = \frac{g_0}{1 + \varepsilon_{\text{gain}} S_0 / V_m}, \qquad g_S \equiv -\left.\frac{\partial g}{\partial S}\right|_0 = \frac{\varepsilon_{\text{gain}}}{V_m}\frac{g(N_{c0}, S_0)}{1 + \varepsilon_{\text{gain}} S_0 / V_m}$$

$$\frac{1}{\tau_d(F_{p,\text{eff}})} \equiv \left.\frac{d R_{\text{sp}}}{d N_c}\right|_0 = A_{\text{nr}} + 2 B_{\text{eff}} N_{c0} + 3 C_{\text{Aug}} N_{c0}^2, \qquad \frac{1}{\tau_{\text{rad},d}(F_{p,\text{eff}})} \equiv \left.\frac{d R_{\text{rad}}}{d N_c}\right|_0 = 2 B_{\text{eff}} N_{c0}$$

レート方程式の1次変分をとると、線形化方程式系はヤコビ行列 $\mathbf{J}$ を用いて次のように書ける：

$$\begin{pmatrix} i\omega + \gamma_{NN} & \gamma_{NS} \\ -\gamma_{SN} & i\omega + \gamma_{SS} \end{pmatrix} \begin{pmatrix} \Delta N_c \\ \Delta S \end{pmatrix} = \begin{pmatrix} \frac{\eta_i \Delta I}{q V_a} \\ 0 \end{pmatrix}$$

ここでヤコビ行列の各減衰・結合係数は次式で与えられる：

$$\gamma_{NN} = \frac{1}{\tau_d} + v_g g_N \frac{S_0}{V_m}$$

$$\gamma_{NS} = \frac{v_g g(N_{c0}, S_0)}{V_m} - v_g g_S \frac{S_0}{V_m} = \frac{v_g g(N_{c0}, S_0)}{V_m (1 + \varepsilon_{\text{gain}} S_0 / V_m)}$$

$$\gamma_{SN} = \Gamma_g v_g g_N S_0 + \beta \frac{V_a}{\tau_{\text{rad},d}}$$

$$\gamma_{SS} = \frac{1}{\tau_p} - \Gamma_g v_g g(N_{c0}, S_0) + \Gamma_g v_g g_S S_0 = \frac{\beta R_{\text{rad}}(N_{c0}) V_a}{S_0} + \Gamma_g v_g g_S S_0$$

クラメルの公式により $\Delta S(\omega)$ を求めると：

$$\frac{\Delta S(\omega)}{\Delta I(\omega)} = \frac{\frac{\eta_i}{q V_a} \gamma_{SN}}{(i\omega + \gamma_{NN})(i\omega + \gamma_{SS}) + \gamma_{NS}\gamma_{SN}} = \frac{\frac{\eta_i}{q V_a}\gamma_{SN}}{\omega_r^2 - \omega^2 + i\omega \gamma}$$

$\omega = 0$ の直流応答で規格化した小信号変調伝達関数 $H(\omega) \equiv \frac{\Delta S(\omega)/\Delta I(\omega)}{\Delta S(0)/\Delta I(0)}$ は厳密に次の標準2次系となる：

$$H(\omega) = \frac{\omega_r^2}{\omega_r^2 - \omega^2 + i\omega \gamma}$$

ここで緩和振動角周波数 $\omega_r = 2\pi f_r$ と総減衰率 $\gamma$ の明示的な表式は次式で与えられる：

$$\omega_r^2 = \gamma_{NN}\gamma_{SS} + \gamma_{NS}\gamma_{SN} = \frac{v_g g_N S_0}{V_m}\left(\frac{\Gamma_g v_g g(N_{c0}, S_0)}{1 + \varepsilon_{\text{gain}} S_0 / V_m} + \gamma_{SS}\right) + \frac{\gamma_{SS}}{\tau_d} + \beta \frac{\gamma_{NS} V_a}{\tau_{\text{rad},d}}$$

$$\gamma = \gamma_{NN} + \gamma_{SS} = \frac{1}{\tau_d(F_{p,\text{eff}})} + v_g g_N \frac{S_0}{V_m} + \Gamma_g v_g g_S S_0 + \frac{\beta R_{\text{rad}}(N_{c0}) V_a}{S_0}$$

---

## 2. K因子と最大 3dB 変調帯域 $f_{\text{3dB},\max}$・光子寿命律速の証明

### 2.1 $K$ 因子の導出と光子寿命上限の証明
発振閾値以上（$I_0 \gg I_{\text{th}}$）では $\Gamma_g v_g g(N_{c0}, S_0) \approx 1/\tau_p$ が成立する。このとき緩和振動角周波数の主項は次式となる：

$$\omega_r^2 = (2\pi f_r)^2 \approx \frac{v_g g_N S_0}{\tau_p V_m}$$

一方、減衰率 $\gamma$ のうち光子数 $S_0$ に比例する誘導放出減衰項と非線形利得圧縮減衰項の和は、$g_S / g_N = \frac{\varepsilon_{\text{gain}} g(N_{c0}, S_0)}{g_0 V_m} \approx \frac{\varepsilon_{\text{gain}}}{\Gamma_g v_g g_0 \tau_p V_m}$ を用いることで次のように整理される：

$$v_g g_N \frac{S_0}{V_m} + \Gamma_g v_g g_S S_0 = \frac{v_g g_N S_0}{\tau_p V_m}\left(\tau_p + \frac{\varepsilon_{\text{gain}}}{v_g g_0}\right) = \left(\tau_p + \tau_{\text{gain}}\right)\omega_r^2$$

ここで $\tau_{\text{gain}} \equiv \frac{\varepsilon_{\text{gain}}}{v_g g_0}$ は利得圧縮緩和時間である。$\omega_r = 2\pi f_r$ を代入すると、$\gamma$ と $f_r^2$ の線形関係（K因子関係式）が導かれる：

$$\gamma = K f_r^2 + \gamma_0$$

$$K = 4\pi^2 \left(\tau_p + \frac{\varepsilon_{\text{gain}}}{v_g (dg/dN)}\right), \qquad \gamma_0 = \frac{1}{\tau_d(F_{p,\text{eff}})} + \frac{\beta R_{\text{rad}}(N_{c0}) V_a}{S_0}$$

3dB変調帯域 $f_{\text{3dB}} = \omega_{\text{3dB}}/(2\pi)$ は $|H(\omega_{\text{3dB}})|^2 = \frac{\omega_r^4}{(\omega_r^2 - \omega_{\text{3dB}}^2)^2 + \omega_{\text{3dB}}^2 \gamma^2} = \frac{1}{2}$ を解くことで厳密に求まる：

$$f_{\text{3dB}} = f_r \sqrt{1 - \frac{1}{2}\left(\frac{\gamma}{2\pi f_r}\right)^2 + \sqrt{\left[1 - \frac{1}{2}\left(\frac{\gamma}{2\pi f_r}\right)^2\right]^2 + 1}}$$

高バイアス極限で $\gamma_0$ を無視した無オフセット減衰極限（$\gamma = K f_r^2$）において、$x \equiv \frac{\gamma}{2\pi f_r} = \frac{K f_r}{2\pi}$ と置くと、

$$f_{\text{3dB}}(x) = \frac{2\pi}{K} x \sqrt{1 - \frac{x^2}{2} + \sqrt{\left(1 - \frac{x^2}{2}\right)^2 + 1}}$$

被根号関数 $u(x) = x^2\left(1 - \frac{x^2}{2} + \sqrt{1 - x^2 + \frac{x^4}{4} + 1}\right)$ を $x^2$ で微分して $\frac{du}{d(x^2)} = 0$ を解くと：

$$1 - x^2 + \frac{x^2(x^2 - 2) + 2\left(1 - \frac{x^2}{2}\right)^2 + 2}{2\sqrt{\left(1 - \frac{x^2}{2}\right)^2 + 1}} = 0 \implies x_{\text{opt}} = \sqrt{2} \quad \left(f_{r,\text{opt}} = \frac{2\sqrt{2}\pi}{K}\right)$$

$x_{\text{opt}} = \sqrt{2}$ を代入すると $1 - x_{\text{opt}}^2/2 = 0$ となり、最大 3dB 変調帯域 $f_{\text{3dB},\max}$ が次のように証明される：

$$f_{\text{3dB},\max} = \frac{2\sqrt{2}\pi}{K} = \frac{\sqrt{2}}{2\pi\left(\tau_p + \frac{\varepsilon_{\text{gain}}}{v_g (dg/dN)}\right)} \le \frac{\sqrt{2}}{2\pi \tau_p} = \frac{\sqrt{2} f_0}{Q}$$

### 2.2 仕様書元条件（$Q = 5.0 \times 10^4$）の不成立証明と過減衰領域の上限
1. **仕様書元条件（$Q = 5.0 \times 10^4$）の検算**:
   - 光子寿命: $\tau_p = \frac{5.0 \times 10^4}{1.2153 \times 10^{15}\ \text{rad/s}} = 41.14\ \text{ps}$ `[E3:未検算]`。
   - 共振器単独の3dBカットオフ周波数: $f_{\text{cav}} = \frac{1}{2\pi \tau_p} = 3.868\ \text{GHz}$ `[E3:未検算]`。
   - 利得圧縮ゼロ（$\varepsilon_{\text{gain}} = 0$）でも $K_{\min} = 4\pi^2 \tau_p = 1624.3\ \text{ps}$ `[E3:未検算]` であり、最大変調帯域は $f_{\text{3dB},\max} \le \frac{\sqrt{2}}{2\pi \tau_p} = 5.471\ \text{GHz}$ `[E3:未検算]` に制限される。
   - $\varepsilon_{\text{gain}} = 5.0 \times 10^{-18}\ \text{cm}^3$（$\tau_{\text{gain}} = 0.493\ \text{ps}$ `[E3:未検算]`）を含めると $K = 1643.8\ \text{ps}$ `[E3:未検算]`、$f_{\text{3dB},\max} = 5.406\ \text{GHz}$ `[E3:未検算]` となり、**$Q = 5.0 \times 10^4$ では $115.0\ \text{GHz}$ の直接変調は物理的に不成立**である。
2. **過減衰領域（Purcell増強により $\gamma_0$ が支配的な領域）の帯域上限**:
   - 低〜中バイアス領域または強Purcell領域で $\gamma \gg 2\pi f_r$（過減衰）となる場合、平方根を $\frac{2\pi f_r}{\gamma} \ll 1$ でテイラー展開すると：
     $$f_{\text{3dB}} \approx f_r \sqrt{1 - \frac{\gamma^2}{8\pi^2 f_r^2} + \frac{\gamma^2}{8\pi^2 f_r^2} - 1 + \frac{4\pi^2 f_r^2}{\gamma^2}} = \frac{2\pi f_r^2}{\gamma} = \frac{\omega_r^2}{2\pi (\gamma_0 + K f_r^2)}$$
   - この領域でも $\omega_r^2 \approx \frac{1}{\tau_p} \left(v_g g_N \frac{S_0}{V_m}\right) < \frac{\gamma}{\tau_p}$ より $f_{\text{3dB}} < \frac{1}{2\pi \tau_p}$ に抑えられるため、Purcell効果でキャリア寿命をいかに短縮しても光子寿命律速を超えることはできない。

### 2.3 $f_{\text{3dB}} \ge 100\ \text{GHz}$ 達成に必要な最大許容 $Q$ 値とバイアス条件
$f_{\text{3dB}} \ge f_{\text{target}}$ を達成するための必要条件 $f_{\text{3dB},\max} \ge f_{\text{target}}$ より、許容される最大品質係数 $Q_{\max}$ は次式で与えられる：

$$Q_{\max} = \omega_0 \left(\frac{\sqrt{2}}{2\pi f_{\text{target}}} - \frac{\varepsilon_{\text{gain}}}{v_g (dg/dN)}\right)$$

- **無圧縮極限（$\varepsilon_{\text{gain}} \to 0$）**:
  - $f_{\text{target}} = 100.0\ \text{GHz}$ のとき: $\tau_{p,\max} = 2.251\ \text{ps}$ `[E3:未検算]`、$Q_{\max}^{(0)} = 2.735 \times 10^3$ `[E3:未検算]`。
  - $f_{\text{target}} = 115.0\ \text{GHz}$ のとき: $\tau_{p,\max} = 1.957\ \text{ps}$ `[E3:未検算]`、$Q_{\max}^{(0)} = 2.379 \times 10^3$ `[E3:未検算]`。
- **有限利得圧縮（$\varepsilon_{\text{gain}} = 5.0 \times 10^{-18}\ \text{cm}^3$, $\tau_{\text{gain}} = 0.493\ \text{ps}$ `[E3:未検算]`）を含む実設計**:
  - $f_{\text{target}} = 100.0\ \text{GHz}$ に対しては $\tau_{p,\max} = 2.251 - 0.493 = 1.757\ \text{ps}$ `[E3:未検算]` すなわち **$Q_{\max} = 2.136 \times 10^3$ `[E3:未検算]`**。
  - $Q = 1.80 \times 10^3$（$\tau_p = 1.481\ \text{ps}$ `[E3:未検算]`、$K = 77.95\ \text{ps}$ `[E3:未検算]`、$f_{\max,K} = 114.0\ \text{GHz}$ `[E3:未検算]`）に設定し、バイアス電流 $I_{\text{bias}} = 120.0\ \mu\text{A}$ `[E3:未検算]`（定常光子密度 $S_0/V_m = 1.07 \times 10^{19}\ \text{cm}^{-3}$ `[E3:未検算]`）を注入すると、$f_r = 132.9\ \text{GHz}$ `[E3:未検算]`、$\gamma/(2\pi) = 223.7\ \text{GHz}$ `[E3:未検算]` となり、**$f_{\text{3dB}} = 106.8\ \text{GHz} \ge 100\ \text{GHz}$ `[E3:未検算]`** が物理的に成立する。

---

## 3. 熱抵抗 $R_{\text{th}}$（$\text{AlN}/\text{SiO}_2$ 接合層厚依存）と自己発熱による帯域ロールオフ評価

### 3.1 準3次元台形熱拡散モデルによる熱抵抗 $R_{\text{th}}(t_{\text{box}})$
`research_policy.md` §5.2 で指摘された通り、下部放熱基板の結晶性 AlN（$\kappa_{\text{AlN}} = 285.0\ \text{W/(m}\cdot\text{K)}$）と InP ナノビーム（幅 $w_0 = 680\ \text{nm}$、実効発熱長 $L_{\text{eff},x} = 2.0\ \mu\text{m}$、スラブ厚 $h = 250\ \text{nm}$、$\kappa_{\text{InP}} = 68.0\ \text{W/(m}\cdot\text{K)}$）の間に介在する $\text{SiO}_2$ 接合層（厚さ $t_{\text{box}}$、$\kappa_{\text{SiO}_2} = 1.4\ \text{W/(m}\cdot\text{K)}$）が熱抵抗のボトルネックとなる。熱広がり角 $45^\circ$ の準3次元熱伝導モデルより、総熱抵抗 $R_{\text{th}}(t_{\text{box}})$ は次式で算出される：

$$R_{\text{th}}(t_{\text{box}}) = R_{\text{beam}} + \int_0^{t_{\text{box}}} \frac{dz}{\kappa_{\text{SiO}_2}(L_{\text{eff},x} + 2z)(w_0 + 2z)} + R_{\text{AlN}}$$

$$R_{\text{box}}(t_{\text{box}}) = \frac{1}{2 \kappa_{\text{SiO}_2} (L_{\text{eff},x} - w_0)} \ln\left(\frac{L_{\text{eff},x}(w_0 + 2t_{\text{box}})}{w_0(L_{\text{eff},x} + 2t_{\text{box}})}\right)$$

ここで $R_{\text{beam}} \approx 2.80\ \text{K/mW}$ `[E3:未検算]`、$R_{\text{AlN}} \approx 0.22\ \text{K/mW}$ `[E3:未検算]` である。代表的な $\text{SiO}_2$ 接合層厚 $t_{\text{box}}$ に対する算出結果は以下の通りである：
- $t_{\text{box}} = 0\ \text{nm}$（AlN 直接接合）: $R_{\text{th}} = 3.02\ \text{K/mW}$ `[E3:未検算]`
- $t_{\text{box}} = 20\ \text{nm}$（超薄膜酸化膜接合）: $R_{\text{box}} = 9.93\ \text{K/mW}$ `[E3:未検算]`、$R_{\text{th}} = 12.95\ \text{K/mW}$ `[E3:未検算]`
- $t_{\text{box}} = 100\ \text{nm}$（標準薄膜接合）: $R_{\text{box}} = 43.48\ \text{K/mW}$ `[E3:未検算]`、$R_{\text{th}} = 46.50\ \text{K/mW}$ `[E3:未検算]`
- $t_{\text{box}} = 500\ \text{nm}$（厚膜 BOX 層）: $R_{\text{box}} = 142.31\ \text{K/mW}$ `[E3:未検算]`、$R_{\text{th}} = 145.33\ \text{K/mW}$ `[E3:未検算]`

### 3.2 自己発熱温度上昇 $\Delta T$ と微分利得ロールオフ
バイアス電流 $I_{\text{bias}}$ における投入電力 $P_{\text{elec}} = I_{\text{bias}} V_d + I_{\text{bias}}^2 R_s$（ダイオード立ち上がり電圧 $V_d = 0.85\ \text{V}$ `[E3:未検算]`、直列抵抗 $R_s = 1.2\ \text{k}\Omega$ `[E3:未検算]`）による温度上昇 $\Delta T = R_{\text{th}} (P_{\text{elec}} - P_{\text{opt}})$ は、特性温度 $T_1 = 55.0\ \text{K}$ `[E3:未検算]`、$T_0 = 65.0\ \text{K}$ `[E3:未検算]` を通じて微分利得と透明キャリア密度を劣化させる：

$$g_0(\Delta T) = g_0(0)\exp\left(-\frac{\Delta T}{T_1}\right), \qquad N_{\text{tr}}(\Delta T) = N_{\text{tr}}(0)\exp\left(\frac{\Delta T}{T_0}\right)$$

100 GHz 駆動時（$I_{\text{bias}} = 120\ \mu\text{A}$、$P_{\text{elec}} \approx 0.119\ \text{mW}$ `[E3:未検算]`）において、$t_{\text{box}} = 500\ \text{nm}$ では $\Delta T = 17.3\ \text{K}$ `[E3:未検算]`（さらに $I_{\text{bias}} = 300\ \mu\text{A}$ では $\Delta T = 52.8\ \text{K}$ `[E3:未検算]` となり $g_0$ が $38\%$ へと激減し帯域がロールオフする）。一方、**$t_{\text{box}} \le 20\ \text{nm}$ の超薄膜 $\text{SiO}_2$/AlN 接合**とすれば、$I_{\text{bias}} = 120\ \mu\text{A}$ 時の温度上昇は $\Delta T = 1.54\ \text{K}$ `[E3:未検算]`（$300\ \mu\text{A}$ 時でも $\Delta T = 4.70\ \text{K}$ `[E3:未検算]`）に抑えられ、熱ロールオフなしで $100\ \text{GHz}$ 超の直接変調が維持される。

---

## 4. SPEC-02 目標性能表の改訂案（3動作レジームへの分離）

単一の $Q$ 値で「超低閾値（$\sim \text{nA}$ 級CW）」と「超高速変調（$>100\ \text{GHz}$）」を同時達成することは光子寿命 $\tau_p = Q/\omega_0$ の不確定性関係により不可能であるため、モアレ周期数 $N$（出力結合 $Q_c$）の設計により以下の **3つの動作レジーム（Regime I / II / III）** に分離した改訂仕様を提案する。

| 項目・物理量 | 単位 | 仕様書元記載値 (不成立) | **Regime I: 超低閾値 CW モード** ($N=20$) | **Regime II: 高効率バランスモード** ($N=12$) | **Regime III: 超高速 100 GHz モード** ($N=8$) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 品質係数 $Q$ | $-$ | $5.0 \times 10^4$ `[E3]` | **$5.0 \times 10^6$** `[E3:未検算]` | **$2.0 \times 10^4$** `[E3:未検算]` | **$1.8 \times 10^3$** `[E3:未検算]` |
| 光子寿命 $\tau_p = Q/\omega_0$ | $\text{ps}$ | $41.14$ `[E3:未検算]` | **$4114.4$** `[E3:未検算]` | **$16.46$** `[E3:未検算]` | **$1.481$** `[E3:未検算]` |
| モード体積 $V_m / \lambda_0^3$ | $-$ | $2.5 \times 10^{-5}$ `[E3]` | **$2.5 \times 10^{-5}$** `[E3:未検算]` | **$2.5 \times 10^{-5}$** `[E3:未検算]` | **$2.5 \times 10^{-5}$** `[E3:未検算]` |
| 実効 Purcell 係数 $F_{p,\text{eff}}$ | $-$ | $120.0$ `[E3]` | **$120.0$** `[E3:未検算]` | **$119.1$** `[E3:未検算]` | **$110.8$** `[E3:未検算]` |
| 自然放出結合係数 $\beta$ | $-$ | $0.999$ `[E3]` | **$0.9996$** `[E3:未検算]` | **$0.9996$** `[E3:未検算]` | **$0.9995$** `[E3:未検算]` |
| 閾値電流 $I_{\text{th}}$ | $\mu\text{A}$ | $0.055$ `[E3]` | **$0.0263$** ($26.3\ \text{nA}$) `[E3:未検算]` | **$0.0264$** ($26.4\ \text{nA}$) `[E3:未検算]` | **$0.0272$** ($27.2\ \text{nA}$) `[E3:未検算]` |
| 動作バイアス電流 $I_{\text{bias}}$ | $\mu\text{A}$ | $5.0$ (想定) `[E3:未検算]` | **$0.20$** `[E3:未検算]` | **$8.0$** `[E3:未検算]` | **$120.0$** `[E3:未検算]` |
| 緩和振動周波数 $f_r$ | $\text{GHz}$ | $13.38$ `[E3:未検算]` | **$0.36$** `[E3:未検算]` | **$15.17$** `[E3:未検算]` | **$132.9$** `[E3:未検算]` |
| 総減衰率 $\gamma / (2\pi)$ | $\text{GHz}$ | $47.20$ `[E3:未検算]` | **$0.54$** `[E3:未検算]` | **$24.99$** `[E3:未検算]` | **$223.7$** `[E3:未検算]` |
| K因子 $K$ | $\text{ps}$ | $1643.8$ `[E3:未検算]` | **$1.624 \times 10^5$** `[E3:未検算]` | **$669.2$** `[E3:未検算]` | **$77.95$** `[E3:未検算]` |
| K因子限界帯域 $f_{\max,K}$ | $\text{GHz}$ | $5.41$ `[E3:未検算]` | **$0.055$** `[E3:未検算]` | **$13.28$** `[E3:未検算]` | **$114.0$** `[E3:未検算]` |
| **実効 3dB 変調帯域 $f_{\text{3dB}}$** | $\text{GHz}$ | **$5.15$** (115 GHzは不成立) `[E3:未検算]` | **$0.054$** ($54\ \text{MHz}$) `[E3:未検算]` | **$12.56$** `[E3:未検算]` | **$106.8$** ($>100\ \text{GHz}$達成) `[E3:未検算]` |
| ビットエネルギー $E_{\text{bit}}$ | $\text{fJ/bit}$ | $0.42$ (@5.15 GHz) `[E3:未検算]` | **CW専用** (`N/A`) | **$0.274$** `[E3:未検算]` | **$0.558$** `[E3:未検算]` |
| 自己発熱 $\Delta T$ ($t_{\text{box}}=20\ \text{nm}$) | $\text{K}$ | $0.05$ `[E3:未検算]` | **$0.002$** `[E3:未検算]` | **$0.09$** `[E3:未検算]` | **$1.54$** `[E3:未検算]` |

