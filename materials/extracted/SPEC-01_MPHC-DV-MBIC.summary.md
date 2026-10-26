# 新アーキテクチャ案1（SPEC-01）構造化ダイジェスト (`SPEC-01_MPHC-DV-MBIC.summary.md`)

> **対象原典**: `new_architecture_ideas/均一孔径・物理情報逆設計による『Merging-BIC × ディラック渦』2次元モアレ超格子レーザー.yaml` (文書ID: `MPHC-DV-MBIC-2026-REV1`, 約26 KB)
> **作成主体**: Antigravity (分類 A-1: 25 KB 超の大型仕様書の構造化ダイジェスト)
> **注意**: 本仕様書の目標性能値はすべて `[E3]`（未検証）であり、`research_policy.md` §5.3 で指摘された物理的不整合を含むため、タスク G-1/G-2 で再計算・検証を行う。

---

## 1. 構造・材料パラメータ仕様 (Section 1)

### 1.1 垂直層構造（InP / InGaAsP 宙吊りメンブレン、目標波長 $\lambda_0 = 1550\ \text{nm}$, $T = 300\ \text{K}$）
- **活性スラブ (`active_core_slab`)**: 総厚 $h = 250.0\ \text{nm}$、実効屈折率 $n_{\text{eff}} = 3.420$、群屈折率 $n_g = 3.650$。
  - **量子井戸 (7x MQW)**: 井戸層 $\text{In}_{0.53}\text{Ga}_{0.47}\text{As}_{0.92}\text{P}_{0.08}$（厚さ $6.5\ \text{nm}$ × 7層 = 総活性層厚 $d_{\text{QW}} = 45.5\ \text{nm}$）、障壁層 $\text{In}_{0.74}\text{Ga}_{0.26}\text{As}_{0.56}\text{P}_{0.44}$（厚さ $10.0\ \text{nm}$）。
  - ピーク利得波長 $1548.0\ \text{nm}$、透明キャリア密度 $N_{\text{tr}} = 1.5 \times 10^{18}\ \text{cm}^{-3}$、表面再結合速度 $v_s = 1.2 \times 10^4\ \text{cm/s}$。
- **上下クラッド**: 上部 Air ($n=1.0$)、下部 Air アンダカット層（厚さ $1200\ \text{nm}$）＋ InP 基板 ($n=3.167$)。

### 1.2 ベース2次元モアレ超格子（ゼロツイスト格子定数不整合型）
- **対称性・重畳方式**: $C_{6v}$ 六方格子（ハニカム副格子 A/B 対応）の回転角 $\theta = 0^\circ$・周期比 $N:(N+1) = 10:11$ 重畳。
- **格子定数**: 第1層 $a_1 = 480.0\ \text{nm}$、第2層 $a_2 = \frac{10}{11}a_1 = 436.3636\ \text{nm}$。
- **モアレ超格子周期**: $L_M = 10 a_1 = 11 a_2 = 4800.0\ \text{nm} = 4.80\ \mu\text{m}$。
- **実効共振器フットプリント直径**: $D_{\text{cav}} = 4.20\ \mu\text{m}$（面積 $A_{\text{cav}} = \pi (D_{\text{cav}}/2)^2 \approx 13.85\ \mu\text{m}^2$）。外周2周期分に格子定数 $460\ \text{nm}$ の反射境界リングを配置。

### 1.3 ディラック渦（Dirac-Vortex）トポロジカル変調
- **巻き数**: $w = +1$（Jackiw-Rossi 単一ゼロモード条件、高屈折率ブリッジ中心に電界の腹が来る Sublattice-A 誘電体モードを選択）。
- **ケクレ（Kekulé）渦変位ベクトル式**:
  $$\delta\mathbf{u}(r, \phi) = u_{\max} \tanh\left(\frac{r}{\xi_0}\right) \left[\cos(w\phi - \phi_0)\mathbf{e}_r + \sin(w\phi - \phi_0)\mathbf{e}_\phi\right]$$
  - 渦コア半径 $\xi_0 = 650.0\ \text{nm}$、最大変位振幅 $u_{\max} = 28.0\ \text{nm}$（$\approx 0.058 a_1$）、規格化質量 $m_0 = 0.12$、初期位相 $\phi_0 = 0.0\ \text{rad}$、マジック結合パラメータ $\alpha_M = 0.575 \approx 1/\sqrt{3}$。

### 1.4 Merging-BIC（連続体中束縛状態のトポロジカル合流）
- モアレ $\Gamma_M$ 点の対称性保護 BIC（電荷 $+1$）と、$\Gamma\text{-M} / \Gamma\text{-K}$ 方向の6個の偶発的 BIC（電荷 $\pm 1$ 交互）を準合流。
- モード波数広がり（FWHM）$\Delta k_{\text{mode}} = 0.74\ \mu\text{m}^{-1}$ に対し、最適合流条件を $\rho_{\text{BIC}} = k_{\text{BIC}} / \Delta k_{\text{mode}} = 0.65$ と設定し、$Q_{\text{rad}}(k) \propto [k^2(k^2 - k_{\text{BIC}}^2)^2]^{-1} \sim k^{-6}$ スケーリングを狙う。

### 1.5 均一孔径・製造制約およびビーム整形
- **完全均一孔径制約**: 全エッチング孔を単一半径の真円 **$R_0 = 95.0\ \text{nm}$**（直径 $190.0\ \text{nm}$、半径公差 $0.0\ \text{nm}$）に固定。
- **最小残存半導体壁厚制約**: $d_{\min} \ge 45.0\ \text{nm}$ ➔ **任意の2孔の中心間距離 $d_{ij} = |\mathbf{r}_i - \mathbf{r}_j| \ge 2 R_0 + d_{\min} = 235.0\ \text{nm}$**。
- **領域内総孔数目安**: 直径 $4.8\ \mu\text{m}$ 領域内で約 $312$ 孔。逆設計時の座標シフト上限 $|\Delta\mathbf{r}_i| \le 35.0\ \text{nm}$。
- **遠方界ガウシアン整形**: 中心第1リング（6孔）に微弱 $C_2$ 対称性シフト（振幅 $4.5\ \text{nm}$）を付与し、$\text{NA}=0.50$ 内への直線 $y$ 偏光ガウシアン結合効率 $\eta_{\text{Gauss}} > 78\%$ を狙う。

---

## 2. アルゴリズム・数式仕様 (Section 2)

### 2.1 Phase 2: 均一孔径（$R_0 = 95\ \text{nm}$）初期座標生成アルゴリズム
1. **2層格子点の生成**:
   六方格子基本ベクトル $\mathbf{a}_{11} = a_1(1, 0)$, $\mathbf{a}_{12} = a_1(1/2, \sqrt{3}/2)$（およびハニカム副格子オフセット）に対し、
   - Layer 1: $\mathbf{r}_1 = \mathbf{r}_1^{(0)} + 0.5\,\delta\mathbf{u}(r, \phi)$
   - Layer 2: $\mathbf{r}_2 = \mathbf{r}_2^{(0)} - 0.5\,\delta\mathbf{u}(r, \phi)$
2. **近接孔の凝集（Coalescence）と反発（Repulsion）ルール**:
   全候補点ペア $(i, j)$ のユークリッド距離 $d_{ij} = |\mathbf{r}_i - \mathbf{r}_j|$ について：
   - **$d_{ij} < 140.0\ \text{nm}$（融合穴領域）**: 2つの孔を中点 $\mathbf{r}_{\text{merged}} = 0.5(\mathbf{r}_i + \mathbf{r}_j)$ の単一円孔（半径 $R_0 = 95.0\ \text{nm}$）に統合する。
   - **$140.0\ \text{nm} \le d_{ij} < 235.0\ \text{nm}$（極薄ブリッジ領域）**: 重心を中心に互いに逆方向へ反発シフトさせ、$d_{ij} \ge 235.0\ \text{nm}$（壁厚 $\ge 45.0\ \text{nm}$）を満たすまで反復緩和する。
   - 中心第1リングの6孔に $C_2$ 摂動シフト（$\pm 4.5\ \text{nm}$）を適用可能にする。

### 2.2 Phase 4.2: 多モード結合レート方程式と仕様書目標値の再検討課題
仕様書記載の多モード結合レート方程式（$m=0$: ディラック渦ゼロモード、$m=1, 2, \dots$: 競合バンド端モード）：
$$\frac{dN}{dt} = \frac{\eta_{\text{inj}} P_{\text{pump}}}{\hbar\omega_p V_a} - (A_{\text{nr}} N + B_{\text{rad}} N^2 + C_{\text{aug}} N^3) - \sum_m v_g g_m(N) \frac{S_m}{V_m}$$
$$\frac{dS_m}{dt} = \left[\Gamma_{g,m} v_g g_m(N) - \frac{\omega_m}{Q_m}\right] S_m + \beta_m B_{\text{rad}} N^2 \frac{V_a}{V_m}$$

#### 【`research_policy.md` §5.3 で指摘された要修正・再導出ポイント】
1. **活性層体積 $V_a$ と閾値パワー $P_{\text{th}}$ の整合性**:
   - 仕様書記載の $P_{\text{th}} = 0.11\ \mu\text{W}$ と $I_{\text{th}} = 0.08\ \text{kW/cm}^2$ から逆算される励起スポット面積は $A_{\text{spot}} = P_{\text{th}}/I_{\text{th}} \approx 0.1375\ \mu\text{m}^2$（直径 $0.42\ \mu\text{m}$）であり、共振器直径 $D_{\text{cav}} = 4.20\ \mu\text{m}$（$A_{\text{cav}} = 13.85\ \mu\text{m}^2$）やモード広がりと100倍乖離している。
   - またレート方程式内の光子密度・光子数スケーリング（$S_m$ を光子数とするか光子密度とするかによる $V_a/V_m$ 因子の重複有無）を正しく正規化する必要がある。
2. **室温発光線幅を考慮した実効 Purcell 係数 $F_{p,\text{eff}}$ と $\beta_m$**:
   - 理想単色双極子の式 $F_{p,0} = \frac{3}{4\pi^2}\frac{Q}{V_m / (\lambda/n)^3}$ に $Q = 2.5\times 10^7, V_m = 0.45(\lambda/n)^3$ を代入すると $F_{p,0} \approx 4.22\times 10^6$ となるが、室温 InGaAsP MQW の均一・不均一広がり線幅 $\Delta\lambda_{\text{em}} \sim 15\text{〜}30\ \text{nm}$（$Q_{\text{em}} = \lambda/\Delta\lambda_{\text{em}} \sim 50\text{〜}100 \ll Q$）を考慮すると、実効 Purcell 係数は：
     $$F_{p,\text{eff}} = \frac{3}{4\pi^2} \frac{Q_{\text{eff}}}{V_m / (\lambda/n)^3} \cdot |\mathbf{f}(\mathbf{r})|^2 \cdot \eta_{\text{pol}}, \qquad \frac{1}{Q_{\text{eff}}} = \frac{1}{Q} + \frac{1}{Q_{\text{em}}} \approx \frac{1}{Q_{\text{em}}}$$
     により $F_{p,\text{eff}} \sim 10^1\text{〜}10^2$ にクランプされる。これに基づき自然放出結合係数 $\beta_0 = \frac{F_{p,\text{eff}}}{F_{p,\text{eff}} + \sum_{m\ne 0} F_{p,m} + \gamma_{\text{leaky}}/\gamma_0}$ を物理的に再定式化する。

