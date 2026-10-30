# E4 サロゲート評価機 技術ノート（ガウス変分＋Bragg反射モデル）

## 1. 手法の概要と物理モデル

本評価機（`evaluator_e4_gauss_bragg.py`）は、`eat/eval.py` の離散格子上の固有値問題を一切流用せず、**連続体変分アンザッツ（ガウス／Super-Gaussian 包絡線）** と **有限リング 1次元動径 Bragg 反射モデル**、および **0次・1次ハンケル変換による波数空間ライトコーン射影** を組み合わせて GaN 440 nm マイクロ発振器の物理量を閉形式に近い準解析的手法で高速予測する。

### 1.1 動径密度プロファイルと実効ポテンシャルの抽出
1. 孔座標リスト $\{(x_i, y_i)\}$ から各孔の最近接孔間距離 $d_{\text{NN}, i}$ を計算し、外周部（$r \ge 0.55 R_{\max}$）の中央値から基準格子定数 $a_{\text{outer}}$ とバルク空気充填率 $f_{\text{bulk}} = \frac{2\pi}{\sqrt{3}}(r_0 / a_{\text{outer}})^2$ を抽出する。
2. 中心付近の格子ピッチ $a_{\text{core}}$ に対する各サイトの相対ピッチ変調 $\Delta a_i / a_{\text{outer}} = (d_{\text{NN}, i} - a_{\text{core}}) / a_{\text{outer}}$ から、局所チャープによる閉じ込めポテンシャル $V_{\text{chirp}}(r_i)$ と有限結晶外縁の境界障壁 $V_{\text{bound}}(r_i) \propto (r_i / R_{\text{max}})^4$ を構築する。

### 1.2 Super-Gaussian 変分アンザッツによる包絡線決定
基本モードの包絡線を重心 $\mathbf{r}_{\text{cm}} = (x_{\text{cm}}, y_{\text{cm}})$、包絡線幅 $\sigma_{\text{env}}$、指数 $p$ の Super-Gaussian 試行関数で置く：
$$\psi_0(r) = \exp\!\left[-\left(\frac{|\mathbf{r} - \mathbf{r}_{\text{cm}}|}{\sigma_{\text{env}}}\right)^p\right]$$
指数 $p$ は設計メタデータ（`p_power` または `envelope_p`）が与えられればそれを使用し、未指定時は動径チャープ振幅スパンから自動推定（無摂動格子で $p=2.0$、チャープ格子で $p \in [1.8, 2.6]$）する。
変分エネルギー汎関数
$$E_{\text{var}}(\sigma_{\text{env}}) = \frac{C_{\text{kin}}}{\sigma_{\text{env}}^2} + \frac{\sum_i |\psi_0(\mathbf{r}_i)|^2 d_{\text{NN}, i}^2 V_{\text{pot}}(\mathbf{r}_i)}{\sum_i |\psi_0(\mathbf{r}_i)|^2 d_{\text{NN}, i}^2}$$
を $\sigma_{\text{env}} \in [1.15 a_{\text{outer}}, 3.50 a_{\text{outer}}]$ 上の1次元グリッド探索で最小化し、最適包絡線幅 $\sigma_{\text{env}}^*$ を決定する。

### 1.3 モード体積 $V_m$ と誘電体閉じ込め係数 $\Gamma_{\text{GaN}}$ の解析的算出
2次元 Super-Gaussian 包絡線の面積分はガンマ関数により解析的に与えられる：
$$A_{\text{eff}} = \int_0^\infty \int_0^{2\pi} |\psi_0(r)|^2 \, r \, dr \, d\theta = \pi \sigma_{\text{env}}^2 2^{-2/p} \Gamma\!\left(1 + \frac{2}{p}\right)$$
これにスラブ実効厚 $t_{\text{eff}} = t + 0.32(\lambda_0 / n_{\text{GaN}})$ と Bloch 波のセル内電界ピーク補正係数を乗じて $V_m / (\lambda_0 / n_{\text{GaN}})^3$ を閉形式で得る。また、各孔の面積 $\pi r_0^2$ に $|\psi_0(\mathbf{r}_i)|^2$ の重みを掛けて局所空気充填率 $f_{\text{mode}}$ を求め、垂直閉じ込め率 $\gamma_{\text{vert}}$ と合わせて $\Gamma_{\text{GaN}} = \gamma_{\text{vert}}(1 - f_{\text{mode}})$ を算出する。

### 1.4 有限径 Bragg 反射による面内 $Q_{\text{in}}$ とハンケル変換による面外 $Q_{\text{out}}$
- **面内損失 ($Q_{\text{in}}$)**: フォトニック結晶ミラーの規格化周波数 $u = a_{\text{Bragg}} / \lambda_0$ と M 点 Bragg 条件 $u_{\text{target}} = ( \sqrt{3} n_{\text{eff}} )^{-1}$ の離調、および誘電率コントラスト $\Delta\varepsilon / \varepsilon_{\text{eff}}$ から1リングあたりの減衰定数 $\kappa a$ を求め、有効ミラーリング数 $N_{\text{rings}} = (R_{\max} - 0.75\sigma_{\text{env}}) / (\frac{\sqrt{3}}{2} a_{\text{outer}})$ に対する透過率 $T_{\text{Bragg}} = \exp(-2 \kappa a N_{\text{rings}})$ から $Q_{\text{in}}$ を推定する。
- **面外損失 ($Q_{\text{out}}$)**: キャリア波数 $k_M = \frac{4\pi}{\sqrt{3}a_{\text{Bragg}}}$ の周りで包絡線 $\psi_0(r)$ の0次ハンケル変換（ベッセル関数 $J_0(qr)$ との動径積分）を計算し、ライトコーン内（$q \ge k_M - k_0$）に落ちる波数成分のエネルギー比率 $\eta_{\text{LC}, 0}$ を求める。さらに原点孔欠損時のラプラシアン曲率散乱およびチャープ有無による断熱遷移項を加えて $Q_{\text{out}}$ を算出し、$Q_{\text{ideal}}^{-1} = Q_{\text{in}}^{-1} + Q_{\text{out}}^{-1}$ で合成する。
- **第2モード ($Q_1, \Delta\lambda$)**: 1ノード動径包絡線 $\psi_1(r) = (r/\sigma_{\text{env}})\exp(-(r/\sigma_{\text{env}})^p)$ に対して1次ハンケル変換（$J_1(qr)$）と実効リング数減少（$\Delta N_{\text{rings}} \approx 1.65$）を適用して $Q_1$ を求め、$Q_0 / Q_1$ と固有エネルギー差から $\Delta\lambda$ を算出する。

### 1.5 ロバスト評価（$\sigma = 3\text{ nm}$ モンテカルロ）
乱数シードを固定した 8 シード以上のモンテカルロ外乱（各孔の $(x, y)$ および半径に独立な $\sigma = 3\text{ nm}$ ガウスノイズを印加）に対し、各シードで動径統計抽出と変分パラメータ再推定を実行する。外乱による双極子・四重極異方性散乱および Rayleigh 型散乱損失を伝播させ、中央値として `Q_robust_sigma3` を返す。

---

## 2. 近似の妥当性と既知の弱点・破綻条件

1. **角度方向の異方性・非円対称モードでの破綻**:
   本モデルは包絡線を等方的な動径関数 $\psi(r)$（および双極子・四重極の摂動補正）として扱うため、L3 共振器のような強い線欠陥や、六角形対称性が強く現れる極小モード体積（$V_m < 1.0\,(\lambda_0/n)^3$）の設計では、角度方向の波数混合（特に $\Gamma$ 点方向への折り畳み漏洩）を過小評価する弱点がある。
2. **多段チャープや非単調ポテンシャルでの非ガウス包絡線**:
   変分アンザッツが単峰性の Super-Gaussian に制限されているため、リング状の二重井戸ポテンシャルや振動的なチャープ関数を持つ設計に対しては、真の固有モード形状を追従できず $V_m$ や $Q_{\text{out}}$ の予測精度が劣化する。
3. **1次元動径 Bragg モデルの粗さ**:
   三角格子の $\Gamma$-M 方向と $\Gamma$-K 方向のバンドギャップ幅の違いを角度平均した実効減衰定数 $\kappa a$ に縮約しているため、特定の結晶方位に沿った方向性漏洩（コーナー漏れ等）を精密には分解できない。

---

## 3. 計算量の見積り

孔数を $N$（ゲート制約により $40 \le N \le 900$、標準設計で $N \approx 367$）とする：
- **ハードゲート検査 (`check_gates`)**: 全孔ペア距離計算に $\mathcal{O}(N^2 / 2)$。$N = 367$ のとき約 $6.7 \times 10^4$ 回の `math.hypot` 呼び出し（Python 標準ライブラリで約 12 ms）。
- **最近接距離・動径統計抽出 (`_extract_radial_statistics`)**: $\mathcal{O}(N^2)$（約 15 ms）。
- **変分グリッド探索 (`_solve_variational_envelope`)**: グリッド数 $G = 48$ に対して $\mathcal{O}(G \cdot N)$（約 6 ms）。
- **ハンケル変換数値積分 (`_compute_bragg_and_radiation`)**: $N_q \times N_r = 16 \times 36 = 576$ 点の求積で $\mathcal{O}(N_q N_r)$（1 ms 未満）。
- **8シード MC 評価**: 8回の統計・変分再計算を行うため、1設計あたりの合計実行時間は **$N \approx 370$ で約 0.12〜0.20 秒** となり、目標の 0.1 秒級（数秒以内）を純 Python のみで達成する。
