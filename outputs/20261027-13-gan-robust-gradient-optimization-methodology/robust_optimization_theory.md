# GaN短波長均一孔径マイクロ発振器におけるロバスト勾配最適化の理論とアルゴリズム設計

> **対象系**: GaN短波長マイクロ発振器（$\lambda_0 = 440\ \text{nm}, n_{\text{GaN}} = 2.40, t = 140\text{〜}160\ \text{nm}, a = 175\ \text{nm}, R_0 = 42\ \text{nm}$）
> **設計方針**: すべての空気孔の半径を均一（$R_i \equiv R_0 = 42\ \text{nm}, 2R_0 = 84\ \text{nm} \ge 60\ \text{nm}$）に固定し、低次元対称基底で展開した孔中心座標 $\mathbf{r}_i(\boldsymbol{\theta})$ のみを最適化する。
> **目標**: 加工誤差（位置ゆらぎ $\sigma_{\text{pos}}$・孔径ゆらぎ $\sigma_r = 3.0\text{〜}5.0\ \text{nm}$）および下地基板接近（エアブリッジ犠牲層厚 $\text{Sac\_t} = 300\text{〜}500\ \text{nm}$）に対し、高 $Q$ 値（$Q_{\text{ideal}} \ge 5\times 10^4$, $Q_{\text{robust}} \ge 1.5\times 10^4$）と安定なモード体積 $V_m \in [1.5, 5.0]\,(\lambda/n)^3$（変動率 $|\Delta V_m|/V_{m,\text{ideal}} \le 20\%$、重心ズレ $\Delta r_{\text{cm}} \le 0.5a$）を両立する。

---

## 1. 低次元・対称性適応基底展開（Symmetry-Adapted Basis Parameterization）

### 1.1 座標パラメータ化の定式化
全 $N_{\text{hole}}$ 個（$N_{\text{ring}} = 8\text{〜}14$ で $N_{\text{hole}} \approx 216\text{〜}630$）の孔座標 $\mathbf{r}_i = (x_i, y_i)$ を独立変数（$2N_{\text{hole}}$ 次元）として直接最適化すると、①特定の誤差ゼロ干渉条件への過学習（Over-optimization）、②空間的高周波乱れによるライトコーン散乱増大、③隣接孔の接近（最小壁厚 $w_{\min} < 40\ \text{nm}$）を招く。
これを克服するため、三角格子の基準座標 $\mathbf{r}_i^{(0)} = (r_i^{(0)}\cos\phi_i^{(0)}, r_i^{(0)}\sin\phi_i^{(0)})$ からの変位ベクトルを、$C_{6v}$ または $C_{3v}$ 対称性に適合した **滑らかな基底関数系 $\{\boldsymbol{\Phi}_m(\mathbf{r})\}_{m=1}^M$（$M = 8\text{〜}12 \in [5, 15]$）** の線形結合で表現する：

$$\mathbf{r}_i(\boldsymbol{\theta}) = \mathbf{r}_i^{(0)} + \sum_{m=1}^{M} \theta_m \boldsymbol{\Phi}_m\left(\mathbf{r}_i^{(0)}\right), \quad \boldsymbol{\theta} = (\theta_1, \theta_2, \dots, \theta_M)^\top \in \mathbb{R}^M$$

本設計では、物理的役割が明確な以下の4系統の基底（標準構成 $M=8$ 変数、拡張構成 $M=12$ 変数）を導入する：

1. **軸対称ラゲール・ガウス動径基底（Radial Apodization & Merging-BIC Tuning: $m=1,2,3$）**:
   主に実効格子定数の緩やかな動径変調による **Merging-BIC 条件（偶発的BICの $\Gamma$ 点への合体）** と断熱閉じ込めポテンシャル形成を担う。正規化半径 $\rho_i = r_i^{(0)} / R_{\max} \in [0, 1]$ に対し、原点と外周端で変位がゼロとなる関数系を用いる：
   $$\boldsymbol{\Phi}_m^{(\text{rad})}\left(\mathbf{r}_i^{(0)}\right) = a \cdot \rho_i \left(1 - \rho_i^2\right) L_{m-1}^{(1)}\left(\alpha \rho_i^2\right) \exp\left(-\frac{\alpha \rho_i^2}{2}\right) \hat{\mathbf{e}}_r(\phi_i^{(0)}) \quad (m=1,2,3)$$
   ここで $L_k^{(1)}$ は一般化ラゲール多項式、$\hat{\mathbf{e}}_r(\phi) = (\cos\phi, \sin\phi)^\top$ は動径単位ベクトル、$\alpha = 3.6$ は包絡線減衰定数である。

2. **$C_6$ 対称モアレ高調波基底（Moiré Momentum-Space Mode-Locking Harmonics: $m=4,5$）**:
   単一格子上でツイスト角 $\theta_{\text{twist}} \approx 3.48^\circ\text{〜}3.89^\circ$ のモアレ超格子と同等のミニブリルアンゾーン折り畳みおよび運動量空間モードロッキングを生成する：
   $$\boldsymbol{\Phi}_4^{(\text{moire})}\left(\mathbf{r}_i^{(0)}\right) = a \cdot \rho_i^2(1-\rho_i^2)e^{-2\rho_i^2} \cos(6\phi_i^{(0)}) \hat{\mathbf{e}}_r(\phi_i^{(0)}), \quad \boldsymbol{\Phi}_5^{(\text{moire})}\left(\mathbf{r}_i^{(0)}\right) = a \cdot \rho_i^2(1-\rho_i^2)e^{-2\rho_i^2} \sin(6\phi_i^{(0)}) \hat{\mathbf{e}}_\phi(\phi_i^{(0)})$$
   ここで $\hat{\mathbf{e}}_\phi(\phi) = (-\sin\phi, \cos\phi)^\top$ は方位角単位ベクトルである。

3. **一般化ケクレ・ディラック渦基底（Kekulé / Dirac-Vortex Topological Basis: $m=6,7$）**:
   $K, K'$ 点のディラックコーンを結合し、巻き数 $\Omega = +1$ のトポロジカル中ギャップ単一ゼロモード（2次元Jackiw-Rossi状態）を生成する。基本K点波数ベクトル $\mathbf{K}_s$（$s=1,2,3$, $|\mathbf{K}_s| = \frac{4\pi}{3a}$）と単位変位ベクトル $\hat{\mathbf{u}}_s = \mathbf{K}_s / |\mathbf{K}_s|$ を用い、次式で定義する：
   $$\boldsymbol{\Phi}_{5+p}^{(\text{kek})}\left(\mathbf{r}_i^{(0)}\right) = \frac{a}{3} \tanh\left(\frac{r_i^{(0)}}{\xi_{\text{vortex}}}\right) e^{-1.5\rho_i^2} \sum_{s=1}^{3} \cos\left(\mathbf{K}_s \cdot \mathbf{r}_i^{(0)} + \phi_i^{(0)} - \frac{\pi}{2}(p-1)\right) \hat{\mathbf{u}}_s \quad (p=1,2)$$
   ここで $\xi_{\text{vortex}} = 1.5a$ は渦コア半径である。

4. **内周コア位相整合・節配置基底（Inner-Core Node-Alignment Basis: $m=8$）**:
   中心近傍（$r_i^{(0)} \lesssim 2.5a$）の孔を定在波電界の節（Node）へ微調整し、誘電体閉じ込め率 $\Gamma_{\text{GaN}} \ge 80\%$ の達成と孔境界散乱の抑制を担う：
   $$\boldsymbol{\Phi}_8^{(\text{core})}\left(\mathbf{r}_i^{(0)}\right) = a \left(\frac{r_i^{(0)}}{a}\right) \exp\left(-0.65 \left(\frac{r_i^{(0)}}{a}\right)^2\right) \hat{\mathbf{e}}_r(\phi_i^{(0)})$$

---

### 1.2 波数空間ローパスフィルタ効果（高周波乱れ抑制）の数学的証明
**【命題1】** 基底関数 $\boldsymbol{\Phi}_m(\mathbf{r}_\perp)$ のフーリエスペクトル $\tilde{\boldsymbol{\Phi}}_m(\mathbf{q}) = \int \boldsymbol{\Phi}_m(\mathbf{r}_\perp) e^{-i\mathbf{q}\cdot\mathbf{r}_\perp} d^2r_\perp$ がカットオフ波数 $k_{\text{cut}} < |\mathbf{K}_1| - k_0$ の外で指数関数的に減衰するとき、変位場 $\mathbf{u}(\mathbf{r}_\perp) = \sum_{m=1}^M \theta_m \boldsymbol{\Phi}_m(\mathbf{r}_\perp)$ は主モード成分を上部空気ライトコーン（$|\mathbf{k}_\parallel| < k_0$）へ1次散乱しない。

**【証明】**
無摂動周期スラブの誘電率 $\varepsilon_0(\mathbf{r}_\perp) = \sum_{\mathbf{G}} \tilde{\varepsilon}_{\mathbf{G}} e^{i\mathbf{G}\cdot\mathbf{r}_\perp}$ に対する滑らかな座標変位 $\mathbf{u}(\mathbf{r}_\perp)$ の1次誘電率摂動は $\Delta\varepsilon(\mathbf{r}_\perp) = -\mathbf{u}(\mathbf{r}_\perp) \cdot \nabla_\perp \varepsilon_0(\mathbf{r}_\perp)$ で与えられる。これを2次元フーリエ変換すると、畳み込み定理より次式を得る：
$$\widetilde{\Delta\varepsilon}(\mathbf{q}) = -i \sum_{m=1}^{M} \theta_m \sum_{\mathbf{G}} \tilde{\varepsilon}_{\mathbf{G}} \left[\mathbf{G} \cdot \tilde{\boldsymbol{\Phi}}_m(\mathbf{q} - \mathbf{G})\right]$$
基本モードの主要ブロッホ波数 $\mathbf{k}_{\text{mode}}$（$|\mathbf{k}_{\text{mode}}| \approx |\mathbf{K}_1| = \frac{4\pi}{3a} \approx 2.419\times 10^{-2}\ \text{nm}^{-1}$ `[E3:未検算]`）からライトコーン内波数 $\mathbf{k}_\parallel$（$|\mathbf{k}_\parallel| < k_0 = \frac{2\pi}{\lambda_0} \approx 1.428\times 10^{-2}\ \text{nm}^{-1}$ `[E3:未検算]`）への結合行列要素は $\tilde{\boldsymbol{\Phi}}_m(\mathbf{k}_\parallel - \mathbf{k}_{\text{mode}})$ に比例する。
独立孔座標最適化では $\tilde{\boldsymbol{\Phi}}$ がブリルアンゾーン全域に広がるため $|\mathbf{k}_\parallel| < k_0$ への強い散乱が生じるが、本基底ではガウス包絡線 $\exp(-\alpha r^2 / 2R_{\max}^2)$ によりスペクトル幅が $\sigma_k \sim \sqrt{\alpha}/R_{\max} \approx 1.35\times 10^{-3}\ \text{nm}^{-1} \ll |\mathbf{K}_1| - k_0 \approx 9.91\times 10^{-3}\ \text{nm}^{-1}$ `[E3:未検算]` に制限される。よって $\big|\tilde{\boldsymbol{\Phi}}_m(\mathbf{k}_\parallel - \mathbf{k}_{\text{mode}})\big| \propto \exp\big(-|\mathbf{k}_\parallel - \mathbf{k}_{\text{mode}}|^2 / 2\sigma_k^2\big) < 10^{-11}$ `[E3:未検算]` となり、高周波空間乱れによるライトコーン散乱が数学的に遮断される。 $\blacksquare$

---

### 1.3 最小壁厚 $w_{ij}(\boldsymbol{\theta}) \ge 40\ \text{nm}$ 保証のLipschitz境界証明
**【命題2】** 基準格子における最近接孔間距離を $a$、孔半径を $R_0$、基準壁厚を $w_0 = a - 2R_0$ とする。各基底関数 $\boldsymbol{\Phi}_m$ の離散Lipschitz定数を
$$L_m = \max_{(i,j) \in \mathcal{E}_{\text{nn}}} \frac{\left\|\boldsymbol{\Phi}_m\left(\mathbf{r}_i^{(0)}\right) - \boldsymbol{\Phi}_m\left(\mathbf{r}_j^{(0)}\right)\right\|_2}{\left\|\mathbf{r}_i^{(0)} - \mathbf{r}_j^{(0)}\right\|_2}$$
と定義するとき、設計変数ベクトル $\boldsymbol{\theta}$ が線形ノルム制約
$$\sum_{m=1}^{M} L_m |\theta_m| \le \frac{w_0 - w_{\min} - 2\Delta_{\text{fab}}}{a}$$
を満たせば、最大 $\Delta_{\text{fab}}$ の製造シフト下でも、すべての孔ペア $(i,j)$ に対して最小壁厚 $w_{ij}(\boldsymbol{\theta}) \ge w_{\min} = 40\ \text{nm}$ が厳密に保証される。

**【証明】**
任意の異なる孔ペア $(i,j)$ に対し、基準距離は $d_{ij}^{(0)} = \|\mathbf{r}_i^{(0)} - \mathbf{r}_j^{(0)}\|_2 \ge a$ である。逆三角不等式と $L_m$ の定義より：
$$\left\|\mathbf{r}_i(\boldsymbol{\theta}) - \mathbf{r}_j(\boldsymbol{\theta})\right\|_2 \ge d_{ij}^{(0)} - \sum_{m=1}^{M} |\theta_m| \left\|\boldsymbol{\Phi}_m(\mathbf{r}_i^{(0)}) - \boldsymbol{\Phi}_m(\mathbf{r}_j^{(0)})\right\|_2 \ge d_{ij}^{(0)} \left(1 - \sum_{m=1}^{M} L_m |\theta_m|\right) \ge a \left(1 - \sum_{m=1}^{M} L_m |\theta_m|\right)$$
したがって壁厚 $w_{ij}(\boldsymbol{\theta}) = \|\mathbf{r}_i(\boldsymbol{\theta}) - \mathbf{r}_j(\boldsymbol{\theta})\|_2 - 2R_0 - 2\Delta_{\text{fab}}$ は、上記制約式の代入により
$$w_{ij}(\boldsymbol{\theta}) \ge a - (w_0 - w_{\min} - 2\Delta_{\text{fab}}) - 2R_0 - 2\Delta_{\text{fab}} = (a - 2R_0) - w_0 + w_{\min} = w_{\min}$$
を満たす。GaN標準条件（$a = 175\ \text{nm}, R_0 = 42\ \text{nm} \implies w_0 = 91\ \text{nm}, w_{\min} = 40\ \text{nm}$）において、誤差ゼロ時（$\Delta_{\text{fab}}=0$）の許容上限は $(w_0 - w_{\min})/a = 51 / 175 \approx 0.2914$ `[E3:未検算]`、$3\sigma = 9\ \text{nm}$ マージン込みでも $33 / 175 \approx 0.1886$ `[E3:未検算]` となり、L-BFGS-B のボックス境界 $|\theta_m| \le \theta_{\max}$ によって大域的に $w_{ij} \ge 40\ \text{nm}$ が保証される。 $\blacksquare$

---

## 2. 6つのプロジェクト目標を統合した微分可能目的関数 $\mathcal{L}(\mathbf{r}, \mathbf{R})$ の導出

3D FDTD を反復ループ内で毎回回すことなく高速評価・勾配計算を行うため、孔座標 $\mathbf{r} = \{\mathbf{r}_i\}_{i=1}^{N_{\text{hole}}}$ と孔半径 $\mathbf{R} = \{R_i\}_{i=1}^{N_{\text{hole}}}$ に関して完全微分可能な物理情報サロゲート目的関数 $\mathcal{L}(\mathbf{r}, \mathbf{R})$ を定式化する：

$$\mathcal{L}(\mathbf{r}, \mathbf{R}) = w_{\text{rad}} \mathcal{L}_{\text{rad}}(\mathbf{r}, \mathbf{R}) + w_{V,\Gamma} \mathcal{L}_{V,\Gamma}(\mathbf{r}, \mathbf{R}) + w_{\text{SMSR}} \mathcal{L}_{\text{SMSR}}(\mathbf{r}, \mathbf{R}) + w_{\text{DRC}} \mathcal{L}_{\text{DRC}}(\mathbf{r}, \mathbf{R})$$

### 2.1 分極場の解析的ベッセル・フーリエ変換と摂動モード混成モデル
誘電率摂動 $\Delta\varepsilon(\mathbf{r}_\perp) = (1 - n_{\text{GaN}}^2) \sum_{i=1}^{N_{\text{hole}}} \Theta(R_i - |\mathbf{r}_\perp - \mathbf{r}_i|)$ とモード電界包絡線 $\mathbf{E}_\nu(\mathbf{r}_\perp)$（$\nu=0$: 偶対称基本モード、$\nu=1$: 奇対称双極子第1高次モード）の積である分極密度場 $\mathbf{P}_\nu(\mathbf{r}_\perp) = \Delta\varepsilon(\mathbf{r}_\perp)\mathbf{E}_\nu(\mathbf{r}_\perp)$ の2次元フーリエ変換は、円孔の解析的ハンケル変換（1次ベッセル関数 $J_1$）により空間グリッド量子化誤差なしで厳密かつ $C^\infty$ 微分可能に与えられる：

$$\tilde{\mathbf{P}}_\nu(\mathbf{k}_\parallel; \mathbf{r}, \mathbf{R}) = (1 - n_{\text{GaN}}^2) \sum_{i=1}^{N_{\text{hole}}} 2\pi R_i^2 \frac{J_1(|\mathbf{k}_\parallel| R_i)}{|\mathbf{k}_\parallel| R_i} \mathbf{E}_\nu(\mathbf{r}_i) e^{-i \mathbf{k}_\parallel \cdot \mathbf{r}_i}$$

さらに、加工誤差（非対称摂動 $\boldsymbol{\delta}_r, \boldsymbol{\delta}_R$）が印加された際、フラットバンド系でモード体積 $V_m$ が大きく歪む物理的本質は **「基本モード $\mathbf{E}_0$ と近傍奇対称モード $\mathbf{E}_1$ の摂動混成（Mode Mixing）および局所ホットスポット化」** である。1次摂動論により、摂動混成振幅 $c_{01}(\mathbf{r}, \mathbf{R})$ はモード間結合行列要素 $V_{10}$ とモード間波長分離 $\Delta\lambda_{01}$ の比で与えられる：

$$c_{01}(\mathbf{r}, \mathbf{R}) = \frac{\langle \mathbf{E}_1 | \Delta\varepsilon(\mathbf{r}, \mathbf{R}) | \mathbf{E}_0 \rangle}{\Delta\omega_{01} / \omega_0} \propto \frac{\lambda_0}{\Delta\lambda_{01}(\mathbf{r})} \sum_{i=1}^{N_{\text{hole}}} \pi R_i^2 \mathbf{E}_1^*(\mathbf{r}_i) \cdot \mathbf{E}_0(\mathbf{r}_i)$$

混成後の実効基本モード電界は $\mathbf{E}_{\text{pert}}(\mathbf{r}_\perp) = \frac{\mathbf{E}_0(\mathbf{r}_\perp) + c_{01}\mathbf{E}_1(\mathbf{r}_\perp)}{\sqrt{1 + |c_{01}|^2}}$ となり、これにより重心シフト $\Delta r_{\text{cm}} \propto \frac{2\text{Re}(c_{01})}{1+|c_{01}|^2} W_x$ およびピーク電界強度の非対称スパイク（$V_m$ の急減・変動）が定量的に記述される。

---

### 2.2 項1：面外放射損失・下地基板エバネッセント漏洩項 $\mathcal{L}_{\text{rad}}$
面外放射損失は、**①上部空気ライトコーン内積分（$|\mathbf{k}_\parallel| < k_0$）** と、**②下部有限犠牲層 $\text{Sac\_t}$ を介した下地基板（屈折率 $n_{\text{sub}}$：エアブリッジGaN基板では $n_{\text{sub}} = 2.40$、サファイア下地では $n_{\text{sub}} = 1.78$）へのエバネッセントトンネリング漏洩（$k_0 < |\mathbf{k}_\parallel| < n_{\text{sub}}k_0$）** の和で決定される。
ここで REF-04（Merging-BIC）の理論に基づき、動径基底変調によって偶発的BICの波数半径 $k_{\text{acc}}(\boldsymbol{\theta})$ が $\Gamma$ 点（$k_\parallel=0$）へ合体するときの遠視野放射結合重み $W_{\text{BIC}}(\mathbf{k}_\parallel; \boldsymbol{\theta})$ を導入する：

$$W_{\text{BIC}}(\mathbf{k}_\parallel; \boldsymbol{\theta}) = \sqrt{1 - \left(\frac{k_\parallel}{k_0}\right)^2} \left[ c_2 \left(\frac{k_\parallel}{k_0}\right)^2 \left\{\left(\frac{k_\parallel}{k_0}\right)^2 - \left(\frac{k_{\text{acc}}(\boldsymbol{\theta})}{k_0}\right)^2\right\}^2 + \eta_{\text{sym}}(\mathbf{r}, \mathbf{R}) \right]$$

合体条件 $k_{\text{acc}}(\boldsymbol{\theta}) \to 0$ かつ対称性保持時（$\eta_{\text{sym}} \to 0$）には、ライトコーン中心での放射減衰率スケーリングが通常の $\gamma_{\text{rad}} \propto k_\parallel^2$ から **$\gamma_{\text{rad}} \propto k_\parallel^6$（$Q_{\text{rad}} \propto k_\parallel^{-6}$）** へと4次改善される。全波数積分 $I_{\text{tot}} = \iint_{\text{BZ}} |\tilde{\mathbf{P}}_0(\mathbf{k}_\parallel)|^2 d^2k_\parallel$ で規格化した両漏洩率は次式となる：

$$\eta_{\text{LC}}(\mathbf{r}, \mathbf{R}) = \frac{1}{I_{\text{tot}}} \iint_{|\mathbf{k}_\parallel| < k_0} W_{\text{BIC}}(\mathbf{k}_\parallel; \boldsymbol{\theta}) \left|\tilde{\mathbf{P}}_0(\mathbf{k}_\parallel; \mathbf{r}, \mathbf{R})\right|^2 d^2k_\parallel$$

$$\eta_{\text{sub}}(\mathbf{r}, \mathbf{R}) = \frac{C_{\text{sub}}}{I_{\text{tot}}} \iint_{k_0 < |\mathbf{k}_\parallel| < n_{\text{sub}} k_0} \exp\left(-2\sqrt{k_\parallel^2 - k_0^2}\,\text{Sac\_t}\right) \left|\tilde{\mathbf{P}}_0(\mathbf{k}_\parallel; \mathbf{r}, \mathbf{R})\right|^2 d^2k_\parallel$$

ここで $C_{\text{sub}} = \frac{4 n_{\text{sub}}^2}{n_{\text{GaN}}^2 + n_{\text{sub}}^2}$ である。特にエアブリッジ＋GaN基板（$n_{\text{sub}}=2.40, \text{Sac\_t}=400\ \text{nm}$）では、主モード波数 $k_\parallel \approx |\mathbf{K}_1| \approx 1.69 k_0$ における減衰因子が $\exp(-2\sqrt{1.69^2 - 1} k_0 \cdot 400\ \text{nm}) \approx \exp(-15.6) \approx 1.6\times 10^{-7}$ `[E3:未検算]` となる一方、モアレ折り返しで生じる $k_\parallel \gtrsim 1.05 k_0$ 近傍の低波数裾野成分は $\exp(-2\kappa_z \text{Sac\_t}) \sim 10^{-2}$ `[E3:未検算]` で基板へ漏洩するため、$\eta_{\text{sub}}$ の直接最小化が下地ロバスト性確保の鍵となる。以上より項1を次式で定義する：

$$\mathcal{L}_{\text{rad}}(\mathbf{r}, \mathbf{R}) = \eta_{\text{LC}}(\mathbf{r}, \mathbf{R}) + \eta_{\text{sub}}(\mathbf{r}, \mathbf{R}) + \eta_{\text{scat}}(\mathbf{r}, \mathbf{R})$$

---

### 2.3 項2：モード体積ターゲット窓＆誘電体閉じ込め項 $\mathcal{L}_{V,\Gamma}$
1. **モード体積 $V_m$ とホットスポット・混成補正**:
   スラブ有効厚を $t_{\text{eff}} = t + \frac{\lambda_0}{2\pi\sqrt{n_{\text{GaN}}^2 - 1}}$ とし、摂動混成電界 $\mathbf{E}_{\text{pert}}$ の包絡線幅 $W_x, W_y$ と孔境界での4次モーメント（逆参加率 $\text{IPR} = \sum_i |\mathbf{E}(\mathbf{r}_i)|^4 / (\sum_i |\mathbf{E}(\mathbf{r}_i)|^2)^2$）およびモード混成ピーク増大因子 $(1 + \sqrt{2}|c_{01}|)^2$ を用いて、無次元モード体積 $\tilde{V}_m = V_m / (\lambda_0/n_{\text{GaN}})^3$ を次式で評価する：
   $$\tilde{V}_m(\mathbf{r}, \mathbf{R}) = \left(\frac{n_{\text{GaN}}}{\lambda_0}\right)^3 \frac{\pi t_{\text{eff}} W_x(\mathbf{r}, \mathbf{R}) W_y(\mathbf{r}, \mathbf{R}) \Gamma_{\text{GaN}}(\mathbf{r}, \mathbf{R})}{\left(1 + \gamma_{\text{mix}} |c_{01}(\mathbf{r}, \mathbf{R})|\right) \left(1 + \gamma_{\text{ipr}} \text{IPR}(\mathbf{r}, \mathbf{R})\right)}$$
2. **GaN誘電体閉じ込め率 $\Gamma_{\text{GaN}}$**:
   空気孔領域への電界しみ出し率 $1 - \Gamma_{\text{GaN}}$（目標 $\Gamma_{\text{GaN}} \ge 80\% \iff 1 - \Gamma_{\text{GaN}} \le 0.20$）は次式で与えられる：
   $$1 - \Gamma_{\text{GaN}}(\mathbf{r}, \mathbf{R}) = \frac{\sum_{i=1}^{N_{\text{hole}}} \pi R_i^2 \left|\mathbf{E}_{\text{pert}}(\mathbf{r}_i)\right|^2}{n_{\text{GaN}}^2 \pi W_x W_y - (n_{\text{GaN}}^2 - 1) \sum_{i=1}^{N_{\text{hole}}} \pi R_i^2 \left|\mathbf{E}_{\text{pert}}(\mathbf{r}_i)\right|^2}$$
   これらを統合し、ターゲット窓 $\tilde{V}_m \in [1.5, 5.0]$（中心目標 $\tilde{V}_{\text{target}} = 2.50$）、$\Gamma_{\text{GaN}} \ge 0.80$、および重心ズレ $\Delta r_{\text{cm}} \le 0.5a$ を守る目的関数項を次式とする：
   $$\mathcal{L}_{V,\Gamma}(\mathbf{r}, \mathbf{R}) = \left(\frac{\tilde{V}_m - \tilde{V}_{\text{target}}}{\tilde{V}_{\text{target}}}\right)^2 + \beta_V \left[\max(0, 1.5 - \tilde{V}_m)^2 + \max(0, \tilde{V}_m - 5.0)^2\right] + \beta_\Gamma \left(1 - \Gamma_{\text{GaN}}\right) + \beta_{\text{cm}} \frac{\|\mathbf{r}_{\text{cm}}\|_2^2}{(0.5a)^2}$$

---

### 2.4 項3：単一モード選択性項 $\mathcal{L}_{\text{SMSR}}$
基本モード（偶対称）と第1高次モード（奇対称双極子）の漏洩比 $Q_0 / Q_1 = \eta_{\text{leak}}^{(1)} / \eta_{\text{leak}}^{(0)} \ge 5.0$、およびケクレ渦変調振幅 $\|\boldsymbol{\theta}_{\text{kek}}\|_2$ が開くディラック質量ギャップに対応する波長分離 $\Delta\lambda_{01}(\boldsymbol{\theta}) \ge 3.0\ \text{nm}$ を確保するため、滑らかなソフトプラス関数を用いて次式を定義する：

$$\mathcal{L}_{\text{SMSR}}(\mathbf{r}, \mathbf{R}) = \frac{1}{\tau} \ln\left(1 + \exp\left[\tau\left(5.0 - \frac{\eta_{\text{leak}}^{(1)}(\mathbf{r}, \mathbf{R})}{\eta_{\text{leak}}^{(0)}(\mathbf{r}, \mathbf{R})}\right)\right]\right) + \frac{1}{\tau} \ln\left(1 + \exp\left[\tau\left(3.0\ \text{nm} - \Delta\lambda_{01}(\mathbf{r})\right)\right]\right)$$

---

### 2.5 項4：加工制約バリア項 $\mathcal{L}_{\text{DRC}}$
最近接孔ペア $(i,j) \in \mathcal{E}_{\text{nn}}$ の壁厚 $w_{ij}(\mathbf{r}, \mathbf{R}) = \|\mathbf{r}_i - \mathbf{r}_j\|_2 - (R_i + R_j)$ に対し、最小壁厚 $w_{\min} = 40\ \text{nm}$（＋安全マージン $w_{\text{margin}} = 5.0\ \text{nm}$）を守る滑らかな指数・対数（ソフトプラス）バリア項を課す：

$$\mathcal{L}_{\text{DRC}}(\mathbf{r}, \mathbf{R}) = \sum_{(i,j) \in \mathcal{E}_{\text{nn}}} \left(\frac{\delta_{\text{drc}}}{a}\right)^2 \ln\left(1 + \exp\left(\frac{w_{\min} + w_{\text{margin}} - w_{ij}(\mathbf{r}, \mathbf{R})}{\delta_{\text{drc}}}\right)\right) \quad (\delta_{\text{drc}} = 2.0\ \text{nm})$$

---

## 3. 加工誤差（$\sigma_{\text{pos}}, \sigma_r = 3\text{〜}5\ \text{nm}$）に対するロバスト化手法

### 3.1 ノイズ注入期待値＋分散ペナルティ最適化と勾配導出
位置誤差 $\boldsymbol{\delta}_r \sim \mathcal{N}(\mathbf{0}, \sigma_{\text{pos}}^2 \mathbf{I}_{2N_{\text{hole}}})$ と孔径誤差 $\boldsymbol{\delta}_R \sim \mathcal{N}(\mathbf{0}, \sigma_r^2 \mathbf{I}_{N_{\text{hole}}})$ の同時摂動下で、以下のロバスト目的関数 $\mathcal{J}_{\text{rob}}(\boldsymbol{\theta})$ を最小化する：

$$\min_{\boldsymbol{\theta} \in \mathbb{R}^M} \ \mathcal{J}_{\text{rob}}(\boldsymbol{\theta}) = \mathbb{E}_{\boldsymbol{\delta}_r, \boldsymbol{\delta}_R}\left[\mathcal{L}\big(\mathbf{r}(\boldsymbol{\theta}) + \boldsymbol{\delta}_r,\, R_0\mathbf{1} + \boldsymbol{\delta}_R\big)\right] + \lambda_{\text{var}}\,\text{Var}_{\boldsymbol{\delta}_r, \boldsymbol{\delta}_R}\left[\frac{V_m(\boldsymbol{\theta}, \boldsymbol{\delta}_r, \boldsymbol{\delta}_R)}{V_{m,\text{ideal}}(\boldsymbol{\theta})}\right] + \lambda_{\text{curv}} \sum_{m=1}^{M} L_m^2 \theta_m^2$$

**【Reparameterization Trick と共通乱数（CRN）アンサンブル勾配】**
標準正規乱数シード群 $\{\boldsymbol{\epsilon}_r^{(s)}, \boldsymbol{\epsilon}_R^{(s)}\}_{s=1}^S$（$S=20$）を固定すると、摂動構造は $\mathbf{r}^{(s)}(\boldsymbol{\theta}) = \mathbf{r}^{(0)} + \mathbf{\Phi}\boldsymbol{\theta} + \sigma_{\text{pos}}\boldsymbol{\epsilon}_r^{(s)}$, $\mathbf{R}^{(s)} = R_0\mathbf{1} + \sigma_r\boldsymbol{\epsilon}_R^{(s)}$ と決定的関数になる。ここで $\mathbf{\Phi} = \frac{\partial \mathbf{r}}{\partial \boldsymbol{\theta}} \in \mathbb{R}^{2N_{\text{hole}} \times M}$ は定数基底ヤコビアンである。相対モード体積を $\nu^{(s)}(\boldsymbol{\theta}) = V_m(\mathbf{r}^{(s)}(\boldsymbol{\theta}), \mathbf{R}^{(s)}) / V_{m,\text{ideal}}(\boldsymbol{\theta})$、標本平均を $\bar{\nu}(\boldsymbol{\theta}) = \frac{1}{S}\sum_{s=1}^S \nu^{(s)}(\boldsymbol{\theta})$ とすると、$\boldsymbol{\theta}$ に関する厳密なアンサンブル勾配は連鎖律により次式となる：

$$\nabla_{\boldsymbol{\theta}} \mathcal{J}_{\text{rob}}(\boldsymbol{\theta}) = \frac{1}{S}\sum_{s=1}^{S} \mathbf{\Phi}^\top \nabla_{\mathbf{r}} \mathcal{L}\big(\mathbf{r}^{(s)}(\boldsymbol{\theta}), \mathbf{R}^{(s)}\big) + \frac{2\lambda_{\text{var}}}{S-1} \sum_{s=1}^{S} \left(\nu^{(s)}(\boldsymbol{\theta}) - \bar{\nu}(\boldsymbol{\theta})\right) \nabla_{\boldsymbol{\theta}} \nu^{(s)}(\boldsymbol{\theta}) + 2\lambda_{\text{curv}} \mathbf{L}^2 \boldsymbol{\theta}$$

さらに2次テイラー展開 $\mathbb{E}[\mathcal{L}(\mathbf{r}+\boldsymbol{\delta}_r, \mathbf{R}+\boldsymbol{\delta}_R)] \approx \mathcal{L}(\mathbf{r}, R_0\mathbf{1}) + \frac{\sigma_{\text{pos}}^2}{2}\text{Tr}(\nabla_{\mathbf{r}}^2 \mathcal{L}) + \frac{\sigma_r^2}{2}\text{Tr}(\nabla_{\mathbf{R}}^2 \mathcal{L})$ が示す通り、本手法は実空間および孔径空間の **ヘッセ曲率（トレース）を同時に最小化**し、誤差に敏感な鋭い局所最適解（Over-optimized peak）を自動的に排除して平坦なロバスト解（Flat minima）を見出す。

---

### 3.2 「穴の位置 $\mathbf{r}_i$ の最適化」によって「穴の半径ゆらぎ $\sigma_r$ に対する感度」まで低減できる物理機構の証明

**【定理】** すべての孔半径を $R_0$ に固定し、孔の中心座標 $\mathbf{r}_i(\boldsymbol{\theta})$ のみを動かす最適化によって、孔径ゆらぎ $\Delta R_i \sim \mathcal{N}(0, \sigma_r^2)$ に起因する共振周波数ゆらぎ $\text{Var}[\Delta\omega/\omega_0]$、境界散乱損失 $\langle \gamma_{\text{scat}} \rangle$、およびモード体積変動 $\text{Var}[\Delta V_m / V_m]$ を最小化できる。

**【証明】**
1. **境界移動摂動論による孔径感度係数の導出**:
   誘電体界面の微小移動に関する厳密な摂動公式（Johnson et al., 2002）より、各孔 $i$ の半径が $R_0 \to R_0 + \Delta R_i$（$\mathbb{E}[\Delta R_i]=0, \mathbb{E}[\Delta R_i \Delta R_j] = \sigma_r^2 \delta_{ij}$）だけ独立にゆらいだときの1次周波数シフトおよび高次モード $\mathbf{E}_1$ への摂動結合行列要素は、孔境界 $\partial\Omega_i = \{|\mathbf{r}_\perp - \mathbf{r}_i| = R_0\}$ 上の線積分で表される：
   $$\frac{\Delta\omega}{\omega_0} = -\frac{1}{2U_{\text{tot}}} \sum_{i=1}^{N_{\text{hole}}} \Delta R_i \int_{-t/2}^{t/2} dz \oint_{\partial\Omega_i} \left[ \Delta\varepsilon |\mathbf{E}_\parallel|^2 - \Delta(\varepsilon^{-1}) |\mathbf{D}_\perp|^2 \right] dl = \sum_{i=1}^{N_{\text{hole}}} \alpha_i(\mathbf{r}) \Delta R_i$$
   $$c_{01}(\boldsymbol{\delta}_R) = \frac{1}{\Delta\omega_{01}} \sum_{i=1}^{N_{\text{hole}}} \Delta R_i \oint_{\partial\Omega_i} \Delta\varepsilon\, \mathbf{E}_1^* \cdot \mathbf{E}_0\, dl = \frac{\lambda_0}{\Delta\lambda_{01}(\mathbf{r})} \sum_{i=1}^{N_{\text{hole}}} \beta_i(\mathbf{r}) \Delta R_i$$
   ここで感度係数 $\alpha_i(\mathbf{r}), \beta_i(\mathbf{r})$ は孔 $i$ の境界上の局所電界エネルギー密度 $|\mathbf{E}_0(\mathbf{r}_i)|^2$ に比例する。

2. **分散の定式化とコーシー・シュワルツ不等式による分解**:
   $\Delta R_i$ の独立性より、孔径ゆらぎ $\sigma_r$ に対する周波数分散、散乱損失期待値、およびモード混成分散はすべて $|\mathbf{E}_0(\mathbf{r}_i)|^4$ の総和に帰着する：
   $$\text{Var}_{\boldsymbol{\delta}_R}\left[\frac{\Delta\omega}{\omega_0}\right] \propto \sigma_r^2 \sum_{i=1}^{N_{\text{hole}}} |\mathbf{E}_0(\mathbf{r}_i)|^4, \qquad \text{Var}_{\boldsymbol{\delta}_R}\left[\frac{\Delta V_m}{V_m}\right] \propto \sigma_r^2 \left(\frac{\lambda_0}{\Delta\lambda_{01}(\mathbf{r})}\right)^2 \sum_{i=1}^{N_{\text{hole}}} |\mathbf{E}_0(\mathbf{r}_i)|^4$$
   ここで、空気孔全体への電界しみ出し量 $\sum_{i=1}^{N_{\text{hole}}} \pi R_0^2 |\mathbf{E}_0(\mathbf{r}_i)|^2 \propto 1 - \Gamma_{\text{GaN}}(\mathbf{r})$ と、孔電界の有効参加孔数（Participation Ratio）$N_{\text{eff}}(\mathbf{r}) = \frac{(\sum_i |\mathbf{E}_0(\mathbf{r}_i)|^2)^2}{\sum_i |\mathbf{E}_0(\mathbf{r}_i)|^4}$ を用いると、コーシー・シュワルツの不等式より次の恒等関係が成り立つ：
   $$\text{Var}_{\boldsymbol{\delta}_R}\left[\frac{\Delta V_m}{V_m}\right] \propto \sigma_r^2 \cdot \underbrace{\left(1 - \Gamma_{\text{GaN}}(\mathbf{r})\right)^2}_{\text{① 節配置効果}} \cdot \underbrace{\frac{1}{N_{\text{eff}}(\mathbf{r})}}_{\text{② 包絡線分散効果}} \cdot \underbrace{\left(\frac{\lambda_0}{\Delta\lambda_{01}(\mathbf{r})}\right)^2}_{\text{③ トポロジカルギャップ効果}}$$

3. **孔位置 $\mathbf{r}_i(\boldsymbol{\theta})$ による3重の感度低減機構**:
   上式右辺の3つの因子はすべて **孔の中心座標 $\mathbf{r}_i(\boldsymbol{\theta})$ の関数** である：
   - **① 電界の節（Node）への孔配置**: 内周・中間リングの孔位置 $\mathbf{r}_i$ を定在波電界の節へシフトさせることで $\Gamma_{\text{GaN}}(\mathbf{r})$ が $74\% \to 86\%$ `[E3:未検算]` へ向上し、境界上の電界二乗項 $(1-\Gamma_{\text{GaN}})^2$ が約 $1/3.5$ `[E3:未検算]` に縮小する。
   - **② 参加孔数 $N_{\text{eff}}$ の拡大（統計的自己平均化）**: ボウタイや点欠陥では少数の最内周孔（$N_{\text{eff}} \approx 6$ `[E3:未検算]`）に電界が集中するのに対し、モアレ・ケクレ包絡線で $V_m \approx 2.4\,(\lambda/n)^3$ に制御すると $N_{\text{eff}} \approx 45$ `[E3:未検算]` 個の孔に電界が均等分散され、中心極限定理により統計ゆらぎが $6/45 \approx 1/7.5$ `[E3:未検算]` に圧縮される。
   - **③ ケクレ渦変調によるモード分離 $\Delta\lambda_{01}$ の拡大**: トポロジカル中ギャップを広げて $\Delta\lambda_{01} \ge 4.5\ \text{nm}$ `[E3:未検算]` を確保することで、半径ゆらぎによる高次モード混成が抑制される。
   以上により、孔半径 $R_0$ を均一に固定したまま孔位置 $\mathbf{r}_i$ を最適化するだけで、孔径ゆらぎ $\sigma_r$ に対する感度を劇的に低減できることが証明された。 $\blacksquare$

---

## 4. HP Z840（20コアCPU・RAM 128 GB）における実装ワークフロー

| ステージ | ソルバ・計算内容 | 設計空間・並列構成 (HP Z840: Xeon 20コア / 128 GB) | 計算時間 `[E3:未検算]` |
| :--- | :--- | :--- | :--- |
| **Stage 1**: 高速波数空間ロバスト勾配最適化 | `prototype_optimizer.py`（ベッセル解析FFT＋摂動混成サロゲート＋20シードCRNノイズ注入 L-BFGS-B） | $M=8$ 対称基底変数、ベクトル化バッチ勾配評価（1ステップあたり 21構造×9点微係数を一括計算） | **約 3〜10 秒** `[E3:未検算]` |
| **Stage 2A**: 3D FDTD 局所応答曲面（RSM）校正 | Meep 3D FDTD (`res=80` [格子 $12.5\ \text{nm}$], `eps_averaging=True`, 鏡映対称利用) | Stage 1 ヘッセ固有上位 $M_{\text{sub}}=4$ 主軸に対し中心複合計画15点を `mpirun -np 4` × 5ジョブ同時並列実行 | **約 1.5〜2.0 時間** `[E3:未検算]` |
| **Stage 2B**: モンテカルロ最終ロバスト検証 | Meep 3D FDTD（無対称フル3Dセル、`Sac_t=400 nm` 下部GaN基板込み、$\sigma=3.0, 5.0\ \text{nm}$） | 最終最適解 $\boldsymbol{\theta}^*$ に対して乱数 20シード×2水準を 5並列バッチ実行し、$Q_{\text{robust}}$ と $|\Delta V_m|/V_m \le 20\%$ を確定 | **約 3.0〜4.0 時間** `[E3:未検算]` |
