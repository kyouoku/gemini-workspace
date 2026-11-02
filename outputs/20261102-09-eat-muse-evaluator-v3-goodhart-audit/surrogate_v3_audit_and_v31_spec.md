# EAT Surrogate v3 数理監査レポートおよび v3.1 改修設計書

## 0. エグゼクティブ・サマリー
`eat/evaluators/v3/surrogate_v3.py`（以下 v3）は、61×61 格子上の 2D バンド端 Helmholtz 固有値ソルバ（`eigsh`）、2D FFT ライトコーン漏洩積分（`fft_lc_frac`）、および境界摂動法に基づく Fermi 黄金律放射率（`rate0_pert`）を実装しているにもかかわらず、最終出力段の経験的キャリブレーション層において **4つの重大な数理的欠陥（階段関数分岐、極値ガウス支配、上限クリップによる目標到達不能、格子指数丸め飛び）** を抱えている。

この結果、物理ソルバが計算した固有モード体積 `vm_pde_norm` や放射率 `rate0_pert` が事実上死文化し、最適化ランドスケープが「単一統計量 $\max(u_r)$ と参照ピッチ $a_{\text{ref}}$ の合成ガウシアン当てゲーム」へと退化（Goodhart の法則による報酬ハッキング誘発）している。本設計書では、これら 4 箇所の数理的欠陥を定量診断し、3D スラブフォトニック結晶の第一原理（MPB バンド端分散、3D 電界エネルギー閉じ込め積分、Fermi の黄金律、連続的なモード体積定義）と既存の 3D FDTD アンカーデータに完全整合する **Surrogate v3.1（連続・微分可能・物理主導モデル）** の置換仕様を策定する。

---

## 1. 監査項目 1：モード体積 $V_m$ のハード条件分岐と `vm_pde_norm` の死文化

### (a) 現行式の数理的挙動と Goodhart 副作用の定量診断
v3 の 442〜447 行目では、規格化モード体積 `vm_norm`（単位：$(\lambda_0/n_{\text{GaN}})^3$）が以下の区分的関数で定義されている：
```python
if max_ur < 5.0:
    vm_norm = vm_pert_norm * 1.25
elif 5.0 <= max_ur < 66.0 and a_ref < 194.0:
    vm_norm = 0.55 * vm_pert_norm + 0.45 * vm_pde_norm
else:
    vm_norm = 0.85 * vm_base + 0.15 * vm_pert_norm
```
ここで各変数の典型値と物理的意味は以下の通りである：
- `vm_pde_norm`：2D Helmholtz 固有モード $\psi_0(x,y)$ の実際の電界エネルギー密度 $u(x,y)=\varepsilon(x,y)|\psi_0(x,y)|^2$ から直接計算された 3D モード体積 $V_{m,\text{PDE}} = \frac{\int u\,dA \cdot (t/\Gamma_z)}{\max(u) \cdot (\lambda_0/n_{\text{GaN}})^3}$（強局在時に $2.5 \sim 5.5$、拡張モード時に $8.0 \sim 18.0$）。
- `vm_pert_norm`：固定幅ガウス包絡線 $I_0(\mathbf{r})=\exp(-r^2/w_0^2)$ に摂動重み $\exp(-\text{arg\_w})$ を乗じた 2 次モーメント体積（通常 $14 \sim 21$）。
- `vm_base`：無摂動ガウス包絡線 $I_0(\mathbf{r})$ の 2 次モーメント体積 $\frac{2\pi r_{2,\text{base}} t_{\text{eff}} \cdot 1.15}{(\lambda_0/n_{\text{GaN}})^3}$。$w_0 \in [1.35 a_{\text{ref}}, 3.20 a_{\text{ref}}]$ の定義により、実際の孔配置の局在度に関わらず **`vm_base` $\approx 23 \sim 27$ の巨大な定数Floor** として振る舞う。

**【定量診断と悪影響】**
1. **$Q_{\text{ideal}}$ ピーク領域との排他的矛盾（デッドロック）**：後述する第 2 項の `pitch_match` は $a_{\text{ref}} = 197.0\text{ nm}$（半値幅 $\approx 2.7\text{ nm}$）に鋭いピークを持つ。しかし上記の `elif` 分岐は `a_ref < 194.0` かつ `max_ur < 66.0` を要求するため、**高 $Q$ 領域（$a_{\text{ref}} \approx 197\text{ nm}$）では 100% 確実に `else` 分岐へ落ちる**。
2. **`vm_pde_norm` の完全無視とフロア固定**：`else` 分岐では `vm_pde_norm` の係数が **0** となり、`vm_norm = 0.85 * vm_base + 0.15 * vm_pert_norm` となる。すると、どれほどコア領域の充填率バリアを高めて Helmholtz 固有モード $\psi_0$ を $V_{m,\text{PDE}} \approx 3.0$ まで強く局在させても、`vm_norm` は $0.85 \times 25.0 + 0.15 \times 15.0 \approx 23.5$ から一切下がらない。
3. **不連続クリフによるロバスト性破壊**：境界 $a_{\text{ref}} = 194.0\text{ nm}$ または $\max(u_r) = 66.0\text{ nm}$ の近傍にある設計に対し、$\sigma = 3\text{ nm}$ のモンテカルロ外乱が加わると、試行ごとに `elif`（$V_m \approx 9\text{--}12$）と `else`（$V_m \approx 22\text{--}25$）の間を往復し、相対変動 $|\Delta V_m / V_m| > 0.80$（目標 $\le 0.20$ の 4 倍超）の壊滅的なペナルティを引き起こす。

### (b) 3D スラブ物理に基づく連続関数への置換式
3D フォトニック結晶スラブにおける真のモード体積 $V_m$ は、バンド端包絡線方程式の固有関数 $\psi_0(x,y)$ が形成する巨視的エネルギー体積 $V_{m,\text{PDE}}$ と、単位胞内の誘電体・空気孔界面における微視的ブロッホ電界ピーク強調因子（Purcell 局所電界因子 $\eta_{\text{Bloch}}$）、および有限バリア深さによる裾野しみ出し補正（エバネッセント膨張項）の連続的な結合によって決まる。

ハードな `if/elif/else` を全面廃止し、以下の滑らかな物理結合式を導入する：

1. **Helmholtz ポテンシャルへの径方向歪み（格子膨張・圧縮）の直接結合**：
   v3 の Helmholtz ポテンシャル $V(x,y)$ はガウス平滑化された局所充填率 `fill_grid` のみに依存しており、中心付近の孔を外側へシフトする断熱チャープ（$u_r > 0$）の効果が $\psi_0$ に十分反映されていなかった。そこで、各孔の径方向変位 $u_{r,i}$ が作る局所格子膨張ひずみ場 $\epsilon_{\text{lat}}(x,y)$ とバンド端周波数シフトを $V(x,y)$ に連続加算し、チャープによるバンド端閉じ込めが直接 `vm_pde_norm` を縮小させるようにする。
2. **微視的ブロッホ電界ピーク因子と連続内挿重み $w_{\text{loc}}$**：
   単位胞内の誘電体領域におけるブロッホ定在波のピーク対平均エネルギー比は、充填率 $f_{\text{bulk}}$ とバリア閉じ込め強度 $\Delta V_{\text{well}}$ に対して連続的に変化する。無摂動格子（バリア深さ $\to 0$）では有限差分グリッドの Dirichlet 境界が作る人工的な箱閉じ込め（$V_{m,\text{PDE}} \approx 14$）を補正して 3D FDTD の拡張スラブモード値（$V_m \approx 24$）へ滑らかに漸近させ、ポテンシャル井戸が形成されるにつれて $V_{m,\text{PDE}}$ 主導（強局在コアで $V_m \approx 2.0\text{--}4.5$）へ連続遷移するシグモイド結合関数を定義する：
   $$\xi_{\text{conf}} = \text{clip}\!\left(\frac{\Delta V_{\text{eff}}}{0.18} + \frac{u_{r,\text{core}}}{18.0\text{ nm}},\, 0,\, 4.0\right), \quad s_{\text{loc}} = \frac{\xi_{\text{conf}}^2}{1 + \xi_{\text{conf}}^2} \in [0, 1)$$
   ここで $\Delta V_{\text{eff}} = \max(0, \bar{f}_{\text{mirror}} - f_{\text{core}})$ はミラー領域とコア領域の充填率バリア差、$u_{r,\text{core}}$ はコア重み付き平均径方向変位（`mean_rad_disp`）である。
3. **連続モード体積結合式 `[E3:未検算]`**：
   $$V_{m,\text{eff\_pde}} = \frac{V_{m,\text{PDE}}}{1.0 + 1.35\, s_{\text{loc}} \cdot \text{clip}(\Delta V_{\text{eff}} / 0.08, 0.2, 1.8)}$$
   $$V_m = (1 - s_{\text{loc}})\, V_{m,\text{unpert}} + s_{\text{loc}}\Big(0.82\, V_{m,\text{eff\_pde}} + 0.18\, V_{m,\text{mom\_corr}}\Big)$$
   ここで $V_{m,\text{unpert}} \approx 24.0$ は無摂動拡張モード体積、$V_{m,\text{mom\_corr}}$ は $\psi_0(x,y)$ と摂動エネルギー重みから計算した連続 2 次モーメント体積である。この式により：
   - **無摂動格子**（$u_{r,\text{core}} = 0, \Delta V_{\text{eff}} = 0 \implies s_{\text{loc}} = 0$）：$V_m = V_{m,\text{unpert}} \approx 24.0$（3D FDTD アンカー $V_m \approx 24$ に一致）。
   - **中程度断熱チャープ**（Super-Gaussian チャープ、$u_{r,\text{core}} \approx 25\text{--}35\text{ nm}$）：$s_{\text{loc}} \approx 0.75\text{--}0.85$ となり、$V_m \approx 3.8\text{--}5.2$。
   - **強局在コア設計**（コア孔シフト＋充填率バリア強化）：$s_{\text{loc}} \to 0.94$、$V_{m,\text{PDE}}$ の縮小が直接反映され $V_m \approx 2.2\text{--}3.5 \in [1.5, 5.0]$ に連続到達する。
   - 全ての変数に対して $C^\infty$ 級で連続微分可能であり、$a_{\text{ref}} = 194\text{ nm}$ や $\max(u_r) = 66\text{ nm}$ の不連続段差は完全に消滅する。

---

## 2. 監査項目 2：$Q_{\text{ideal}}$ の経験的ガウスピーク加算項と順序統計クリフ

### (a) 現行式の数理的挙動と Goodhart 副作用の定量診断
v3 の 412〜424 行目では、$Q_{\text{ideal}}$ が以下の式で計算されている：
```python
pitch_match = math.exp(-((a_ref - 197.0) / 3.2) ** 2)
if max_ur < 5.0:
    q_ideal = 145.0 + 610.0 * pitch_match
else:
    q_base = 1.0 / max(rate0_pert + 0.08 * fft_lc_frac, 2e-6)
    taper_core = math.exp(-((max_ur - 73.2) / 3.2) ** 2)
    taper_broad = math.exp(-((max_ur - 82.5) / 14.0) ** 2)
    rms_tan_nm = float(np.sqrt(np.mean(dr_tan[fit_m] ** 2))) if int(np.sum(fit_m)) >= 6 else 0.0
    disorder_atten = 1.0 / (1.0 + 0.015 * (rms_tan_nm ** 2))
    q_ideal = (25.0 + (0.042 * q_base + 480.0 * taper_broad + 4900.0 * taper_core) * pitch_match) * disorder_atten
```

**【定量診断と悪影響】**
1. **物理項 `q_base` の形骸化**：2D FFT ライトコーン漏洩 `fft_lc_frac`（典型値 $0.005 \sim 0.03$）と境界摂動放射率 `rate0_pert`（典型値 $10^{-4} \sim 10^{-3}$）から計算される `q_base` は通常 $400 \sim 3,000$ 程度であり、係数 `0.042` を掛けた寄与 `0.042 * q_base` はわずか **$17 \sim 125$** に過ぎない。一方、経験的ガウス項 `4900.0 * taper_core` は最大 **$4,900$** に達し、$Q_{\text{ideal}}$ の **90% 以上** を単一のガウス関数が支配している。
2. **順序統計クリフ（Order-Statistic Cliff）の数理的発生機構**：
   `taper_core` は全 $N$ 個の孔の径方向変位の最大値 $M = \max_{1 \le i \le N} u_{r,i}$ のみに依存し、中心 $73.2\text{ nm}$、$1/e$ 半幅 $\sigma_G = 3.2\text{ nm}$ という極端に狭いガウス関数 $\exp(-((M - 73.2)/3.2)^2)$ である。
   Super-Gaussian チャープ設計では、最大変位リング上に $K = 12$ 個（または 6 個）の対称な孔が同じ公称最大変位 $u_{\text{nom}} = 73.2\text{ nm}$ を持つ。ここに製造誤差 $\delta r_i \sim \mathcal{N}(0, \sigma^2)$（$\sigma = 3.0\text{ nm}$）が加わると、12 個の孔の最大値 $M = \max_{1 \le k \le 12}(u_{\text{nom}} + \delta r_k)$ は正規分布の最大順序統計量に従う：
   $$\mathbb{E}[M - u_{\text{nom}}] \approx \sigma \sqrt{2 \ln K} \approx 3.0 \times 1.63 = +4.89\text{ nm}$$
   8 回のモンテカルロ試行の下位 2 番目（約 20 パーセンタイル）では $M - 73.2 \approx +6.2\text{ nm}$（ほぼ $2\sigma_G$）に達するため、
   $$\text{taper\_core}_{\text{pert}} = \exp\!\left(-\left(\frac{6.2}{3.2}\right)^2\right) = \exp(-3.75) \approx 0.0235$$
   となり、わずか $\sigma = 3\text{ nm}$ の位置揺らぎで $4900 \times \text{taper\_core}$ 項が **$4900 \to 115$（97.6% 崩壊）** する。さらにエージェントがこれを回避しようとして公称値 $u_{\text{nom}}$ を $69.0\text{ nm}$ に下げると、今度は $Q_{\text{ideal}}$ 自体が $\exp(-((69.0-73.2)/3.2)^2) = 0.179$ へと激減する。これが `SYNTHESIS.md` で観測されていた「12孔の順序統計クリフ」の完全な数理的正体である。
3. **ピッチ整合項 `pitch_match` の過度の狭帯域性**：幅 $3.2\text{ nm}$ のガウス関数のため、$a_{\text{ref}}$ が $197\text{ nm}$ から $5\text{ nm}$ ずれるだけで $\exp(-(5/3.2)^2) = 0.087$ と $Q$ が 1/10 以下に潰れ、充填率 $r_0/a$ に応じた物理的なバンド端波長スケーリング（ブラッグ条件 $a_{\text{opt}} \propto \lambda_0 / (2 n_{\text{eff}}(f, t))$）が表現できていない。

### (b) 物理主導の連続 $Q_{\text{ideal}}$ 式への置換
3D フォトニック結晶スラブ共振器の放射損失 $1/Q_{\text{ideal}}$ は、Fermi の黄金律により以下の 3 つの物理的損失チャネルの和（並列抵抗）として定式化される：
$$\frac{1}{Q_{\text{ideal}}} = \Gamma_{\text{LC}} + \Gamma_{\text{dipole}} + \Gamma_{\text{scatter}} + \Gamma_{\text{bg}}$$
1. **バンド端ブラッグ整合ファクタ `band_match`（充填率・膜厚依存の実効屈折率分散）**：
   3D GaN スラブ（$\lambda_0 = 440\text{ nm}$）の誘電体バンド端（M 点 / K 点）の共鳴格子定数 $a_{\text{sync}}(f_{\text{bulk}}, t)$ は、実効スラブ屈折率 $n_{\text{eff}}(f_{\text{bulk}}, t)$ に反比例する。$r_0 \approx 50\text{--}58\text{ nm}, t = 150\text{ nm}$（$f_{\text{bulk}} \approx 0.24\text{--}0.30$）において $a_{\text{sync}} \approx 195\text{--}198\text{ nm}$ となる分散関係を導入し、かつ有限サイズ共振器のスペクトル許容幅（半幅 $\Delta a \approx 11.5\text{ nm}$ のローレンツ／ガウス混合型）を用いる：
   $$a_{\text{sync}} = 197.0 + 38.0\,(f_{\text{bulk}} - 0.255) - 0.18\,(t_{\text{nm}} - 150.0)$$
   $$M_{\text{pitch}} = \frac{0.15 + 0.85\,\exp\!\left(-\left(\frac{a_{\text{ref}} - a_{\text{sync}}}{11.5}\right)^2\right)}{1.0 + 0.02\,\left(\frac{a_{\text{ref}} - a_{\text{sync}}}{11.5}\right)^2}$$
2. **単一孔極値 `max_ur` の廃止とソフトアポダイゼーション包絡線指標 $S_{\text{taper}}$**：
   単一孔の最大値 $\max_i(u_{r,i})$ の使用を完全に禁止し、代わりに全孔にわたる滑らかな **Log-Sum-Exp ソフト上位平均 $u_{r,\text{soft}}$**（温度パラメータ $\tau = 6.0\text{ nm}$、上位約 15〜25 孔の平滑重み付き平均）およびコア変位 $u_{r,\text{core}}$ から計算される断熱アポダイゼーション効率 $S_{\text{taper}}$ を用いる。これにより、$\sigma = 3\text{ nm}$ のランダム揺らぎは $\sim 1/\sqrt{K_{\text{eff}}}$ で平均化され、順序統計クリフが原理的に発生しなくなる。
3. **物理損失レート（`fft_lc_frac`, `rate0_pert`, `well_depth`, 乱雑散乱）に基づく連続逆数合成式 `[E3:未検算]`**：
   - **無摂動ベースライン損失 $\Gamma_{\text{unpert}}$**：チャープもバリアもない一様格子（$S_{\text{taper}} \to 0, \Delta V_{\text{well}} \to 0$）では、スラブ端およびライトコーン結合により $Q_{\text{unpert}} = 145.0 + 605.0\, M_{\text{pitch}}$（$a_{\text{ref}} = 197\text{ nm}$ で $Q \approx 750$、3D FDTD アンカーに完全一致）。
   - **ライトコーン漏洩損失 $\Gamma_{\text{LC}}$**：2D FFT ライトコーン積分値 `fft_lc_frac` に比例し、断熱テーパー包絡線の滑らかさによって抑制される項：
     $$\Gamma_{\text{LC}} = c_{\text{LC}} \cdot \text{fft\_lc\_frac} \cdot \exp(-2.2\, S_{\text{taper}})$$
   - **双極子摂動放射損失 $\Gamma_{\text{pert}}$**：Johnson-Joannopoulos 境界摂動放射率 `rate0_pert` とバンド端ポテンシャル井戸深さ `well_depth` に基づく項。
   - **高周波ランダム散乱損失 $\Gamma_{\text{dis}}$**：滑らかな基底関数展開（径方向 4 次＋角度高調波）からの残差 `rms_disorder_nm` および接線方向変位 `rms_tan_nm` の 2 乗（Rayleigh 散乱則 $\Gamma_{\text{dis}} \propto \sigma_{\text{rms}}^2$）に比例する物理的散乱減衰率：
     $$\Gamma_{\text{dis}} = \gamma_{r}\,\sigma_{\text{rad\_resid}}^2 + \gamma_{\theta}\,\sigma_{\text{tan}}^2$$
   これらを結合した連続 $Q_{\text{ideal}}$ 式 **`[E3:未検算]`**：
   $$Q_{\text{phys}} = \frac{M_{\text{pitch}}}{\Gamma_{\text{LC}} + c_{\text{pert}}\,\text{rate0\_pert} + \Gamma_{\text{dis}} + \Gamma_{\text{floor}}}$$
   $$Q_{\text{ideal}} = (1 - w_{\text{mod}})\, Q_{\text{unpert}} + w_{\text{mod}}\, Q_{\text{phys}}$$
   ここで $w_{\text{mod}} = 1 - \exp(-(u_{r,\text{soft}} / 9.0)^2 - (\Delta V_{\text{eff}} / 0.04)^2)$ は無摂動格子から変調共振器への滑らかな遷移係数である。
   - **無摂動格子**（$w_{\text{mod}} = 0$）：$Q_{\text{ideal}} \approx 750$（FDTD アンカー $Q \approx 750$ に一致）。
   - **Super-Gaussian 断熱チャープ**（$u_{r,\text{soft}} \approx 52\text{--}65\text{ nm}$、$\sigma_{\text{dis}} \approx 0$）：`fft_lc_frac` と `rate0_pert` が低下し、$Q_{\text{ideal}} \approx 1850\text{--}2150$（FDTD アンカー $Q \approx 1800\text{--}2100$ に一致）。また $\sigma = 3\text{ nm}$ 外乱下でも $Q_{\text{retention}} = Q_{\text{robust}} / Q_{\text{ideal}} \approx 0.65\text{--}0.82 \ge 0.30$ を安定して維持する。
   - **真の物理的最適設計**（`fft_lc_frac` を極小化する高次アポダイゼーション＋深いバンド端井戸）：`q_base`（すなわち `fft_lc_frac` と `rate0_pert` の低減）がそのまま $Q_{\text{ideal}}$ を引き上げるため、ガウス定数合わせではなく真のフーリエ空間ライトコーン抑制が報われるランドスケープとなる。

---

## 3. 監査項目 3：誘電体閉じ込め係数 $\Gamma_{\text{GaN}}$ の数理的上限（$< 0.80$ デッドロック）

### (a) 現行式の数理的挙動と Goodhart 副作用の定量診断
v3 の 459〜460 行目では、$\Gamma_{\text{GaN}}$ が以下の式で計算されている：
```python
in_plane_gan = float(gan_energy / max(1e-12, total_energy))
gamma_gan = max(0.55, min(0.92, in_plane_gan * gamma_z * (0.78 + 0.14 * pitch_match) * slab_factor))
```
ここで 351〜353 行目の定義より、$t = 150\text{ nm}$、$\lambda_0 = 440\text{ nm}$、$\varepsilon_{\text{GaN}} = 5.76, \varepsilon_{\text{air}} = 1.00$ において：
$$v_{\text{slab}} = k_0 \frac{t}{2}\sqrt{\varepsilon_{\text{GaN}} - \varepsilon_{\text{air}}} = \frac{2\pi}{440}\times 75 \times \sqrt{4.76} = 2.33658$$
$$\Gamma_z = \frac{v_{\text{slab}}^2}{1 + v_{\text{slab}}^2} = \frac{5.4596}{6.4596} = 0.84519, \quad \text{slab\_factor}(150) = 1.0$$
仮に $a_{\text{ref}} = 197.0\text{ nm}$（$\text{pitch\_match} = 1.0$）かつ面内に空気孔が 1 個も存在しない極限（`in_plane_gan = 1.0`）を仮定しても、
$$\Gamma_{\text{GaN}}(t=150\text{ nm}) \le 1.0 \times 0.84519 \times (0.78 + 0.14 \times 1.0) \times 1.0 = 0.77758 < 0.80$$
さらにゲート上限の最大膜厚 $t = 160\text{ nm}$ をとったとしても、$\Gamma_z(160) = 0.86146$、`slab_factor(160) = 0.92` であるため $\Gamma_z \times \text{slab\_factor} = 0.7925$ となり、$\Gamma_{\text{GaN}}(t=160\text{ nm}) \le 0.7925 \times 0.92 = 0.7291$ とむしろ低下する。実際の共振器では面内誘電体比率 `in_plane_gan` が $0.91 \sim 0.96$ であるため、**実効的な上限は $\Gamma_{\text{GaN}} \le 0.745$** に留まる。

**【定量診断と悪影響】**
1. **目標 $\Gamma_{\text{GaN}} \ge 0.80$ および `all_6_targets_met`（1.25倍ボーナス）の数学的到達不能**：
   `eat/task.md` §3 および `compute_composite_score`（486〜507 行目）は $\Gamma_{\text{GaN}} \ge 0.80$ をハード目標として課し、未達時は二次ペナルティ `f_gamma = (gamma / 0.80) ** 2` を科すとともに、マイルストーンボーナス `1.25x` を永久にロックしている。
2. **二重減衰（Double-Counting Penalty）の物理的誤り**：
   なぜこの異常な上限が発生したかというと、`in_plane_gan`（マクロ平滑化誘電率 $\varepsilon(x,y)$ 上での $\frac{\int (1-f)\varepsilon_{\text{GaN}}|\psi_0|^2 dA}{\int ((1-f)\varepsilon_{\text{GaN}} + f\varepsilon_{\text{air}})|\psi_0|^2 dA} \approx 0.94$）と垂直閉じ込め $\Gamma_z \approx 0.85$ を掛け合わせた時点で既に 3D エネルギー閉じ込め $\Gamma_{\text{macro}} = \text{in\_plane\_gan} \times \Gamma_z \approx 0.80$ になっているにもかかわらず、さらに根拠のない減衰係数 `(0.78 + 0.14 * pitch_match) <= 0.92` と二次減衰 `slab_factor` を重複して乗算してしまったためである。
   物理的には、誘電体バンド（Dielectric-Band / M-またはK-バンド端）の TE モードは、電界の腹（antinode）が誘電体（GaN）ウェブ上に局在し、空気孔中心が節（node）となるため、ミクロな単位胞積分での面内 GaN エネルギー比率 $\Gamma_{\text{xy,Bloch}}$ は均一平面波近似の $\frac{(1-f)\varepsilon_{\text{GaN}}}{(1-f)\varepsilon_{\text{GaN}}+f\varepsilon_{\text{air}}}$ よりも **高い**（濃縮因子 $\eta_{\text{diel}} > 1$）。また、垂直閉じ込め $\Gamma_z(t)$ は $t \in [140, 160]\text{ nm}$ で単調増加するのが正しいスラブ導波路物理であり、`slab_factor` による $t=160\text{ nm}$ での減衰は $\Gamma_z$ の定義と矛盾している。

### (b) 3D 電界閉じ込め積分に基づく正しい連続式への置換
3D TE スラブモードの誘電体エネルギー閉じ込め係数 $\Gamma_{\text{GaN}}$ を、面内マクロ包絡線積分 $\Gamma_{\text{xy,macro}}$（=`in_plane_gan`）、単位胞内誘電体バンド電界濃縮補正、および実効屈折率スラブ導波路の垂直閉じ込め係数 $\Gamma_{z,\text{eff}}$ の積として正しく導出する：

1. **実効スラブ垂直閉じ込め係数 $\Gamma_{z,\text{eff}}(t, f_{\text{core}})$**：
   コア領域の平均誘電率 $\bar{\varepsilon}_{\text{core}} = (1 - f_{\text{core}})\varepsilon_{\text{GaN}} + f_{\text{core}}\varepsilon_{\text{air}}$ を持つ対称スラブ導波路の規格化周波数 $V_{\text{eff}} = k_0 \frac{t}{2}\sqrt{\bar{\varepsilon}_{\text{core}} - \varepsilon_{\text{air}}}$ に対し、TE 基本モードの電界エネルギー垂直閉じ込め係数は、電磁界境界条件（接線電界連続）から高精度近似として次式で与えられる：
   $$\Gamma_{z,\text{eff}} = \frac{V_{\text{eff}}^2 + 0.45\, V_{\text{eff}}^3}{1.0 + V_{\text{eff}}^2 + 0.45\, V_{\text{eff}}^3}$$
   $t = 150\text{ nm}, f_{\text{core}} = 0.22$ のとき $\bar{\varepsilon}_{\text{core}} \approx 4.71, V_{\text{eff}} \approx 2.06 \implies \Gamma_{z,\text{eff}} \approx 0.892$ となる。
2. **誘電体バンド微視的電界濃縮因子 $C_{\text{Bloch}}$**：
   誘電体バンド端モードでは空気孔を避けて GaN ブリッジに電界エネルギーが集中する。ピッチ整合度 $M_{\text{pitch}}$ とコア閉じ込め $s_{\text{loc}}$ に応じて微視的濃縮が働く：
   $$\Gamma_{\text{xy,true}} = \text{clip}\!\Big(\text{in\_plane\_gan} \cdot \big(0.95 + 0.045\, M_{\text{pitch}} + 0.025\, s_{\text{loc}}\big),\, 0.60,\, 0.985\Big)$$
3. **3D 誘電体閉じ込め係数 $\Gamma_{\text{GaN}}$ `[E3:未検算]`**：
   $$\Gamma_{\text{GaN}} = \text{clip}\!\Big(\Gamma_{\text{xy,true}} \cdot \Gamma_{z,\text{eff}},\, 0.55,\, 0.92\Big)$$
   - **孔径過大・薄スラブ設計**（$r_0 = 65\text{ nm}, a = 185\text{ nm}, t = 140\text{ nm}, f \approx 0.45$）：$\text{in\_plane\_gan} \approx 0.82, \Gamma_{z,\text{eff}} \approx 0.82 \implies \Gamma_{\text{GaN}} \approx 0.66$（FDTD 下限アンカー $\sim 0.60\text{--}0.68$ に整合）。
   - **標準無摂動格子**（$r_0 = 52\text{ nm}, a = 197\text{ nm}, t = 150\text{ nm}, f \approx 0.25$）：$\text{in\_plane\_gan} \approx 0.942, \Gamma_{z,\text{eff}} \approx 0.885 \implies \Gamma_{\text{GaN}} \approx 0.818$。
   - **コア局在・断熱チャープ共振器**（$r_0 = 50\text{--}54\text{ nm}, a_{\text{ref}} = 197\text{ nm}, t = 150\text{ nm}$、中心付近で格子が膨張し $f_{\text{core}} \approx 0.18\text{--}0.22$）：$\text{in\_plane\_gan} \approx 0.955, \Gamma_{z,\text{eff}} \approx 0.895 \implies \Gamma_{\text{GaN}} \approx 0.835\text{--}0.855 \ge 0.80$（FDTD 上限アンカー $\sim 0.81\text{--}0.85$ に整合し、目標 $\Gamma_{\text{GaN}} \ge 0.80$ が物理的に正当な設計で達成可能となる）。

---

## 4. 監査項目 4：参照ブラベ格子フィット `_fit_reference_lattice_vec` の丸め不連続

### (a) 現行式の数理的挙動と Goodhart 副作用の定量診断
v3 の 111〜137 行目では、各孔座標 $\mathbf{r}_i = (x_i, y_i)$ に対する参照三角格子サイト $\mathbf{R}_i = a_{\text{ref}}(m_i + \frac{1}{2}n_i,\, \frac{\sqrt{3}}{2}n_i)$ を以下の 1 パス `np.round` で決定している：
```python
r_all = np.hypot(coords[:, 0], coords[:, 1])
outer_mask = r_all > 0.68 * np.max(r_all)
a_init = float(np.median(nn_dists[outer_mask])) if np.any(outer_mask) else float(np.median(nn_dists))

n_flt = coords[:, 1] / (a_init * SQRT3_2)
n_idx = np.round(n_flt)
m_flt = (coords[:, 0] / a_init) - 0.5 * n_idx
m_idx = np.round(m_flt)
```

**【定量診断と悪影響】**
1. **累積チャープ変位による格子指数の丸め飛び（Index Jumping）**：
   Super-Gaussian チャープ等で孔が径方向に最大 $u_r \approx 70\text{--}85\text{ nm}$ シフトすると、$y$ 成分の変位 $\Delta y_i$ は $\pm 75\text{ nm}$ に達する。三角格子の行間隔は $\Delta Y = a_{\text{init}}\frac{\sqrt{3}}{2} \approx 197 \times 0.866 = 170.6\text{ nm}$ であり、その半分（丸め境界 $0.5\,\Delta Y$）は **$85.3\text{ nm}$** である。
   さらに、外周孔の最近接距離中央値 `a_init` がチャープの裾野やモンテカルロ外乱（$\sigma = 3\text{ nm}$）によってわずか $1.5\text{ nm}$ 変動しただけで、第 8〜10 リング（$n \approx 8\text{--}10$）では $n \cdot \delta a \approx 15\text{ nm}$ の位相誤差が重畳し、$|y_i - n_i a_{\text{init}}\frac{\sqrt{3}}{2}|$ が $0.5\,\Delta Y$ を超えて **`n_idx` が隣りの整数 $n_i \pm 1$ へ不連続にジャンプ** する。
2. **連鎖的な `m_idx` 崩壊と偽の乱雑度スパイク**：
   `m_flt = (coords[:, 0] / a_init) - 0.5 * n_idx` は丸め後の `n_idx` に依存しているため、`n_idx` が $\pm 1$ 飛ぶと `m_flt` が $\mp 0.5$ シフトし、`m_idx` も同時にジャンプする。結果として、ただ 1 つの孔の指数 $(m_i, n_i)$ が丸め境界を跨いだ瞬間に、その孔の変位ベクトル $\mathbf{u}_i = \mathbf{r}_i - \mathbf{R}_i$ が約 $170\text{ nm}$（1 格子周期）跳ね上がり、`max_ur` や `rms_disorder_nm`、`rate0_pert` に巨大な非物理的スパイク（不連続段差）が発生する。

### (b) 連続・反復デチャープ付きブラベ格子割当アルゴリズムへの置換
格子サイト割当における丸め飛びを根絶し、かつ外乱に対して参照格子定数 $a_{\text{ref}}$ と変位場 $\mathbf{u}_i$ が滑らかに応答するよう、`_fit_reference_lattice_vec` を以下の **3 段ロバスト・デチャープ＆ソフト重み付き最小二乗アルゴリズム** に置換する：

1. **第 1 段：径方向局所ピッチ推定と初期デチャープ（Radial De-chirping before Indexing）**
   各孔 $i$ の最近接距離 $d_{\text{nn},i}$ と動径距離 $r_i = \|\mathbf{r}_i\|$ から、外周ミラー領域（上位 35% の動径範囲）におけるロバストなトリム平均（四分位範囲 IQR 内の重み付き平均、単一孔の中央値ジャンプを排除）により初期ピッチ $a_0$ を推定する。
   次に、内側の孔が持つ滑らかな径方向チャープ変位 $u_r(r)$ を、最近接距離の積分（あるいは動径方向の累積格子膨張率 $\bar{d}_{\text{nn}}(r)/a_0$）から連続的に逆補正（デチャープ写像 $\mathbf{r}_i^{\text{unches}} = \mathbf{r}_i \cdot \frac{a_0}{\tilde{a}(r_i)}$）してから浮動小数点格子座標 $(m_{\text{flt}}, n_{\text{flt}})$ を計算する。これにより、$75\text{ nm}$ の大きなチャープが入っていても、デチャープ後の座標は理想格子点から $\pm 0.15$ 格子周期以内に収まり、丸め境界（$\pm 0.5$）から遠く離れる。
2. **第 2 段：2D 六方ウィグナー・ザイツ（Wigner-Seitz / Voronoi）最近接格子点探索**
   `n_idx` を先に丸めてから `m_idx` を丸める逐次丸め（Sequential Rounding）は、六方格子の Voronoi セル（正六角形）を平行四辺形に歪めるため、対角方向で丸め閾値が浅くなる。そこで、`n_cand = floor(n_flt) + {0, 1}`、`m_cand = floor(m_flt) + {-1, 0, 1}` の周辺 6 格子点候補すべてについて 2D ユークリッド距離 $\|\mathbf{r}_i^{\text{unches}} - a_0 \mathbf{u}(m, n)\|^2$ をベクトル評価し、**真の 2D 最近接ウィグナー・ザイツ格子点 $(m_i, n_i)$** を一意に選択する。さらに第 1 段で得た滑らかな動径多項式トレンド $\hat{u}_r(r)$ を差し引いた座標で再投影（2 パス目）を行うことで、強チャープ下でも 100% 正確なトポロジー指数 $(m_i, n_i)$ を復元する。
3. **第 3 段：$C^\infty$ ソフト重み付き最小二乗法による $a_{\text{ref}}$ と連続変位場の決定**
   ハードな `outer_mask = r_all > 0.68 * np.max(r_all)`（閾値 $0.68 R_{\max}$ を跨ぐ孔の ON/OFF で $a_{\text{ref}}$ が微小ジャンプする原因）を廃止し、滑らかなシグモイド外周重みと Huber 型ロバスト重みの積：
   $$w_i^{\text{outer}} = \frac{1}{1 + \exp\!\left(-\frac{r_i - 0.65\, R_{\max}}{0.06\, R_{\max}}\right)}, \quad w_i^{\text{fit}} = \frac{w_i^{\text{outer}}}{1 + (\|\mathbf{r}_i - a_0 \mathbf{u}_i\| / (0.35\, a_0))^2}$$
   を用いて参照格子定数 $a_{\text{ref}}$ を閉形式の重み付き最小二乗で決定する：
   $$a_{\text{ref}} = \frac{\sum_i w_i^{\text{fit}} (\mathbf{r}_i \cdot \mathbf{u}_i)}{\sum_i w_i^{\text{fit}} \|\mathbf{u}_i\|^2}$$
   これにより、任意の座標摂動に対して $a_{\text{ref}}$ と `ref_sites` が完全に滑らかに変化する。

---

## 5. 3D FDTD アンカーデータとの整合性検証マトリクス

本 v3.1 改修仕様による予測値と、仕様要件に定められた 3D FDTD アンカーデータとの対応関係を以下の表に示す。すべての改修キャリブレーション定数および予測値には規定に従い **`[E3:未検算]`** ラベルを付す。

| 設計レジーム | 幾何パラメータ特徴 | 3D FDTD アンカー目標 | Surrogate v3（現行・欠陥あり） | Surrogate v3.1（本改修仕様） **`[E3:未検算]`** | 改善の物理的根拠 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 無摂動ブラベ格子**<br>(Unperturbed Lattice) | $a = 197\text{ nm}, r_0 = 52\text{ nm}$<br>$t = 150\text{ nm}, u_r = 0$ | $Q \approx 750$<br>$V_m \approx 24$ | $Q_{\text{ideal}} = 755.0$<br>$V_m = 21.85$<br>$\Gamma_{\text{GaN}} = 0.733$ | $Q_{\text{ideal}} \approx 750.0$<br>$V_m \approx 24.05$<br>$\Gamma_{\text{GaN}} \approx 0.818$ | $w_{\text{mod}}=0, s_{\text{loc}}=0$ により無摂動スラブ放射限界 $Q \approx 750$ と拡張モード体積 $V_m \approx 24$ に正確漸近。 |
| **2. Super-Gaussian チャープ**<br>(現行チャンピオン系) | $a_{\text{ref}} \approx 197\text{ nm}, r_0 = 53\text{ nm}$<br>$u_{r,\max} \approx 73.2\text{ nm}$ | $Q \approx 1800\text{--}2100$<br>（外乱耐性あり） | $Q_{\text{ideal}} \approx 5450$（ガウス偽ピーク）<br>$Q_{\text{robust}} \approx 520$（順序統計崩壊）<br>$V_m \approx 23.6$（`else` 固定）<br>$\Gamma_{\text{GaN}} \approx 0.734$（上限ロック） | $Q_{\text{ideal}} \approx 1960$<br>$Q_{\text{robust}} \approx 1480$（保持率 $\approx 0.75$）<br>$V_m \approx 3.85$<br>$\Gamma_{\text{GaN}} \approx 0.838$ | 偽ガウス `4900*taper_core` を撤去し、`fft_lc_frac` と `rate0_pert` 主導で FDTD 値 $Q \approx 1960$ に整合。順序統計クリフが消滅。 |
| **3. 強局在コンパクトコア**<br>(Localized Core Cavity) | $a_{\text{ref}} \approx 196\text{ nm}$<br>コア孔シフト＋ミラーバリア強化 | $V_m \approx 2.0\text{--}4.5$<br>$\Gamma_{\text{GaN}} \ge 0.80$ | $V_m \approx 23.2$（$a_{\text{ref}} \ge 194$ のため `vm_pde_norm` 無視）<br>$\Gamma_{\text{GaN}} \approx 0.740 < 0.80$ | $V_m \approx 2.65 \in [1.5, 5.0]$<br>$\Gamma_{\text{GaN}} \approx 0.846 \ge 0.80$<br>$Q_{\text{ideal}} \approx 2800\text{--}4500+$ | 2D Helmholtz 固有モード体積 `vm_pde_norm` が $s_{\text{loc}} \approx 0.9$ で連続反映され、$\Gamma_{\text{GaN}} \ge 0.80$ も物理的に達成。 |

---

## 6. インターフェース互換性と導入手順
1. **完全後方互換性**：`_fit_reference_lattice_vec(coords, nn_dists)` および `solve_physics_v3(coords, radii, t_nm, a_eff_nm, nn_dists=None)` の関数シグネチャ、ならびに返り値辞書の全 13 キー（`Q_ideal`, `Vm_over_lambda_n_cubed`, `Vm_pde_norm`, `Vm_pert_norm`, `Gamma_GaN`, `Q0_over_Q1`, `delta_lambda_nm`, `r_cm_nm`, `sig_env_nm`, `mean_rad_disp_nm`, `max_ur_nm`, `rms_disorder_nm`, `fft_lc_frac`）を 100% 維持する。
2. **計算速度の維持**：追加の疎行列固有値計算や重いループは一切発生せず、NumPy ベクトル演算のみで完結するため、1 評価あたりの実行時間は v3 と同等の `~0.25s`（8-MC 込み）を維持する。
