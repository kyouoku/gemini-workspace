# E3 摂動論系サロゲート評価機 技術ノート (`evaluator_e3_perturbation_notes.md`)

## 1. 物理モデルと定式化

本評価機（系統 E3）は、GaN スラブ（$\lambda_0 = 440\text{ nm}, n_{\text{GaN}} = 2.40$）上の均一孔径フォトニック結晶マイクロ共振器に対し、**誘電率境界移動の1次摂動論（Johnson et al., PRE 2002）**と**自由空間グリーン関数を用いた Fermi 黄金律**に基づいて各物理量を直接予測する。既存の `eat/eval.py` の近似式や報酬整形は一切流用していない。

### 1.1 無摂動参照系（均一三角格子 $\Gamma$ 点近傍定在波アンザッツ）
入力された孔座標群 $\{\mathbf{r}_i\}$ から最小二乗フィッティングにより平均格子周期 $a_{\text{eff}}$ と各孔に対応する無摂動ブラベー格子点 $\mathbf{R}_i^{(0)} = a_{\text{eff}}(m_i \mathbf{a}_1 + n_i \mathbf{a}_2)$ を同定する。
無摂動参照モードは、誘電体バンド側に腹（アンチノード）を持ち、孔中心で節に近い分布を持つ TE 定在波アンザッツとして定義する。
- **基本モード（第1モード）**: 対称ガウス包絡線 $F_0(\mathbf{r}) = \exp(-r^2 / 2w_0^2)$ と主要逆格子ベクトル $\mathbf{G}_m$（$|\mathbf{G}_m| = \frac{4\pi}{\sqrt{3}a_{\text{eff}}}$）のブロッホ定在波の積。
- **高次モード（第2モード）**: 直交する双極子（奇パリティ）包絡線 $F_1(\mathbf{r}) \propto (\mathbf{e}_1 \cdot \mathbf{r}/w_1)\exp(-r^2 / 2w_1^2)$。

### 1.2 孔境界移動による誘電率摂動と1次周波数シフト
各孔の変位 $\Delta\mathbf{r}_i = \mathbf{r}_i - \mathbf{R}_i^{(0)}$ および半径偏差 $\Delta r_i = r_i - \bar{r}_0$ は、高屈折率コントラスト境界（$\Delta\varepsilon = \varepsilon_{\text{GaN}} - \varepsilon_{\text{air}}$）の移動をもたらす。円筒境界における垂直電場の反電場係数（depolarization factor）$\xi_{\text{pol}} = \frac{2\varepsilon_{\text{air}}}{\varepsilon_{\text{GaN}} + \varepsilon_{\text{air}}}$ を考慮すると、孔 $i$ の境界移動によるエネルギー摂動 $\Delta U_i$ は次式に分解される：
$$\Delta U_i = \int_{\partial V_i} \Delta\varepsilon\,\xi_{\text{pol}}\,|\mathbf{E}_0|^2\,(\delta\mathbf{r}_{\text{bnd}} \cdot d\mathbf{S}) \approx -\Delta\varepsilon\,\xi_{\text{pol}}\left[\pi r_i^2 (\Delta\mathbf{r}_i \cdot \nabla |F(\mathbf{R}_i^{(0)})|^2) + 2\pi r_i \Delta r_i |F(\mathbf{R}_i^{(0)})|^2\right]$$
これを全孔について積算し、1次摂動の固有周波数シフトを次式で求める：
$$\frac{\Delta\omega}{\omega_0} = -\frac{1}{2}\frac{\sum_i \Delta U_i}{\int \varepsilon(\mathbf{r})|\mathbf{E}_0(\mathbf{r})|^2 d^3r}$$
第1モードと第2モードのシフト差（および包絡線運動エネルギー差）からモード波長間隔 $\Delta\lambda = \lambda_0 |\Delta\omega_1/\omega_0 - \Delta\omega_0/\omega_0 + \Delta_{\text{env}}|$ を算出する。

### 1.3 Fermi 黄金律によるライトコーン放射損失と $Q_{\text{ideal}}$
摂動 $\Delta\varepsilon(\mathbf{r})$ によって生じる分極電流密度 $\mathbf{J}_p(\mathbf{r}) = -i\omega_0 \Delta\varepsilon(\mathbf{r})\mathbf{E}_0(\mathbf{r})$ は、逆格子ベクトル $\mathbf{G}_m$ を介して高波数ブロッホ成分を自由空間ライトコーン内（$|\mathbf{k}_\parallel| < k_0 = 2\pi/\lambda_0$）へと折り畳む（ブリルアンゾーン・フォールディング）。孔 $i$ の変位 $\Delta\mathbf{r}_i$ による実効双極子振幅は $\sin(\mathbf{G}_m \cdot \Delta\mathbf{r}_i)$ に比例する。
ライトコーン内の2次元波数空間を極座標ガウス・中点求積格子で離散化し、遠方界グリーン関数の横波射影因子 $\frac{1}{2}(1 + k_z^2/k_0^2)$ を掛けて放射遷移率 $\Gamma_{\text{rad}}$ を数値積分する：
$$\Gamma_{\text{rad}} \propto \int_{|\mathbf{k}_\parallel| < k_0} d^2k_\parallel\,\frac{1 + (1 - |\mathbf{k}_\parallel|^2/k_0^2)}{2}\,\left|\sum_i \mathbf{p}_i e^{-i\mathbf{k}_\parallel \cdot \mathbf{r}_i}\right|^2$$
ここから $Q_{\text{ideal}} = \omega_0 / \Gamma_{\text{rad},0}$ および第2モードとの比 $Q_0/Q_1 = \Gamma_{\text{rad},1}/\Gamma_{\text{rad},0}$ を算出する。

### 1.4 モード体積 $V_m$ と誘電体閉じ込め係数 $\Gamma_{\text{GaN}}$
摂動後の局所エネルギー密度重み $W_i = W_i^{(0)} - c_1 \Delta U_i$ を用いてモード重心 $\mathbf{r}_{\text{cm}}$ と2次モーメント $\sigma_r^2 = \sum_i W_i |\mathbf{r}_i - \mathbf{r}_{\text{cm}}|^2 / \sum_i W_i$ を求め、スラブ垂直閉じ込め長 $t_{\text{eff}}$ と合わせて $(\lambda_0/n_{\text{GaN}})^3$ 単位の $V_m$ を推定する。$\Gamma_{\text{GaN}}$ はスラブ垂直閉じ込め係数 $\Gamma_z$ と面内誘電体エネルギー充填率に1次摂動補正を加味して算出する。

### 1.5 ロバスト評価（$\sigma = 3\text{ nm}$ 外乱）の手法選択
要件 §3.5 に従い、本実装では **「乱数シード固定のモンテカルロ法（デフォルト 10 シード $\ge 8$）の中央値」と「逆格子位相分散 $\langle (\mathbf{G}\cdot\delta\mathbf{r})^2 \rangle$ による解析的レイリー散乱率伝播」のハイブリッド併用方式** を採用した。
- 各シードで全孔の位置 $(x_i, y_i)$ と半径 $r_i$ に独立な $\mathcal{N}(0, 3.0^2)\text{ nm}^2$ ガウス外乱を印加し、ライトコーン積分を再実行して $Q_{\text{MC}}$ の中央値を取得する。
- さらに解析的散乱上限と重み付き合成（MC 中央値 65% + 解析的分散伝播 35%）を行うことで、少数シードでの統計的揺らぎを抑えつつ外乱に対する位相干渉破綻を安定に捉える。

---

## 2. 近似の妥当性と既知の弱点・適用限界

1. **1次摂動論の適用限界（大変位での破綻）**:
   - 孔変位 $|\Delta\mathbf{r}_i|$ が格子周期 $a$ の約 $15\sim 20\%$（約 $30\sim 40\text{ nm}$）を超えると、無摂動格子点周りの1次テイラー展開および単一ガウス包絡線アンザッツからの乖離が大きくなる。
   - 本実装では大振幅チャープ（例：`cavity_design.py` の最大変位 $\sim 90\text{ nm}$）での非線形飽和を緩和するため、双極子位相項に線形 $\mathbf{G}\cdot\Delta\mathbf{r}_i$ ではなく有界な $\sin(\mathbf{G}\cdot\Delta\mathbf{r}_i)$ を用いているが、2次以上のモード結合（バンド間混合）は完全には追従できない。
2. **高コントラスト誘電体境界の偏極近似**:
   - GaN/Air 界面（$\varepsilon_{\text{GaN}} = 5.76$ vs $1.0$）ではステップ関数的な誘電率変化が生じるため、本来は局所電場の孔内多重散乱（Mie 散乱高次項）が寄与する。円筒反電場係数 $\xi_{\text{pol}}$ と1次ベッセル形状因子 $J_1(k_0 r_0)$ による近似は、孔径が $2r_0 \ll \lambda_0/n$ の領域では良好だが、大孔径領域では誤差が増大する。
3. **垂直方向（$z$ 軸）と面内（$x, y$）の変数分離近似**:
   - スラブ厚 $t \in [140, 160]\text{ nm}$ の影響を実効屈折率および垂直閉じ込め係数 $\Gamma_z$ として分離評価しており、TM ライクな偏光混成による損失は考慮していない。

---

## 3. 計算量の見積り

孔数を $N_{\text{holes}}$（最大 900）、ライトコーン内の波数求積点数を $N_k$（デフォルト 5 リングで $N_k = 90$ 点）、モンテカルロのシード数を $N_{\text{MC}}$（デフォルト 10）とする：
1. **ハードゲート検査（全ペア壁厚チェック）**: $\mathcal{O}(N_{\text{holes}}^2 / 2)$ 回の距離計算。$N_{\text{holes}} = 500$ で約 $1.25 \times 10^5$ 演算（Python で約 $0.03$ 秒）。
2. **無摂動格子同定**: $\mathcal{O}(N_{\text{holes}}^2)$（約 $0.03$ 秒）。
3. **1回あたりの摂動・Fermi 黄金律ライトコーン積分**: $\mathcal{O}(N_{\text{holes}} \times N_k)$ 回の三角関数評価。$500 \times 90 = 4.5 \times 10^4$ 演算（約 $0.025$ 秒）。
4. **ロバスト MC 評価込みの総計算時間**: $(1 + N_{\text{MC}}) \times \mathcal{O}(N_{\text{holes}} \times N_k)$。
   - $N_{\text{holes}} \approx 470, N_{\text{MC}} = 10$ の場合、1設計あたりの総実行時間は **約 $0.25 \sim 0.45$ 秒** であり、目標の 5 秒以内を十分に満たす。
