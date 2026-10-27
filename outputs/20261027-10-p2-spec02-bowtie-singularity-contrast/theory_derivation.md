
# 埋め込みヘテロ（BH）誘電体ボウタイ共振器における電界特異点・偏光選択則およびモード体積スケーリングの理論導出

> **対応方針**: `research_policy.md` §3.2, §5.2, §5.3, §9 (P2-②, RQ2)
> **関連資料**: `REF-01_Ouyang2024_Nature.summary.md` (`[E1]`), `SPEC-02_AML-EB-MPhC.summary.md` (`[E3]`)

---

## 1. 任意屈折率対 $(n_1, n_2)$ に対する直交2偏光固有モードと超越固有値方程式の完全導出

### 1.1 幾何学設定と準静電ラプラス方程式
中心 $(x, y) = (0, 0)$ で頂角 $\theta_{\text{bt}}$ をなして対向する領域 $\Omega_1$（屈折率 $n_1 = n_{\text{core}}$, 誘電率 $\varepsilon_1 = \varepsilon_0 n_1^2$）と、それに直交する領域 $\Omega_2$（屈折率 $n_2 = n_{\text{clad}}$, 誘電率 $\varepsilon_2 = \varepsilon_0 n_2^2$、ただし $n_1 > n_2$）を考える。円筒座標 $(\rho, \phi, z)$ における各領域の定義は以下の通りである：
- **領域 $\Omega_1$（高屈折率コア $n_1$、$x$ 軸対向くさび）**:
  $$\Omega_1^+ : -\frac{\theta_{\text{bt}}}{2} \le \phi \le \frac{\theta_{\text{bt}}}{2}, \qquad \Omega_1^- : \pi - \frac{\theta_{\text{bt}}}{2} \le \phi \le \pi + \frac{\theta_{\text{bt}}}{2}$$
- **領域 $\Omega_2$（低屈折率クラッド $n_2$、$y$ 軸対向くさび）**:
  $$\Omega_2^+ : \frac{\theta_{\text{bt}}}{2} < \phi < \pi - \frac{\theta_{\text{bt}}}{2}, \qquad \Omega_2^- : -\pi + \frac{\theta_{\text{bt}}}{2} < \phi < -\frac{\theta_{\text{bt}}}{2}$$

くさび先端近傍の極限 $k_0 \rho \ll 1$（$k_0 = 2\pi/\lambda_0$）において、$z$ 方向に一様な TE 偏光モード（$E_z = 0, H_x = H_y = 0$）の電界 $\mathbf{E}(\rho, \phi) = -\nabla \Phi(\rho, \phi)$ は、静電ポテンシャル $\Phi(\rho, \phi)$ に関する2次元ラプラス方程式に帰着する：
$$\nabla_\perp^2 \Phi = \frac{1}{\rho}\frac{\partial}{\partial \rho}\left(\rho \frac{\partial \Phi}{\partial \rho}\right) + \frac{1}{\rho^2}\frac{\partial^2 \Phi}{\partial \phi^2} = 0$$

電界が先端 $\rho \to 0$ で特異性 $|\mathbf{E}| \propto (k_0 \rho)^{-l}$ ($0 < l < 1$) を持ち、かつ $\rho \to 0$ での局所静電エネルギー $\int_0^{\rho_0} \varepsilon |\mathbf{E}|^2 \rho\,d\rho \propto \int_0^{\rho_0} \rho^{1-2l} d\rho$ が有限（可積分）となるためには、変数分離解のべき乗指数を $\nu = 1 - l \in (0, 1)$ として以下のように置くことができる：
$$\Phi(\rho, \phi) = -\frac{C}{k_0 (1 - l)} (k_0 \rho)^{1 - l} \psi(\phi)$$
このとき、動径成分 $E_\rho$（界面接線成分）および方位角成分 $E_\phi$（界面法線成分）は次式で与えられる：
$$E_\rho(\rho, \phi) = -\frac{\partial \Phi}{\partial \rho} = C (k_0 \rho)^{-l} \psi(\phi), \qquad E_\phi(\rho, \phi) = -\frac{1}{\rho}\frac{\partial \Phi}{\partial \phi} = \frac{C}{1 - l} (k_0 \rho)^{-l} \psi'(\phi)$$
ラプラス方程式より、角度関数 $\psi(\phi)$ は調和振動子型微分方程式を満たす：
$$\psi''(\phi) + (1 - l)^2 \psi(\phi) = 0, \qquad \nu \equiv 1 - l$$

界面 $\phi = \pm \frac{\theta_{\text{bt}}}{2}$ および $\phi = \pi \pm \frac{\theta_{\text{bt}}}{2}$ におけるマクスウェル境界条件は、電界接線成分 $E_\rho$ の連続性と、電束密度法線成分 $D_\phi = \varepsilon E_\phi$ の連続性である：
$$\left. E_\rho \right\vert{}_{\Omega_1} = \left. E_\rho \right\vert{}_{\Omega_2} \iff \psi_1\left(\frac{\theta_{\text{bt}}}{2}\right) = \psi_2\left(\frac{\theta_{\text{bt}}}{2}\right)$$
$$\left. \varepsilon_1 E_\phi \right\vert{}_{\Omega_1} = \left. \varepsilon_2 E_\phi \right\vert{}_{\Omega_2} \iff n_1^2 \psi'_1\left(\frac{\theta_{\text{bt}}}{2}\right) = n_2^2 \psi'_2\left(\frac{\theta_{\text{bt}}}{2}\right)$$

---

### 1.2 Mode I：Symmetric $E_x$ モード（くさび対向軸に沿う主偏光 / Slot-like 境界条件）
電界 $E_x$ が $x$ 軸（$\phi=0$）および $y$ 軸（$\phi=\pi/2$）に関して偶対称となる基本特異モードでは、ポテンシャル $\Phi$（したがって $E_\rho \propto \psi(\phi)$）は $\phi = 0$ に関して偶関数（$\psi(-\phi) = \psi(\phi)$）、$\phi = \pi/2$ に関して奇関数（$\psi(\pi - \phi) = -\psi(\phi)$）となる。
したがって、全4領域における角度関数 $\psi(\phi)$ は定数 $A_1, A_2$ を用いて次のように書ける：
$$\psi(\phi) = \begin{cases}
A_1 \cos\left[(1 - l)\phi\right] & (\phi \in \Omega_1^+) \\
-A_1 \cos\left[(1 - l)(\pi - \phi)\right] & (\phi \in \Omega_1^-) \\
A_2 \sin\left[(1 - l)\left(\frac{\pi}{2} - \phi\right)\right] & (\phi \in \Omega_2^+) \\
A_2 \sin\left[(1 - l)\left(\frac{\pi}{2} + \phi\right)\right] & (\phi \in \Omega_2^-)
\end{cases}$$

界面 $\phi = \theta_{\text{bt}}/2$ における境界条件を適用すると：
1. **$E_\rho$ 連続条件**:
   $$A_1 \cos\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right] = A_2 \sin\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right] \implies \alpha_{\text{I}} \equiv \frac{A_1}{A_2} = \frac{\sin\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right]}{\cos\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right]}$$
2. **$D_\phi = \varepsilon E_\phi$ 連続条件**:
   $$-n_1^2 (1 - l) A_1 \sin\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right] = -n_2^2 (1 - l) A_2 \cos\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right]$$

上式から $A_1 / A_2$ を消去すると、**Mode I（$E_x$ 主偏光）の超越固有値方程式**が得られる：
$$\tan\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right] \tan\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right] = \left(\frac{n_2}{n_1}\right)^2 = \frac{\varepsilon_2}{\varepsilon_1} \qquad \text{(Eq. 1-I)}$$

規格化定数を $A_2 = 1, A_1 = \alpha_{\text{I}}$ と置けば、円筒座標成分 $(E_\rho, E_\phi)$ の完全解は以下の通りである：
$$E_\rho(\rho, \phi) = C (k_0\rho)^{-l} \begin{cases}
\alpha_{\text{I}} \cos[(1-l)\phi] & (\phi \in \Omega_1^+) \\
-\alpha_{\text{I}} \cos[(1-l)(\pi-\phi)] & (\phi \in \Omega_1^-) \\
\sin[(1-l)(\frac{\pi}{2}-\phi)] & (\phi \in \Omega_2^+) \\
\sin[(1-l)(\frac{\pi}{2}+\phi)] & (\phi \in \Omega_2^-)
\end{cases}$$
$$E_\phi(\rho, \phi) = C (k_0\rho)^{-l} \begin{cases}
-\alpha_{\text{I}} \sin[(1-l)\phi] & (\phi \in \Omega_1^+) \\
-\alpha_{\text{I}} \sin[(1-l)(\pi-\phi)] & (\phi \in \Omega_1^-) \\
-\cos[(1-l)(\frac{\pi}{2}-\phi)] & (\phi \in \Omega_2^+) \\
\cos[(1-l)(\frac{\pi}{2}+\phi)] & (\phi \in \Omega_2^-)
\end{cases}$$
さらに直交座標基底への変換 $E_x = E_\rho \cos\phi - E_\phi \sin\phi$, $E_y = E_\rho \sin\phi + E_\phi \cos\phi$ と三角関数の加法定理 $\cos[(1-l)\phi]\cos\phi + \sin[(1-l)\phi]\sin\phi = \cos(l\phi)$ 等を適用すると、REF-01 Eq.(4) の一般屈折率拡張形が導かれる：
$$E_x(\rho, \phi) = C (k_0\rho)^{-l} \begin{cases}
\alpha_{\text{I}} \cos(l\phi) & (\phi \in \Omega_1^+) \\
\alpha_{\text{I}} \cos[l(\pi-\phi)] & (\phi \in \Omega_1^-) \\
\cos[l(\frac{\pi}{2}-\phi)] & (\phi \in \Omega_2^+) \\
\cos[l(\frac{\pi}{2}+\phi)] & (\phi \in \Omega_2^-)
\end{cases}, \qquad
E_y(\rho, \phi) = C (k_0\rho)^{-l} \begin{cases}
\alpha_{\text{I}} \sin(l\phi) & (\phi \in \Omega_1^+) \\
-\alpha_{\text{I}} \sin[l(\pi-\phi)] & (\phi \in \Omega_1^-) \\
-\sin[l(\frac{\pi}{2}-\phi)] & (\phi \in \Omega_2^+) \\
\sin[l(\frac{\pi}{2}+\phi)] & (\phi \in \Omega_2^-)
\end{cases}$$

---

### 1.3 Mode II：Symmetric $E_y$ モード（双対境界条件と Anti-Slot 特異モードの成立条件）
次に、主偏光が $y$ 方向（$E_y$ が偶対称）である Mode II を導出する。ポテンシャル $\Phi$（および $E_\rho \propto \psi(\phi)$）は $\phi = 0$ に関して奇関数（$\psi(-\phi) = -\psi(\phi)$）、$\phi = \pi/2$ に関して偶関数（$\psi(\pi - \phi) = \psi(\phi)$）となるため、第1象限 $0 \le \phi \le \pi/2$ における角度関数は：
$$\psi_1(\phi) = B_1 \sin\left[(1 - l)\phi\right] \quad \left(0 \le \phi \le \frac{\theta_{\text{bt}}}{2}\right), \qquad \psi_2(\phi) = B_2 \cos\left[(1 - l)\left(\frac{\pi}{2} - \phi\right)\right] \quad \left(\frac{\theta_{\text{bt}}}{2} < \phi \le \frac{\pi}{2}\right)$$

界面 $\phi = \theta_{\text{bt}}/2$ での境界条件 $E_\rho$ 連続および $n_1^2 \psi'_1 = n_2^2 \psi'_2$ を適用すると：
$$\alpha_{\text{II}} \equiv \frac{B_1}{B_2} = \frac{\cos\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right]}{\sin\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right]}, \qquad n_1^2 B_1 \cos\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right] = n_2^2 B_2 \sin\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right]$$
両式から $B_1 / B_2$ を消去すると、**Mode II（固定座標系における $E_y$ 偶対称モード）の固有値方程式**が得られる：
$$\tan\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right] \tan\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right] = \left(\frac{n_1}{n_2}\right)^2 \qquad \text{(Eq. 1-IIa)}$$

ここで、区間 $0 < l < 1$（すなわち $0 < 1-l < 1$）では、2つの正接関数の引数の和が $\frac{(1-l)\pi}{2} < \frac{\pi}{2}$ となるため、常に $\tan[(1-l)\frac{\pi-\theta_{\text{bt}}}{2}] \tan[(1-l)\frac{\theta_{\text{bt}}}{2}] < 1$ が成り立つ。したがって $n_1 > n_2$ のとき：
1. **同一配置で電界のみを $E_y$ に回転させた場合（Eq. 1-IIa）**: 右辺が $(n_1/n_2)^2 > 1$ となるため $0 < l < 1$ に解は存在せず、$1 - l > 1 \implies l < 0$（先端で $E \propto \rho^{|l|} \to 0$ と減衰する非特異モード）となる。
2. **双対境界条件（Dual Geometry / Anti-Slot 配置）をとった場合**:
   主偏光 $E_y$ に対して特異点（$0 < l < 1$）を発現させ、かつ高屈折率コア内にエネルギーを集中させるには、**領域の役割を双対置換（$\Omega_1 \leftrightarrow \Omega_2$、すなわち高屈折率 InGaAsP コア $n_1$ を $y$ 軸方向に沿う頂角 $\theta_{\text{bt}}$ の連続ブリッジ／くさび対として配置し、低屈折率 $\text{Al}_2\text{O}_3$ くさび $n_2$ を $x$ 軸方向から挟み込む配置）** とする。この双対境界条件下では、主偏光 $E_y$ に対する固有値方程式は：
   $$\tan\left[(1 - l)\frac{\pi - \theta_{\text{bt}}}{2}\right] \tan\left[(1 - l)\frac{\theta_{\text{bt}}}{2}\right] = \left(\frac{n_2}{n_1}\right)^2 < 1 \qquad \text{(Eq. 1-IIb: 双対 Anti-Slot 固有値方程式)}$$
   となり、任意の $\theta_{\text{bt}} \in (0, \pi)$ に対して唯一のべき乗特異解 $l \in (0, 1)$ が存在する。

---

## 2. コア／クラッド局所エネルギー密度比と Slot vs Anti-Slot 偏光選択則の定式化

### 2.1 局所エネルギー密度比の解析解と界面電界成分の不等式
特異モード（Eq. 1-I または双対 Eq. 1-IIb）において、任意の半径 $\rho$ 上での電界二乗強度 $|\mathbf{E}(\rho, \phi)|^2 = E_\rho^2 + E_\phi^2$ は、恒等式 $\cos^2[(1-l)\phi] + \sin^2[(1-l)\phi] = 1$ により、各媒質領域の内部で角度 $\phi$ に依存しない一様な値をとる：
$$|\mathbf{E}_1(\rho)|^2 = C^2 (k_0\rho)^{-2l} \alpha_{\text{I}}^2 \quad (\text{高屈折率コア } n_1), \qquad |\mathbf{E}_2(\rho)|^2 = C^2 (k_0\rho)^{-2l} \quad (\text{低屈折率クラッド } n_2)$$

固有値方程式 $\tan u \tan v = (n_2/n_1)^2$（ただし $u = (1-l)\frac{\theta_{\text{bt}}}{2}$, $v = (1-l)\frac{\pi-\theta_{\text{bt}}}{2}$）を用いて $\alpha_{\text{I}}^2 = \frac{\sin^2 v}{\cos^2 u}$ を変形すると、**高屈折率コア領域 $\Omega_1$ と低屈折率クラッド領域 $\Omega_2$ の局所静電エネルギー密度 $U_e(\mathbf{r}) = \frac{1}{2}\varepsilon(\mathbf{r})|\mathbf{E}(\mathbf{r})|^2$ の比 $\eta_U$** が厳密に導出される：
$$\eta_U \equiv \frac{U_{e,1}(\rho)}{U_{e,2}(\rho)} = \frac{\varepsilon_1 |\mathbf{E}_1(\rho)|^2}{\varepsilon_2 |\mathbf{E}_2(\rho)|^2} = \left(\frac{n_1}{n_2}\right)^2 \frac{\sin^2 v}{\cos^2 u} = \frac{\tan u}{\tan v}\frac{\sin^2 v}{\cos^2 u} = \frac{\sin u \cos u \sin^2 v}{\cos^2 u \sin v \cos v} = \frac{\sin(2v)}{\sin(2u)} = \frac{\sin\left[(1-l)(\pi - \theta_{\text{bt}})\right]}{\sin\left[(1-l)\theta_{\text{bt}}\right]} \qquad \text{(Eq. 2)}$$

この結果は、一般の誘電体界面における接線電界 $E_\parallel$（連続：$E_{1,\parallel} = E_{2,\parallel}$）と法線電束密度 $D_\perp$（連続：$n_1^2 E_{1,\perp} = n_2^2 E_{2,\perp}$）のエネルギー競争からも直接理解できる。界面両側のエネルギー密度差は：
$$U_{e,1} - U_{e,2} = \frac{1}{2}\varepsilon_0 (n_1^2 - n_2^2)\left[ |E_{1,\parallel}|^2 - \left(\frac{n_1}{n_2}\right)^2 |E_{1,\perp}|^2 \right]$$
したがって、**高屈折率コア側の局所エネルギー密度が低屈折率側を上回るための必要十分条件**は次式となる：
$$U_{e,1} > U_{e,2} \quad \Longleftrightarrow \quad |E_{1,\parallel}|^2 > \left(\frac{n_1}{n_2}\right)^2 |E_{1,\perp}|^2 \quad \Longleftrightarrow \quad \theta_{\text{bt}} < 90^\circ \qquad \text{(Eq. 3)}$$

### 2.2 有限先端幅 $w_{\text{tip}}$ における Slot 配置 vs Anti-Slot 配置の比較
中心 $(0, 0)$ が有限寸法 $w_{\text{tip}} \in [1, 10]\ \text{nm}$ を持つとき、中心界面の向きによって以下の2つの相反するレジームが生じる：

| 比較項目 | ① Slot 配置（SPEC-02 現行記述の誤り / ギャップ分断型） | ② Anti-Slot 配置（正しい再設計 / 高屈折率ブリッジ型） |
| :--- | :--- | :--- |
| **中心 $(0,0)$ の構造** | 高屈折率コアが分断され、中心が幅 $w_{\text{tip}}$ の**低屈折率 $\text{Al}_2\text{O}_3$ ギャップ ($n_2=1.65$)** | 中心が幅 $w_{\text{tip}}$ の**連続した高屈折率 InGaAsP ブリッジ ($n_1=3.55$)** で連結 |
| **主偏光 $\mathbf{E}$ と中心界面** | 電界 $\mathbf{E}$ がコア先端界面に**垂直（$E_\parallel = 0, E_\perp \ne 0$）** | 電界 $\mathbf{E}$ がブリッジ側面界面に**平行（$E_\parallel \ne 0, E_\perp = 0$）** |
| **連続条件とエネルギー比** | $D_\perp = \varepsilon_1 E_{1,\perp} = \varepsilon_2 E_{2,\perp}$ 連続より、<br>$\frac{U_{e,\text{core}}}{U_{e,\text{wedge}}} = \left(\frac{n_2}{n_1}\right)^2 = 0.2160 \text{ `[E3:未検算]`}$（逆数 $4.630$ `[E3:未検算]`） | $E_\parallel = E_{1,\parallel} = E_{2,\parallel}$ 連続より、<br>$\frac{U_{e,\text{core}}}{U_{e,\text{wedge}}} = \left(\frac{n_1}{n_2}\right)^2 = 4.630 \text{ `[E3:未検算]`}$ |
| **物理的帰結** | **最大エネルギー密度が低屈折率 $\text{Al}_2\text{O}_3$ ギャップ内に流出**し、活性コア基準の $V_{m,\text{core}}$ が約 $4.6$ 倍悪化 | **最大エネルギー密度が高屈折率 InGaAsP ブリッジ中心に局在**し、$V_{m,\text{core}} = V_{m,\text{global}}$ と高 $\Gamma_{\text{core}}$ を両立 |

---

## 3. 4材料系の特異性指数 $l$ とモード体積 $V_m(w_{\text{tip}}, l)$ のスケーリング評価

### 3.1 4つの材料組み合わせにおける特異性指数 $l$ の定量比較
Eq. (1-I) / (1-IIb) において、$\theta_{\text{bt}} = 90^\circ$ での最大特異性指数は $l_{\max} = 1 - \frac{4}{\pi}\arctan\sqrt{n_2/n_1}$ で与えられる。Case A〜D の算出結果（すべて `[E3:未検算]`）を下表にまとめる：

| Case | 材料系 ($n_1$ / $n_2$) | 屈折率比 $n_1/n_2$ | 誘電率比 $(n_1/n_2)^2$ | $l_{\max}$ ($90^\circ$) `[E3:未検算]` | $l$ ($\theta_{\text{bt}}=95^\circ$) `[E3:未検算]` | $l$ ($\theta_{\text{bt}}=60^\circ$) `[E3:未検算]` | $\eta_U$ ($60^\circ$) `[E3:未検算]` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Case A** | InGaAsP ($3.43$) / Air ($1.00$) 【REF-01基準】 | $3.430$ | $11.765$ | $0.3694$ | $0.3682$ | $0.3324$ | $1.522$ |
| **Case B** | InGaAsP ($3.55$) / $\text{Al}_2\text{O}_3$ ($1.65$) 【SPEC-02】 | $2.152$ | $4.630$ | $0.2407$ | $0.2398$ | $0.2141$ | $1.488$ |
| **Case C** | InGaAsP ($3.43$) / $\text{TiO}_2$ ($2.28$) 【ALD充填】 | $1.504$ | $2.263$ | $0.1292$ | $0.1287$ | $0.1140$ | $1.454$ |
| **Case D** | InGaAsP ($3.55$) / InP ($3.17$) 【全半導体BH】 | $1.120$ | $1.254$ | $0.0360$ | $0.0359$ | $0.0316$ | $1.425$ |

### 3.2 先端幅 $w_{\text{tip}}$ によるモード体積スケーリングと SPEC-02 目標値の検証
基準包絡線モード体積を $V_0$、特異点支配半径を $R_{\text{core}} \approx 120\ \text{nm}$ とすると、先端幅 $w_{\text{tip}}$ に対する実効モード体積はべき乗則に従う：
$$V_m(w_{\text{tip}}, l) \approx V_0 \left(\frac{w_{\text{tip}}}{2 R_{\text{core}}}\right)^{2l} \qquad \text{(Eq. 4)}$$

2D数値解析（`run.py`）および Eq. (4) から得られる結論は以下の通りである：
1. **Case D（InGaAsP / InP 全半導体埋め込み）の不成立**:
   - 屈折率比が $1.120$ `[E3:未検算]` と小さいため $l \approx 0.032\text{〜}0.036$ `[E3:未検算]` に留まり、$w_{\text{tip}} = 5\ \text{nm}$ でも $V_{m,\text{core}} \approx 2.6 \times 10^{-3}\,\lambda^3 \sim 2.9 \times 10^{-3}\,\lambda^3$ `[E3:未検算]` となって回折限界 $(\lambda/2n_1)^3 \approx 2.66 \times 10^{-3}\,\lambda^3$ `[E3:未検算]` を打破できない。
2. **Case B（SPEC-02: InGaAsP / $\text{Al}_2\text{O}_3$ くさび）における Slot vs Anti-Slot の定量差**:
   - **Slot 配置（誤配置）**: $w_{\text{tip}} = 5\ \text{nm}, \theta_{\text{bt}} = 95^\circ$ において、最大エネルギー密度が $\text{Al}_2\text{O}_3$ 内に逃げるため $\max U_{e,\text{core}} / \max U_{e,\text{global}} = 0.2160$ `[E3:未検算]` となり、$V_{m,\text{core}} = 3.92 \times 10^{-3}\,\lambda^3$ `[E3:未検算]` まで劣化する。
   - **Anti-Slot 配置（正しい再設計）**: 中心を幅 $w_{\text{tip}}$ の高屈折率 InGaAsP ブリッジとし接線電界連続を用いることで、$\max U_{e,\text{core}} / \max U_{e,\text{global}} = 1.000$ `[E3:未検算]`、局所コア重なり率 $\Gamma_{\text{core}} \approx 75.5\%\text{〜}84.8\%$ `[E3:未検算]` を達成する。このとき、
     - $w_{\text{tip}} = 10.0\ \text{nm}$: $V_{m,\text{core}} \approx 1.18 \times 10^{-3}\,\lambda^3 \sim 1.24 \times 10^{-3}\,\lambda^3$ `[E3:未検算]`
     - $w_{\text{tip}} = 5.0\ \text{nm}$（SPEC-02 標準幅）: **$V_{m,\text{core}} \approx 8.47 \times 10^{-4}\,\lambda^3 \sim 9.21 \times 10^{-4}\,\lambda^3$ `[E3:未検算]`**
     - $w_{\text{tip}} = 2.0\ \text{nm}$: **$V_{m,\text{core}} \approx 5.46 \times 10^{-4}\,\lambda^3 \sim 6.21 \times 10^{-4}\,\lambda^3$ `[E3:未検算]`**
     - $w_{\text{tip}} = 1.0\ \text{nm}$（原子層極限）: **$V_{m,\text{core}} \approx 3.92 \times 10^{-4}\,\lambda^3 \sim 4.61 \times 10^{-4}\,\lambda^3$ `[E3:未検算]`**
3. **SPEC-02 目標値 $V_m = 2.5 \times 10^{-5}\,\lambda^3$ に対する現実的修正値**:
   - 仕様書記載の $V_m = 2.5 \times 10^{-5}\,\lambda^3$ は $l \approx 0.24$ `[E3:未検算]` の $\text{Al}_2\text{O}_3$ くさびでは物理的に到達不可能である。
   - 現実的な微細加工限界（Digital ALE $w_{\text{tip}} = 2\text{〜}5\ \text{nm}$）およびマクスウェル境界条件と整合する SPEC-02 の修正目標値は、**Anti-Slot ブリッジ配置（$\theta_{\text{bt}} = 60^\circ\text{〜}95^\circ$）において $V_{m,\text{core}} \approx 5.5 \times 10^{-4}\,\lambda^3 \sim 9.0 \times 10^{-4}\,\lambda^3$（$\approx 0.025\text{〜}0.040\,(\lambda/n_{\text{core}})^3$）`[E3:未検算]`、コア重なり率 $\Gamma_{\text{core}} \approx 80\%\text{〜}85\%$ `[E3:未検算]`** となる。

