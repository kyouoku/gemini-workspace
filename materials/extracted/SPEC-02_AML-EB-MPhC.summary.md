# 新アーキテクチャ案2（SPEC-02）構造化ダイジェスト (`SPEC-02_AML-EB-MPhC.summary.md`)

> **対象原典**: `new_architecture_ideas/断熱アポダイズ運動量同期・エピタキシャル埋め込みボウタイ1次元モアレナノビーム共振器.yaml` (デバイスID: `AML-EB-MPhC-1550-v1`, 約21 KB)
> **作成主体**: Antigravity (分類 A-1: 仕様書の構造化ダイジェスト)
> **注意**: 本仕様書の目標性能値はすべて `[E3]`（未検証）であり、`research_policy.md` §5.3 で指摘された物理的不整合（115 GHz変調帯域の光子寿命矛盾、$D_y$ 連続による電界集中方向の誤り、低屈折率差での特異性弱化）を含む。

---

## 1. 構造・材料パラメータ仕様 (Sections 1–3)

### 1.1 材料物性パラメータ（目標波長 $\lambda_0 = 1550.0\ \text{nm}$, $f_0 = 193.414\ \text{THz}$）
- **活性コア (`active_core`)**: 歪補償 InGaAsP MQW / 積層 InAs/InP QD
  - 屈折率 $n_{\text{core}} = 3.550$、バンドギャップ波長 $1545\ \text{nm}$、微分利得 $dg/dN = 1.2 \times 10^{-15}\ \text{cm}^2$、表面再結合速度 $v_s = 150.0\ \text{cm/s}$（InP BH 埋め込み界面）。
  - 非線形屈折率 $n_2 = 4.5 \times 10^{-17}\ \text{m}^2/\text{W}$、TPA 係数 $\beta_{\text{TPA}} = 45.0\ \text{cm/GW}$、キャリアプラズマ $dn/dN = -1.8 \times 10^{-20}\ \text{cm}^3$、熱光学係数 $dn/dT = 2.4 \times 10^{-4}\ \text{K}^{-1}$。
- **半導体クラッド (`semiconductor_cladding`)**: 横方向 p-i-n ドープ / 半絶縁性 InP
  - 屈折率 $n_{\text{InP}} = 3.170$、熱伝導率 $\kappa_{\text{InP}} = 68.0\ \text{W/(m}\cdot\text{K)}$。
- **誘電体くさび・トレンチ充填 (`dielectric_bowtie_wedge_and_trench_fill`)**: ALD $\text{Al}_2\text{O}_3$
  - 屈折率 $n_{\text{Al}_2\text{O}_3} = 1.650$、熱伝導率 $\kappa_{\text{Al}_2\text{O}_3} = 30.0\ \text{W/(m}\cdot\text{K)}$。
- **下部放熱基板 (`sub_cladding_heat_sink`)**: 結晶性 AlN ($n=2.050, \kappa=285.0\ \text{W/(m}\cdot\text{K)}$) / $\text{SiO}_2$ 接合層 ($n=1.444, \kappa\approx 1.4\ \text{W/(m}\cdot\text{K)}$)。

### 1.2 1次元モアレナノビームと中心埋め込みヘテロ（BH）ボウタイの幾何仕様
- **座標系**: $x$ 軸＝ナノビーム長手方向（モアレ周期方向）、$y$ 軸＝ナノビーム幅方向（主偏光 $E_y$ および横方向 p-i-n 接合方向）、$z$ 軸＝スラブ厚方向。
- **ナノビーム外形**: 全長 $L_{\text{total}} = 18.50\ \mu\text{m}$、基準幅 $w_0 = 680.0\ \text{nm}$、スラブ厚 $h = 250.0\ \text{nm}$。
- **中心 BH ボウタイ特異点コア**:
  - MOVPE 再成長ボックス: $L_x = 480.0\ \text{nm} \times L_y = 140.0\ \text{nm}$。
  - ボウタイブリッジ先端幅 $w_{\text{tip}} = 5.0\ \text{nm}$（初期 EBL $25\ \text{nm} \to$ Digital ALE で $5\ \text{nm}$ へ縮小）、開き角 $\theta_{\text{bt}} = 95.0^\circ$、先端曲率半径 $r_{\text{tip}} = 8.0\ \text{nm}$、$\text{Al}_2\text{O}_3$ くさび先端間隔 $5.0\ \text{nm}$。
- **1次元モアレ超格子・断熱アポダイゼーション**:
  - ユニットセル比: 高Q仕様 $N = 20$（$a_1 = 440.0\ \text{nm}, a_2 = 462.0\ \text{nm}, \Lambda_M = 9.24\ \mu\text{m}$）、高速変調仕様 $N = 10$。
  - 断熱遷移長 $L_{\text{apo}} = 1.80\ \mu\text{m}$、不整合度包絡線：
    $$\delta(x) = \delta_\infty + (\delta_0 - \delta_\infty)\exp\left(-\frac{x^2}{2 L_{\text{apo}}^2}\right), \qquad \delta_\infty = 0.04878,\ \delta_0 = 0.08250$$
  - ナノビーム幅包絡線変調（$G_M = 2\pi / \Lambda_M$）：
    $$w(x) = w_0 - \Delta w_{\max} \exp\left(-\frac{x^2}{2 L_{\text{apo}}^2}\right)\cos(G_M x), \qquad \Delta w_{\max} = 24.0\ \text{nm}$$
- **等開口面積（Iso-Area）スリットと運動量同期・SSH位相ピン留め**:
  - トレンチ面積一定 $A_{\text{trench}} = l_x \times l_y = 120.0\ \text{nm} \times 316.7\ \text{nm} = 38,000\ \text{nm}^2$。
  - 副スリット位相シフト $\Delta x_{\text{sync}} = 0.120\,a$、SSH 二量化コントラスト $\eta_{\text{ssh}} = 0.08$（$x=0$ を境に Zak 位相を $0 \to \pi$ へ反転）。

---

## 2. 目標性能指標 `[E3]` と `research_policy.md` §5.3 の重要検証課題

### 2.1 仕様書記載の目標値 `[E3]`
- **品質係数 $Q$**: 高Qモード（$N=20$）で $5.0 \times 10^6 \sim 1.0 \times 10^7$（加工誤差対策後 $3.0 \times 10^6$）、高速変調モード（$N=10$）で $Q = 5.0 \times 10^4$。
- **モード体積 $V_m$**: $2.5 \times 10^{-5}\ \lambda^3$（$= 1.1 \times 10^{-3} (\lambda / n_{\text{core}})^3$）、活性コア重なり率 $\Gamma_g = 0.95$。
- **Purcell / $\beta$**: 理論 $F_p = 1.08 \times 10^6$、発光スペクトル幅でクランプされた実効値 $F_{p,\text{eff}} = 120.0$、$\beta = 0.999$。
- **レーザー特性**: 光励起閾値 $35.0\ \text{nW}$、電流閾値 $55.0\ \text{nA}$、**直接変調 3dB 帯域 $f_{\text{3dB}} = 115.0\ \text{GHz}$（$N=10, Q=5\times 10^4$ 時）**、エネルギー効率 $0.08\ \text{fJ/bit}$。

### 2.2 解決すべき3つの物理的矛盾 (§5.3)
1. **【課題A】115 GHz 直接変調帯域と光子寿命 $\tau_p$（K因子限界）の矛盾**:
   - $Q = 5.0 \times 10^4$（$\omega_0 = 2\pi \times 193.414\ \text{THz}$）のとき、光子寿命は $\tau_p = Q / \omega_0 \approx 41.1\ \text{ps}$ であり、共振器カットオフ周波数は $f_{\text{cav}} = 1/(2\pi\tau_p) \approx 3.87\ \text{GHz}$ に過ぎない。
   - 結合レート方程式（Step 6）：
     $$\frac{dN_c}{dt} = \frac{\eta_i I}{q V_a} - A_{\text{nr}} N_c - B_0 (1 - \Gamma_g + F_{p,\text{eff}}\Gamma_g) N_c^2 - C_{\text{Aug}} N_c^3 - v_g g(N_c)\frac{S}{V_m}$$
     $$\frac{dS}{dt} = \left(\Gamma_g v_g g(N_c) - \frac{1}{\tau_p}\right)S + \beta B_0 (1 - \Gamma_g + F_{p,\text{eff}}\Gamma_g) N_c^2 V_a$$
     の小信号変調応答 $H(\omega) = \frac{\omega_r^2}{\omega_r^2 - \omega^2 + i\omega\gamma}$ において、高バイアス時の減衰率 $\gamma \to K f_r^2 + \gamma_0$（$K = 4\pi^2(\tau_p + \varepsilon_{\text{gain}} / (v_g g_0))$）で決まる最大3dB帯域は $f_{\max} = \frac{2\sqrt{2}\pi}{K} \le \frac{\sqrt{2}}{2\pi\tau_p} \approx 5.5\ \text{GHz}$ となる。
   - したがって、$100\ \text{GHz}$ 級を達成するための必要 $Q$ 値領域（$Q \sim 1.5\times 10^3 \sim 3\times 10^3$）や Purcell 増強・微分利得条件を定量的に導出し、**高Q低閾値モード（CW用）**と**低Q超高速変調モード（100 GHz用）**の設計パラメータを明確に分離・再設定する必要がある。
2. **【課題B】電界集中機構における $D_y$ 連続条件の物理的向きの誤り**:
   - 仕様書では「$y$ 方向に対向する低屈折率 $\text{Al}_2\text{O}_3$ くさび（$n=1.65$）が、$E_y$ 主偏光の電束密度連続性 $D_y = \text{const}$ により高屈折率 InGaAsP コア（$n=3.55$）へ電界を押し込む」と記述されているが、界面法線が $y$ 方向であれば $E_y = D_y / \varepsilon$ は**低屈折率 $\text{Al}_2\text{O}_3$ 側で $(3.55/1.65)^2 \approx 4.63$ 倍に増強**される（Slot 効果）。
   - 高屈折率半導体コア内部で電界エネルギー密度 $\varepsilon |E|^2$ を最大化するには、くさび界面の法線方向と主偏光方向の関係（接線電界 $E_\parallel$ の連続性を用いる Anti-Slot 配置 vs 法線電束密度 $D_\perp$ を用いる Slot 配置）およびくさび頂角 $\theta_{\text{bt}}$ を再設計する必要がある。
3. **【課題C】埋め込み構造における誘電率コントラスト低下と特異性指数 $l$ の減少**:
   - 空気クラッド（$n_{\text{core}}/n_{\text{air}} = 3.43/1.0$）に比べ、$\text{Al}_2\text{O}_3$ クラッド（$3.55/1.65 = 2.15$）や InP 埋め込み（$3.55/3.17 = 1.12$）では屈折率比が小さく、特異性指数 $l$ が低下するため、得られるモード体積 $V_m$ の下限を定量評価する必要がある。

