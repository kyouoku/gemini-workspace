# 研究方針書 (Research Policy)
**GaN系短波長マイクロ発振器に向けたモアレフォトニック結晶・トポロジカルナノ共振器の設計と加工誤差・下地基板ロバスト性の数値実証**

| 版 | 日付 | 主な変更 |
| :--- | :--- | :--- |
| rev1 | 2026-10-26 | 初版 |
| rev2 | 2026-10-26 | 物理記述の誤り修正、エビデンスレベル導入、数値検証方針・ロードマップ追加、ディレクトリ構成・文献目録を実態に合わせて修正（詳細は §11） |
| rev3 | 2026-10-27 | プロジェクト方針を「約3ヶ月・完全シミュレーション完結」の **GaN 系短波長マイクロ発振器（$\lambda_0 = 440\text{ nm}, n = 2.40$）** に重点化。極小 $V_m$ 追求から「適度な $V_m = 1.5\sim 5.0\,(\lambda/n)^3$ × 加工誤差・下地基板ロバスト性（$Q$ および $V_m$ 安定性）」への戦略転換と確定目標数値セット（§2.1, §2.2, §5.4）を新設、ロードマップ（§9）を更新 |
| **rev4** | **2026-12-03** | **P0 理論監査（`20261027-12`〜`14`）および EAT Iter 1–22 の実証結果を統合。①目標仕様（§2.2）を「必須物理ゲート＋従来構造比 $Q_{\text{worst}}$ 優位（2階層ターゲット）」へ再設計し、アスペクト比上限（$\le 2.80$）・系統誤差コーナー・側壁電界参加率 $S_{\text{wall}}$ を導入、②完全均一孔径を厳守しつつ有限外形（1D ラダー・WGM ディスク）解禁と 4 独立トラック×2 下地レジーム分離（§5.4）を策定、③旧 InGaAsP 1550 nm 詳細を別紙（`docs/legacy_ingaasp_1550nm_archive.md`）へ退避・RQ3 スコープを整理、④EAT×随伴勾配×Colab GPU 3D FDTD×Z840 PyMeep のマルチフィデリティ運用規約（§7.3）を新設** |

---

## 1. はじめに・本ドキュメントの位置づけ

本ドキュメントは、本研究室における電磁界解析・ナノ共振器設計・半導体マイクロ発振器（特に **GaN 系短波長マイクロレーザー**）開発に関する **研究方針・理論基盤・目標仕様・4トラックアーキテクチャ戦略・マルチフィデリティシミュレーション基盤・資料運用ルール** を体系的に定義する正本です。

> [!IMPORTANT]
> **プロジェクトの基本前提（約3ヶ月・完全シミュレーション完結）**
> 1. 本プロジェクト（想定期間：約3ヶ月）では半導体の実機試作は行わず、**すべて数値シミュレーション（2.5D Maxwell 随伴最適化 / Colab GPU 3D FDTD / Z840 PyMeep・MPB / レート方程式 / 統計的乱れ解析）で完結**します。
> 2. 研究室の主軸である **GaN 系短波長マイクロ発振器（基準波長 $\lambda_0 = 440\text{ nm}$、屈折率 $n_{\text{GaN}} = 2.40$）** を最終ターゲットとし、従来型 GaN 共振器（L3 欠陥 PhC・荒れマイクロディスク）を圧倒する斬新な非ボウタイ共振器構造の提案と、**加工誤差（ランダム乱れ $\sigma = 3\text{–}5\text{ nm}$ ＋系統プロセスバイアス）および下地基板条件（エアブリッジ `Sac_t` / $\text{SiO}_2$ / サファイア）に対する $Q$・$V_m$ ロバスト性の数値実証**を最終ゴールとします。
> 3. 旧 InGaAsP 系（$\lambda = 1550\text{ nm}, n = 3.40$）ボウタイ共振器および旧仕様書（SPEC-01 / SPEC-02）の検算履歴は [`docs/legacy_ingaasp_1550nm_archive.md`](./docs/legacy_ingaasp_1550nm_archive.md) に退避・保管しています。

### 1.1 エビデンスレベル表記ルール

本書では、記載内容の確度を区別するため、各項目に以下のタグを付けます。**[E3]/[E4] の数値は「目標値・仮説」であり、検証前に成果として引用してはいけません。**

| タグ | 意味 | 例 |
| :--- | :--- | :--- |
| **[E1]** | 査読論文で実験実証済み | Nature 2024 の特異点誘電体ナノレーザー（REF-01） |
| **[E2]** | 数値計算で確認済み（論文 or 自研究室で収束確認済み） | Z840 PyMeep で 3 点収束確認した $f, Q, V_m$ |
| **[E3]** | 理論提案・仕様書上の目標値（未検証） | §2.2 の Stretch 目標値、`outputs/20261027-12-...` の理論推算値 |
| **[E4]** | 探索的アイデア（実現性未評価） | §6 の将来展開テーマ |

---

## 2. 研究目的・リサーチクエスチョン・目標数値仕様

| ID | リサーチクエスチョン | 対応章 |
| :--- | :--- | :--- |
| **RQ1** | 低屈折率な **GaN 系短波長（$\lambda_0 = 440\text{ nm}, n = 2.40$）** と高屈折率材料（$n = 3.40$）において、ライトコーン拡大と側壁散乱（$S_{\text{wall}}$）が $V_m\text{–}Q$ トレードオフをどう支配するか。なぜ GaN 系では極小 $V_m$ よりも**適度な $V_m = 1.5\sim 5.0\,(\lambda/n)^3$ の緩やかな閉じ込め**が有利なのかを数値的に証明できるか。 | §2.1, §3, §7 |
| **RQ2** | GaN 短波長帯において、**完全均一孔径（$2r_0 \ge 60\text{ nm}, \text{AR} \le 2.80$）を厳守した 4 トラックの新規非ボウタイ共振器（2D単一格子渦・1D広幅ソリッドコアラダー・千鳥2重リングWGM・非周期/FW-BIC）**により、**ランダム加工誤差（$\sigma = 3\text{–}5\text{ nm}$）・系統プロセス誤差（$\Delta r_{\text{global}}, \Delta t$）・下地基板条件（Regime A/B）**の下で、従来型 L3 欠陥 PhC および荒れマイクロディスクを凌駕する単一モード発振器を実証できるか。 | §2.2, §5 |
| **RQ3** | *(Option / 将来展開)* 新規共振器（特に 1D ラダー `DFM-1D`）から光導波路への高効率断熱結合インターフェースを構築できるか。 | §6 |

---

### 2.1 なぜ GaN 系短波長発振器では極小 $V_m$ ではなく「適度な $V_m$ × 波数空間閉じ込め × 低側壁参加率 $S_{\text{wall}}$」を目指すべきか

1. **低屈折率（$n_{\text{GaN}} = 2.40$）に起因する広いライトコーンとフーリエ不確定性**:
   * InGaAsP や Si（$n \approx 3.4\text{–}3.5$）に比べ、GaN（$n \approx 2.40$）は規格化ライトコーン断面積が空気クラッドでも約 $2.0$ 倍、サファイア基板（$n = 1.78$）上では約 $6.4$ 倍に広がります。
   * 実空間でモード体積 $V_m$ を極小化すると波数広がり $\Delta k \sim 1/\Delta x$ が増大し、波数成分がライトコーン内へ溢れ出して $Q_{\text{rad}}$ が急落します。
2. **短波長（$\lambda_0 = 440\text{ nm}$）における過酷な側壁散乱と $S_{\text{wall}}$ の支配性**:
   * $\lambda_0 = 440\text{ nm}$ に対する加工誤差 $\sigma = 3\text{ nm}$ は、1550 nm 通信帯にスケール換算すると **$\sigma \approx 10.6\text{ nm}$**（$\sigma = 5\text{ nm}$ なら **17.6 nm**）に相当します。
   * Johnson-Joannopoulos 境界摂動論より、散乱損失 $1/Q_{\text{dis}}$ は体積割合 $\Gamma_{\text{GaN}}$ だけでなく、**荒れたエッチング側壁上の電界参加率 $S_{\text{wall}}$**（上下の平坦なエピ界面へのしみ出しとは明確に区別）に比例します。したがって、電界の腹を無孔 GaN 誘電体内部へ引き込み、エッチング側壁を電界の節付近に配置する構造設計が本質です。
3. **InGaN/GaN 活性層の利得体積確保と単一モード性の両立**:
   * 高い透明キャリア密度を要する InGaN 量子井戸では、空気ギャップではなく GaN 誘電体内部にある程度の体積（$V_m = 1.5\sim 5.0\,(\lambda/n)^3$）で電界を分布させる方が十分なモード利得を得られます。
4. **ランダム誤差と系統誤差双方に対するモード安定性（アンダーソン局在・崖の防止）**:
   * 全域フラットバンドのように有効質量が発散した浅い井戸ではランダム乱れでアンダーソン局在が発火し、また精密な多波干渉のみに依存する設計では $\Delta r_{\text{global}} = \pm 3\text{ nm}$ 等の系統バイアスで単一モード性や $Q$ が崖のように崩壊します。有限の復元剛性と広いスペクトル離隔（$\Delta\lambda \ge 3\text{ nm}$）を備えた「平坦な最適盆地」を設計することが不可欠です。

---

### 2.2 GaN 短波長マイクロ発振器の目標数値・プロセス防波堤・外乱条件（rev4 改訂版）[E3]

rev4 では、未検証の絶対値目標を全項目ハード条件化することによる局所最適トラップ（EAT Iter 16–22 の L3 微調整停滞）を防ぐため、評価指標を **「Tier-1（必須物理ゲート・従来構造比の一次実証）」「主KPI（$Q_{\text{worst}}$ 最大化）」「Tier-2（Stretch 目標）」** の2階層に分離し、さらに**アスペクト比上限・系統誤差コーナー・側壁電界参加率 $S_{\text{wall}}$**を正式導入します。

#### 表2.2-1：共振器パフォーマンス＆ロバスト性目標値（2階層制）

| 区分 | 評価指標 | Tier-1（必須ゲート / 一次実証） | Tier-2（Stretch 目標 [E3]） | 物理的意味・rev4 改訂根拠 |
| :--- | :--- | :--- | :--- | :--- |
| **主KPI (Q)** | **① 最悪ケース実効 $Q$ ($Q_{\text{worst}}$)** | **同条件 3D FDTD で従来 L3・荒れディスク比 $\ge 3\times$**<br>（$Q_{\text{worst}} = \min(Q_{\text{robust,P20}}, Q_{\text{sys,min}})$ を最大化） | **$Q_{\text{worst}} \ge 1.5 \times 10^4 \sim 3.0 \times 10^4$** | ランダム誤差（$\sigma=3\text{ nm}$ P20）と系統誤差コーナー最悪値の Minimax を直接最大化。**維持率 $Q_{\text{robust}}/Q_{\text{ideal}}$ は診断指標のみとし、高 $Q_{\text{ideal}}$ への逆転ペナルティを撤廃** |
| **Q値 (理想)** | **② 理想 $Q$ 値 ($Q_{\text{ideal}}$)** | **$\ge 2.0 \times 10^4$**（Regime A）<br>従来比 $\ge 3\times$（Regime B） | **$5.0 \times 10^4 \sim 2.0 \times 10^5$** | 無摂動状態でのライトコーン抑制能力 |
| **モード体積** | **③ 理想モード体積 ($V_{m,\text{ideal}}$)** | **$1.5 \sim 5.0 \, (\lambda / n)^3$**（必須） | $2.0 \sim 3.5 \, (\lambda / n)^3$ | 波数広がり $\Delta k$ 抑制と利得体積確保のスイートスポット |
| **モード安定性** | **④ $V_m$・重心の外乱安定性** | **$|\Delta V_m / V_m| \le 20\%$ かつ $\Delta r_{\text{cm}} \le 0.5 a$**<br>（ランダム P80 ＆ 全系統コーナー双方） | $|\Delta V_m / V_m| \le 10\%$ | 異常局在（アンダーソン局在・ホットスポット化）の完全防止 |
| **単一モード性** | **⑤ 高次モード抑圧比＆FSR** | **$Q_0 / Q_1 \ge 5$ かつ $\Delta \lambda \ge 3.0\text{ nm}$**<br>（公称 ＆ 全系統コーナー双方） | $Q_0 / Q_1 \ge 10$, $\Delta\lambda \ge 6.0\text{ nm}$ | サブ nm の誤差で崩れる「針の穴」解を構造的に排除 |
| **利得・界面** | **⑥ 誘電体閉じ込め $\Gamma_{\text{GaN}}$ ＆ 側壁電界参加率 $S_{\text{wall}}$** | **$\Gamma_{\text{GaN}} \ge 75\%$（推奨 $\ge 80\%$）**<br>かつ **$S_{\text{wall}}$ が従来 L3 比で有意低減** | $\Gamma_{\text{GaN}} \ge 85\%$ かつ低 $S_{\text{wall}}$ | 平坦な上下エピ界面へのしみ出しと、荒れたエッチング側壁への電界集中を $S_{\text{wall}}$ で分離監視 |

#### 表2.2-2：基本構造パラメータ・製造プロセス防波堤および外乱テスト条件（rev4）

| 項目 | 設定数値・条件 | 備考・物理根拠 |
| :--- | :--- | :--- |
| **ターゲット波長・屈折率** | **$\lambda_0 = 440.0 \pm 5.0\text{ nm}$**（$f_0 \approx 2.273\ \mu\text{m}^{-1}$）、**$n_{\text{GaN}} = 2.40$** | `simulation/run_sim.py` の既存 GaN モデルと完全整合 |
| **製造プロセス防波堤（厳守・緩和不可）** | ・**完全均一円孔**：全孔同一半径（$|r_i - r_0| \le 0.05\text{ nm}$）、最小孔径 **$2r_0 \ge 60.0\text{ nm}$**<br>・**最小壁厚**：全孔間および孔–有限外形端で **$w_{\min} \ge 40.0\text{ nm}$**<br>・**エッチングアスペクト比上限（新設）**：**$t / (2r_0) \le 2.80$** | ICP-RIE マイクロローディング完全排除と、高アスペクト比起因の側壁テーパー・荒れ悪化を構造的に防止 |
| **スラブ厚 $t$（レジーム別）** | ・**Regime A（エアブリッジ / `Sac_t`）**：**$t \in [140, 180]\text{ nm}$**<br>・**Regime B（$\text{SiO}_2$ / サファイア直置き）**：**$t \in [140, 200]\text{ nm}$**（$\text{AR} \le 2.80$ 厳守） | サファイア下地（$n=1.78$）では $t=160\text{ nm}$ で PhC の $n_{\text{eff}} \approx 1.97$ と余裕が極小のため、AR 上限付きで $t$ を解放（$\text{TE}_1$ 抑圧は $Q_0/Q_1$ ゲートで担保） |
| **トポロジー別フットプリント** | ・**2D スラブ / WGM ディスク**：外径 **$D_{\text{device}} \le 5.0\ \mu\text{m}$**（$R \le 2500\text{ nm}$、孔数 $40 \le N \le 900$）<br>・**1D ラダー / ナノビーム（新設）**：全長 **$L_x \le 10.0\ \mu\text{m}$**、全幅 **$W_y \le 1.2\ \mu\text{m}$**（孔数 $20 \le N \le 300$） | 1D 構造は断面積が 2D の約 1/5〜1/6 であり、3D FDTD / Colab GPU で超高速・多試行 MC が可能 |
| **加工誤差テスト条件（ランダム＋系統）** | ・**ランダム誤差**：孔位置 $\sigma_{\text{pos}}$・孔径 $\sigma_r$（＋有限外形では外周側壁荒れ $\sigma_{\text{edge}}$）= **$3.0\text{ nm}$（標準）/ $5.0\text{ nm}$（過酷）**<br>・**系統誤差コーナー（新設）**：一括孔径バイアス **$\Delta r_{\text{global}} = \pm 3.0\text{ nm}$**、スラブ厚誤差 **$\Delta t = \pm 5.0\text{ nm}$**（3D FDTD 最終検証では側壁テーパー角 $2^\circ\text{–}5^\circ$ も評価） | ランダム乱数だけでは検出できない「鋭い位相相殺の崩壊」「露光ドーズ変動への脆弱性」を評価ループ内で遮断 |
| **下地レジーム分離（新設）** | ・**Regime A（主軸）**：エアブリッジおよびエアブリッジ＋下部 GaN 基板（犠牲層厚 `Sac_t` $= 300\text{〜}500\text{ nm}$）<br>・**Regime B（拡張・専用トラック）**：$\text{SiO}_2$（$n=1.46$）またはサファイア（$n=1.78$）基板直置き | ライトコーン面積と $\sigma_z$ 対称性が本質的に異なるため 1 構造への同時強制を廃止し、レジーム別の最適構造マップを実証 |

---

## 3. 基底理論と物理的メカニズム

### 3.1 純誘電体ナノ共振器における運動量空間閉じ込めとトポロジカル保護
1. **面内閉じ込め（バンドギャップ / 包絡線井戸 / トポロジカルゼロモード）**:
   * **空間積分形ガウシアンチャープ**: 単純変位 $\Delta r \propto -r e^{-r^2}$ は外周で微分符号が反転し副共振器（サイドウェル）を生むのに対し、ひずみが単峰ガウシアンとなる積分形変位（2D 指数積分・1D 誤差関数 $\text{erf}$）により、単調な調和振動子型ポテンシャルを形成して高次モードを抑圧します。
   * **ディラック渦（Jackiw-Rossi ゼロモード, REF-05 [E1]）**: 単一三角格子上の三量体化ケクレ変調に巻き数 $w = +1$ の渦位相を与えることで、バンドギャップ中央に非縮退の単一トポロジカルゼロモードを誘起し、電界の腹を無孔 GaN ブリッジ中心に固定します。
   * **千鳥2重リング位相ロック WGM**: マイクロディスク内周に角度 $\pi/M_0$ ずらした千鳥2重孔リングを配置することで、0次垂直放射（角波数 $M_0$）を $1 + e^{i\pi} = 0$ で逆位相相殺しつつ、CW/CCW 結合（角波数 $2M_0$）を $1 + e^{i2\pi} = 2$ で強め合い、孔中心に電界の節をロックした単一モード定在波を形成します。
2. **面外放射損失の抑制（ライトコーン外ロッキング ＆ BIC）**:
   * 局在モードの 2D フーリエ成分をライトコーン外（$|\mathbf{k}_\parallel| > n_{\text{clad}} k_0$）へ集中させ、さらに Merging-BIC（$\gamma_{\text{rad}} \propto k^6$, REF-04 [E1]）や短周期サブ回折 K 点 Friedrich-Wintgen BIC（FW-BIC）により面外・基板側放射を抑圧します。
3. **旧特異点ボウタイ理論（REF-01 [E1]）の位置づけ**:
   * 高屈折率 InGaAsP（$n=3.40$）における極小ギャップ特異点（$E \propto (k_0\rho)^{-l}$）およびツイストモアレ（REF-02, REF-03）の詳細は [`docs/legacy_ingaasp_1550nm_archive.md`](./docs/legacy_ingaasp_1550nm_archive.md) に整理しています。低屈折率・短波長の GaN では側壁散乱とライトコーン拡大により極小ギャップ型が不利となるため、本研究の本命構造からはボウタイを排除します。

---

## 4. 旧ベースライン（InGaAsP 1550 nm）の参照サマリー

高屈折率材料比較用の InGaAsP 1550 nm ボウタイ付きツイスト格子モデル（`simulation/my_geometry.py` の `singular_bowtie_phc`）および旧発展案（`SPEC-01`, `SPEC-02`）の検算履歴・制約はすべて **[`docs/legacy_ingaasp_1550nm_archive.md`](./docs/legacy_ingaasp_1550nm_archive.md)** に退避済みです。

---

## 5. GaN 短波長（$\lambda_0 = 440\text{ nm}, n = 2.40$）の4トラック並列アーキテクチャ戦略 [E3]

P0 理論監査（[`outputs/20261027-12-gan-novel-structures-and-goal-audit/structure_audit_and_candidates.md`](./outputs/20261027-12-gan-novel-structures-and-goal-audit/structure_audit_and_candidates.md)）および EAT Iter 1–22 の実証結果から、以下3点が確定しました。
1. **2層重畳・孔融合モアレ（旧 SPEC-01 方式）**は、$D \le 5\ \mu\text{m}$ の GaN では孔融合部の充填率ステップ不連続によるライトコーン散乱とモアレ周期不足のため破綻する。
2. **狭幅・単一孔列 1D ナノビーム（旧 SPEC-02 母体）**は、外周側壁への電界染み出しにより側壁散乱悪化・$\Gamma_{\text{GaN}}$ 低下・サファイア下地漏洩を招く。
3. **従来型 L3 欠陥 PhC** を 50 変数で微調整しても（EAT Iter 16–22 チャンピオン `eat/archive/baseline_l3_iter22.py`）、$Q_{\text{dis}} \approx 7.8\times 10^3$ の壁と近接モードの崖に突き当たり、漸進的改善しか得られない。

これを踏まえ、rev4 では **「従来型 L3・荒れマイクロディスクを比較ベースラインとして凍結」** した上で、物理機構の異なる **4つの独立トラック（全構造で完全均一孔径・$w_{\min} \ge 40\text{ nm}$・$\text{AR} \le 2.80$ 厳守）** を種保護（Speciation）の下で並列設計・検証します（厳密数式カタログ：[`geometry_formulation_catalog.md`](./outputs/20261027-12-gan-novel-structures-and-goal-audit/geometry_formulation_catalog.md)）。

| トラック | 代表構造アーキテクチャ | 幾何スキーマ (`slab_shape`) | 主対象レジーム | 側壁散乱 ($S_{\text{wall}}$) 低減・ブレークスルー原理 |
| :--- | :--- | :---: | :---: | :--- |
| **Baseline（比較凍結）** | ① 標準 L3 欠陥 PhC<br>② EAT Iter 22 最適 L3（`eat/archive/baseline_l3_iter22.py`）<br>③ 側壁荒れマイクロディスク（`rough_microdisk`） | `infinite_slab` / `disk` | Regime A & B | **提案構造が $Q_{\text{worst}}$・$V_m$ 安定性・下地耐性で凌駕すべき基準線**（新構造探索からは除外） |
| **Track 1（2D単一格子）** | **`SC-DV-MBC`**：空間積分ガウシアンチャープ＋デカルト基底ディラック渦（$w=+1$）＋Merging-BIC 微調<br>（対抗案：ピン留め W1 モードギャップ・ヘテロ構造） | `infinite_slab` | **Regime A** | 孔融合ゼロ・サイドウェルゼロの単調調和井戸＋誘電体ブリッジ中心へのトポロジカル固定 |
| **Track 2（1D広幅ラダー）** | **`DFM-1D`**：外周凹凸ゼロの広幅 GaN リッジ（$W \approx 450\text{ nm}$）中央無孔ソリッドコア＋両脇2列 erf チャープ／モアレ孔 | `nanobeam` | **Regime A**（＋$\text{SiO}_2$） | 電界腹を無孔ソリッドコアへ集中し、外周側壁・孔側壁双方の $S_{\text{wall}}$ を大幅低減。3D FDTD が 2D の約 1/6 の計算量 |
| **Track 3（ハイブリッドWGM）** | **`MPL-WGM`**：外周無孔バッファ付きマイクロディスク＋角度 $\pi/M_0$ ずらし千鳥2重モアレ孔リング | `disk` | **Regime A & B（サファイア最有力）** | 0次垂直放射の逆位相相殺（$1+e^{i\pi}=0$）と $2M_0$ ブラッグ単一モード選択。高 $n_{\text{eff}}$ でサファイア直置きに強い（※系統バイアス耐性を厳格監査） |
| **Track 4（非周期・下地特化）** | **`SHU-IBE`**（黄金角ステルス超一様等方 PBG） / **`K-FW-BIC`**（短周期サブ回折 K点 Friedrich-Wintgen BIC） | `infinite_slab` | **Regime B（サファイア / $\sigma=5\text{ nm}$）** | 結晶異方性・ゾーン折り畳み1次回折を原理的に排除し、過酷乱れ・高屈折率下地での極限耐性を探索 |

---

## 6. 光導波路応用への展開（RQ3・スコープ定義）

> [!NOTE]
> **3ヶ月完結計画におけるスコープ境界（rev4）**: 本プロジェクト期間内では、**§6.1 共振器–導波路断熱結合（特に `DFM-1D` の延長としての結合設計）のみを Option（余力検証）** とし、スローライト導波路・トポロジカルドメインウォール導波路・モアレ空間ソリトン・動的再構成光配線は **Future Work（3ヶ月計画の対象外）** として明確に分離します。

### 6.1 共振器–導波路高効率断熱結合インターフェース（Option）
* 1D ラダー共振器（`DFM-1D`）のミラー孔列を段階的にテーパーし、無孔 GaN ストリップ導波路へ断熱結合させることで、負荷 $Q$ と取り出し効率のバランス（臨界結合条件）を評価します。

---

## 7. シミュレーション基盤・マルチフィデリティ運用規約

### 7.1 ソルバーと計算環境の役割分担

| 役割 | ソルバー・手法 | 実行環境 | 主な用途・所要時間目安 |
| :--- | :--- | :--- | :--- |
| **高速スクリーニング・EAT 探索** | 2.5D PML Maxwell 固有値＋3D 放射 Green 積分＋系統コーナー＋混合 MC (`eat/evaluators/v4` v4.2) | ローカル PC | 4トラック並列トポロジー探索、$S_{\text{wall}}$・系統コーナー監査（1〜6秒/件） |
| **全孔連続座標の勾配最適化** | 2.5D 随伴勾配法（`adjoint_25d.py` / `grad-probe`）＋ノイズ注入ロバスト最適化 | ローカル PC | 多孔座標の一括最適化（LLM の手作業スイープを置換） |
| **3D FDTD バッチ接地・多試行 MC** | GPU 3D FDTD（JAX ベース：`fdtdx` / 3D Yee+CPML カーネル） | **Google Colab GPU（T4 / L4 / A100）** | 3–5 iter 毎の 3D 接地バッチ検証（10–20 設計）、$\sigma=3\text{–}5\text{ nm}$ 10–20 試行 MC、下地基板スイープ（15秒〜3分/件） |
| **最終 `[E2]` 確定・バンド計算** | PyMeep 1.24.0 3D FDTD (MPI) ＋ MPB 1.11.1 | **HP Z840（20コア・128 GB RAM、`pmp`）** | 最終採用構造（4–6件）の査読標準ソルバーによる独立クロスチェック・3点解像度収束確認（18–31分/件） |
| **レーザー特性解析** | レート方程式・小信号変調解析（Python） | ローカル PC | 閾値・$\beta$・SMSR の整合検証 |

### 7.2 数値検証方針（全解析共通）

1. **単位の明示**: Meep の長さ単位は $1\ \mu\text{m}$、`resolution` は $1\ \mu\text{m}$ あたりの格子点数（`res=48` → 20.8 nm、`res=64` → 15.6 nm）。
2. **収束確認**: 最終 `[E2]` 報告する $f, Q, V_m, \Gamma_{\text{GaN}}$ は解像度・領域サイズ・PML 距離の収束を確認する。収束未確認の値は `[E3]` 扱いとする。
3. **サブピクセル平均化**: 全 3D/2.5D 計算で異方性サブピクセル平滑化（Farjadpour 法, REF-09）を有効化する。
4. **$V_m$ の定義**: $V_m = \int \varepsilon |\mathbf{E}|^2 dV \, / \, \max(\varepsilon |\mathbf{E}|^2)$ とし、最大値位置・解像度・正規化波長 $\lambda_0$ を必ず併記する。
5. **Q 値の信頼性**: Harminv（PyMeep）および Padé/ESPRIT（Colab GPU FDTD）で誤差列を確認し、$Q_{\text{rad}}, Q_{\text{lat}}, Q_{\text{sub}}, Q_{\text{dis}}$ を区別して記録する。Colab GPU FDTD は運用前に必ず既存 `validation_pool_v2_clean.csv`（Z840 PyMeep 実測 15 件）とクロス検証する。

### 7.3 マルチフィデリティ最適化・EAT 運用規約（rev4 新設）

2.5D サロゲート上での過適合・漸進的微調整停滞（Epoch 7 の教訓）を制度的に防ぐため、以下4層の閉ループ規約を厳守します。

1. **Layer 1 — EAT（メタ探索・トポロジー発明・トラック種保護）**:
   - Track 1〜4 ごとに**独立ニッチ（最低 3 イテレーションの保護期間）**を設け、単一スカラーによる未成熟トポロジーの早期淘汰を禁止する。
   - Baseline（L3 3孔欠損）は比較対象として凍結し、新構造探索からは除外する（`EAT_BAN_L3_CORE=1`）。
   - 2回連続 `<1%` 改善時は現行チャンピオンからの派生（`BaseCommit: pareto:0`）を禁止し、別トラックまたは Clean-Slate 構造探索へ強制遷移する。
2. **Layer 2 — 連続座標最適化の委譲（随伴勾配 / CMA-ES）**:
   - 多孔位置 $(x_i, y_i)$ の連続微調整は LLM の手探りスイープに依存せず、`adjoint_25d.py`（全孔随伴勾配）およびノイズ注入＋系統コーナー Minimax 最適化ドライバへ委譲する。
3. **Layer 3 — 3D FDTD 接地サーキットブレーカー（Google Colab GPU）**:
   - サロゲート上での EAT 実行は **最大 3〜5 イテレーションごと**に強制一時停止し、各トラック上位候補（計 5〜10 設計）を Colab GPU 3D FDTD で一括実測＋多試行 MC 検証する。
   - 3D FDTD 実測とサロゲートの順位相関が低下した場合、新規実測データを校正セットに追記して再校正し、`eat_ctl.py rebase-eval` で新エポックを開く。
4. **Layer 4 — 最終 `[E2]` 確定（HP Z840 PyMeep / MPB）**:
   - 各トラック優勝構造および比較ベースライン（計 4〜6 構造）について、HP Z840 PyMeep 3D FDTD（解像度収束確認＋系統テーパー角検証含む）で独立検証し、`[E2]` として正本確定する。

---

## 8. ワークスペース構成と運用ルール

ディレクトリ運用は `WORKFLOW.md`・`TASK_MANAGEMENT.md` に準拠します。

```text
gemini-workspace/
├── research_policy.md                  # 本ドキュメント（rev4・GaN 440nm 正本）
├── docs/legacy_ingaasp_1550nm_archive.md # 旧 InGaAsP 1550nm ベースライン＆SPEC-01/02 検算退避
├── TODO.md, WORKFLOW.md, TASK_MANAGEMENT.md, FLAG_MANAGEMENT.md, pmp.md
├── eat/                                # EAT 最適化ハーネス（task.md v2, eval.py, evaluators/v4 v4.2, archive/）
├── simulation/                         # 日常研究用 PyMeep FDTD コード群（正本）
├── new_architecture_ideas/             # 旧仕様書 YAML（参照アーカイブ）
├── materials/                          # 文献 PDF・構造化ダイジェスト・LITERATURE_DATABASE.md
├── tasks/ & outputs/                   # 理論導出・設計タスク（P0: 20261027-12〜14 完了・rev4統合済）
└── human_tasks/ & sim_runs/            # Z840 / Colab 3D FDTD 実行パッケージ＆実測 CSV
```

---

## 9. ロードマップ・優先順位（rev4・3ヶ月完全シミュレーション完結計画）

```mermaid
flowchart LR
    P0["P0: 理論監査・EAT基盤刷新 (完了)"] --> P1["P1: Baseline+4トラック初期3D FDTD接地"]
    P1 --> P2["P2: 種保護EAT×随伴勾配×Colab閉ループ最適化"]
    P2 --> P3["P3: ランダム+系統誤差・下地耐性のZ840最終[E2]実証"]
```

| フェーズ | 想定時期 | 内容 | 完了条件 |
| :--- | :--- | :--- | :--- |
| **P0（完了）** | 1ヶ月目 | ①GaN 440 nm 構造監査・数式カタログ・ロバスト勾配理論（`20261027-12`〜`14`）、②EAT Epoch 1–7 の教訓総括と Baseline L3 凍結、③`research_policy.md` rev4・`eat/task.md` v2・Evaluator v4.2 刷新 | rev4 方針確定、Evaluator v4.2 受入テスト全通過、Epoch 8 準備完了 |
| **P1（直近）** | 2ヶ月目（前半） | ①Colab GPU 3D FDTD（JAX）の構築と `validation_pool_v2_clean.csv`（Z840 PyMeep 15件）に対するクロス検証、②凍結 Baseline L3（Iter 22）＋ Track 1〜3 初期構造（`SC-DV-MBC`, `DFM-1D`, `MPL-WGM`）の 3D FDTD 横並び実測、③Evaluator v4.2 の再校正 | 3D FDTD 基準データ確立、Colab GPU FDTD 誤差検証完了、Track 1〜3 の初期性能を `[E2]` 把握 |
| **P2（中期）** | 2ヶ月目（後半） | ①種保護 EAT（Epoch 8+、L3 禁止）＋ `adjoint_25d.py` 全孔勾配最適化による Track 1〜4 の並列育成（Regime A/B 分離）、②3–5 iter 毎の Colab GPU 3D FDTD 接地サーキットブレーカーと Active Recalibration | Regime A および Regime B で従来 Baseline 比 $\ge 3\times$ の $Q_{\text{worst}}$ を達成する本命構造を特定 |
| **P3（総括）** | 3ヶ月目 | ①本命構造群の $\sigma = 3.0\text{ / }5.0\text{ nm}$ 多試行 MC（Colab GPU）＆系統誤差（$\Delta r_{\text{global}}, \Delta t$, 側壁テーパー角）評価、②下地耐性（`Sac_t = 300–500 nm`, $\text{SiO}_2$, サファイア）マップ完成、③HP Z840 PyMeep による最終 `[E2]` 収束確認＆論文用キラーフィギュア一式完成（余力で `DFM-1D` 導波路結合 Option） | 表2.2-1 の全 Tier-1 目標と従来構造優位性を `[E2]` で実証完了 |

---

## 10. 参考資料・文献・仕様書目録

> 収集した全論文・記事の包括的解説は [`materials/LITERATURE_DATABASE.md`](./materials/LITERATURE_DATABASE.md)、構造化ダイジェストは `materials/extracted/*.summary.md` を参照。

| ID | 種別 | 資料名 / タイトル | 格納パス | 概要・関連性 |
| :--- | :--- | :--- | :--- | :--- |
| **REF-01** | 論文 | Y.-H. Ouyang et al., *Singular dielectric nanolaser with atomic-scale field localization*, Nature 632, 287–293 (2024). | `materials/extracted/REF-01_Ouyang2024_Nature.summary.md` | 高屈折率ボウタイ比較基準 |
| **REF-02** | 論文 | X.-R. Mao et al., *Magic-angle lasers in nanostructured moiré superlattice*, Nat. Nanotechnol. 16, 1099–1105 (2021). | `materials/extracted/REF-02_Mao2021_NatNanotechnol.summary.md` | フラットバンド面内閉じ込め |
| **REF-03** | 論文 | R.-M. Ma et al., *Twisted lattice nanocavity with theoretical quality factor exceeding 200 billion*, Fundam. Res. 3(4), 537–543 (2023). | `materials/extracted/REF-03_Ma2023_FundamRes.summary.md` | 運動量空間モードロッキング |
| **REF-04** | 論文 | J. Jin et al., *Topologically enabled ultrahigh-Q guided resonances robust to out-of-plane scattering*, Nature 574, 501–504 (2019). | `materials/extracted/REF-04_Jin2019_Nature_MergingBIC.summary.md` | Merging-BIC（$\gamma_{\text{rad}} \propto k^6$、Track 1） |
| **REF-05** | 論文 | X. Gao et al., *Dirac-vortex topological cavities*, Nat. Nanotechnol. 15, 1012–1018 (2020). | `materials/extracted/REF-05_Gao2020_NatNanotechnol_DiracVortex.summary.md` | ディラック渦トポロジカル共振器（Track 1 核） |
| **REF-06** | 論文 | M. Albrechtsen et al., *Nanometer-scale photon confinement in topology-optimized dielectric cavities*, Nat. Commun. 13, 6281 (2022). | `materials/extracted/REF-06_Albrechtsen2022_NatCommun_DielectricConfinement.summary.md` | トポロジー最適化比較基準 |
| **REF-07** | 論文 | Q. Quan, M. Lončar, *Deterministic design of wavelength scale, ultra-high Q photonic crystal nanobeam cavities*, Opt. Express 19, 18529 (2011). | `materials/extracted/REF-07_Quan2011_OptExpress_DeterministicNanobeam.summary.md` | 1D 断熱ガウスアポダイゼーション設計（Track 2 基盤） |
| **REF-08** | 論文 | S. Matsuo et al. (*Nat. Photonics* 2010) / S. Yamaoka et al. (*Nat. Photonics* 2021) | `materials/extracted/REF-08_Matsuo2010_Yamaoka2021_ElectricalThermal.summary.md` | 電気駆動・放熱設計参照 |
| **REF-09** | 論文 | A. Farjadpour, S. G. Johnson et al., *Improving accuracy by subpixel smoothing in the finite-difference time domain*, Opt. Lett. 31, 2972 (2006). | `materials/extracted/REF-09_Farjadpour2006_SubpixelSmoothing.summary.md` | 異方性サブピクセル平均化（Evaluator v4.2 / FDTD 規範） |
| **P0-12** | 監査書 | *GaN短波長マイクロ発振器：既存構造の批判的監査と斬新共振器構造の多角的提案 & 幾何数式カタログ* | `outputs/20261027-12-gan-novel-structures-and-goal-audit/` | Track 1–4 構造（`SC-DV-MBC`, `MPL-WGM`, `DFM-1D`, `SHU-IBE`, `K-FW-BIC`）の厳密定義 |
| **ENV-01** | 環境書 | *シミュレーション実行環境ドキュメント (`pmp`)* | `pmp.md` | HP Z840（20コア・128 GB RAM）・PyMeep 1.24.0・MPB 1.11.1 |

---

## 11. 改訂履歴

### 11.1 rev4 の主な変更点（2026-12-03）
* **§2.2（表2.2-1, 表2.2-2）**: 絶対値一発ハード目標から「Tier-1 必須ゲート＋従来比 $Q_{\text{worst}}$ 優位（主KPI）＋Tier-2 Stretch 目標」の2階層制へ再設計。維持率ペナルティを廃し、**完全均一孔径厳守＋アスペクト比上限（$t/(2r_0) \le 2.80$）＋系統誤差コーナー（$\Delta r_{\text{global}} = \pm 3\text{ nm}, \Delta t = \pm 5\text{ nm}$）＋側壁電界参加率 $S_{\text{wall}}$＋有限外形フットプリント（1Dラダー/WGM）＋下地 Regime A/B 分離**を正式導入。
* **§4, §5**: 旧 InGaAsP 1550 nm 詳細・SPEC-01/02 検算表を `docs/legacy_ingaasp_1550nm_archive.md` へ分離退避。§5.4 を P0 監査統合版の「Baseline 凍結＋4独立トラック並列戦略」へ全面刷新。
* **§6**: RQ3 を「§6.1 断熱結合のみ Option、他は Future Work」にスコープ整理。
* **§7.1, §7.3, §9**: EAT 種保護 × 随伴勾配最適化 × Google Colab GPU 3D FDTD バッチ接地 × HP Z840 PyMeep 最終 `[E2]` 確定の4層マルチフィデリティ運用規約を新設し、ロードマップを同期。

### 11.2 rev3 以前の変更要約
* **rev3 (2026-10-27)**: GaN 短波長（440 nm, $n=2.40$）・完全シミュレーション完結・適度な $V_m \in [1.5, 5.0]$ 路線へ戦略転換。
* **rev2 (2026-10-26)**: 面内・面外閉じ込め記述の分離、エビデンスレベル `[E1]`–`[E4]` 導入、SPEC-01/02 検算・書誌誤り修正。
