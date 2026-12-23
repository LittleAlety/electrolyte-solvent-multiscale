# CFM08 阶段三结果：wB97X-D4/def2-TZVP 下 CN=4 两双齿 DME 还原态的自由基几何重优化

日期：2026-12-22（几何与电子能 23:37；实空间 23:51；频率 2026-12-23 01:05；阳离子频率 02:30）。状态：**DONE（wB97X-D4/def2-TZVP/SMD：几何 + 电子绝热 EA + 实空间自旋密度 + 频率验证 + ZPE 校正 EA 全部完成）**。作业 **5293824** `cfm08_cn4v_wb97x_radical_opt`：`! wB97X-D4 def2-TZVP TightSCF SlowConv Opt SMD(acetonitrile)`，电荷 0 多重度 2，33 原子，从 wB97X 优化阳离子几何（`cfm08_cn4v_wb97x_cation_opt`，Li–O 1.936–1.943 Å，CN=4，E=−625.723267824730 Eh）出发。证据 `CFM08_STAGE3_WB97X_RADICAL_OPT.json`（资产 `ASSET-U11-CFM08-STAGE3-WB97X-RADICAL-OPT`）。

## 1. 结果

| 量 | wB97X-D4/def2-TZVP（本作业） | r2SCAN-3c/SMD（既有，CN=4 两双齿对照） |
|---|---:|---:|
| 垂直 EA (eV) | **−0.0408**（wB97X 阳离子几何上的自由基 SP，5282791；固定 r2SCAN 几何 −0.0429） | +0.2968 |
| 自由基 Opt 循环 / 结果 | 27 循环 HURRAY，TERMINATED NORMALLY | 自由基 Opt+AnFreq，93 实模式 0 虚频（既有） |
| E(radical, relaxed) (Eh) | **−625.745371643794** | −625.107312639943（不同组成/方法，不可直接比能量） |
| S² | 0.750131 | 0.75025 |
| **电子绝热 EA (eV)** | **+0.6015** | +0.6248 |
| 弛豫增益 (eV) | **+0.6423**（−0.0408 → +0.6015） | +0.3280（+0.2968 → +0.6248） |
| 最终 CN（Li–O ≤2.3 Å） | **4**（两个双齿 DME 保留） | 4 |
| 最终 Li–O (Å) | **2.096, 2.096, 2.188, 2.211**（阳离子 1.936–1.943） | 2.051, 2.060, 2.097, 2.102 |
| 垂直态 Loewdin Li 自旋 | **0.542**（Mulliken 1.236） | 0.6623（Mulliken 1.1987） |
| 弛豫几何 Mulliken Li | **1.096** | 1.088 |
| 弛豫几何 Loewdin Li | **0.889** | 0.8297 |

## 2. 要点

1. **wB97X/TZVP 下 CN=4 两双齿自由基几何收敛且仍为 CN=4**：两个双齿 DME 全部保留，但 Li–O 显著拉长到 2.096–2.211 Å（r2SCAN 弛豫态为 2.051–2.102 Å）——配位更松。无配体逐出、无 CN 改变。
2. **绝热 EA 在两个层级间接近（+0.6015 vs +0.6248 eV，差 0.023 eV），而垂直 EA 符号相反（−0.0408 vs +0.2968 eV，差 0.338 eV）**：wB97X/TZVP 的弛豫稳定化大得多（+0.642 eV vs +0.328 eV），把垂直态的负 EA 拉回正值。→ "更高层级使 EA 转负"只适用于**垂直/固定几何**（TZVP）；**绝热** EA 在 wB97X/TZVP 与 r2SCAN 一致为正、数值接近。这进一步限制了此前"垂直 EA 符号基组依赖"结论的适用范围。
3. **原子布居**：wB97X/TZVP 垂直态（wB97X 阳离子几何）Loewdin Li 只有 **0.542**（r2SCAN 垂直 0.662），弛豫后升到 **0.889**（Mulliken 1.096）；r2SCAN 弛豫态 Loewdin 0.830。→ 两个层级都显示"垂直态偏弥散/非 Li 主导 → 弛豫后 Loewdin 偏 Li"的同向趋势，且 wB97X 的垂直–弛豫对比更强。
4. **未做的部分（限制）**：
   - ~~没有 wB97X/TZVP 频率验证~~ → **已完成**（5298796，93 模式、0 虚频；见 §2.2）。
   - ~~没有 wB97X/TZVP 实空间自旋密度 cube~~ → **已完成**（5298169；见 §2.1）。
   - 单一构象（从 wB97X 阳离子几何出发）；未尝试其他起始构象；无更高层级（如 TZVPD、CCSD(T)）验证。
   - ZPE 校正 EA 不可估计（无 wB97X 频率，也无阳离子频率）。
5. **成本**：02:32:43 × 4 核 = **10.1811 core-h**（sacct，已记账）。台账 378.79 core-h / 276 条；CFM 阶段 94.42 core-h / 62 作业（24.9%）。

## 2.1 追加：wB97X 松弛几何的实空间自旋密度（作业 5298169，00:08:08，0.5422 core-h，120³）

在 wB97X 优化后的 CN=4 自由基最终几何上做普通 wB97X-D4/def2-TZVP SP + `%plots 120³`（5298169，E=−625.745372007960 Eh，正常终止，S²=0.750131）。独立 cube 解析：

| 量 | wB97X **垂直**（阳离子几何，既有两个 cube） | wB97X **弛豫** CN=4（5298169，本次） | r2SCAN 弛豫 CN=4（对照） |
|---|---:|---:|---:|
| Voronoi Li 份额 | 0.042 | **0.500826** | 0.3851 |
| rms 半径 (Å) | 3.375 | **2.660124** | 2.842 |
| ≤2 Å 份额 | 0.1036 | **0.326634** | 0.2923 |
| >4 Å 份额 | 0.2028 | **0.063300** | 0.1023 |
| Mulliken Li | 1.1987 | 1.096345 | 1.088 |
| Loewdin Li | 0.5186 | **0.888602** | 0.8297 |
| 自旋积分 | 0.999793 | 0.999620 | 0.999656 |
| 判定 | ESCALATE（弥散） | **LI_CENTERED_COMPACT** | LI_CENTERED_COMPACT |

→ **wB97X/TZVP 下同样是"垂直弥散 → 弛豫后净自旋紧凑、Li 中心"**：实空间 Voronoi Li 从 0.042 升到 **0.501**、rms 从 3.375 降到 **2.660 Å**、Loewdin Li 从 0.519 升到 0.889。**弥散-紧凑转变不是 r2SCAN 的伪影**，在 wB97X/TZVP 上得到实空间独立证实（两种方法层级在弛豫后都给出 Li 中心紧凑态，wB97X 的 Voronoi Li 份额甚至更高：0.501 vs r2SCAN 0.385）。仍缺 wB97X/TZVP 频率验证（极小判定待频率）；但实空间定域判定已由 cube 支持，不再只依赖原子布居。

证据：`CFM_RELAXED_RADICAL_DENSITIES.json` 的 `CFM08_wB97X_relaxed_CN4` 项；`CFM08_STAGE3_WB97X_RADICAL_OPT.json` 的 `real_space_density` 字段。

## 2.2 追加：wB97X-D4/def2-TZVP AnFreq —— **频率验证局部极小**

作业 **5298796** `cfm08_cn4v_wb97x_radical_freq`（`! wB97X-D4 def2-TZVP TightSCF SlowConv AnFreq SMD(acetonitrile)`，电荷 0 多重度 2，几何 = 5293824 收敛的最终几何，sacct 01:08:31 × 4 核 = **4.5678 core-h**）`TERMINATED NORMALLY`，总运行 1h 08m 27.659s：

| 量 | 值 |
|---|---|
| 振动模式数 | **93**（3N−6，N=33） |
| 虚频 | **0**（最低五个实频 36.17、41.34、48.75、73.39、89.52 cm⁻¹） |
| E | −625.745372007960 Eh（与 5293824 最终几何 SP 一致） |
| S² | 0.750131 |
| ZPE | **0.29017932 Eh** |
| H | −625.43615608 Eh |
| G | −625.49966056 Eh |

→ **wB97X-D4/def2-TZVP/SMD 下，CN=4 两双齿 DME 还原自由基（Li–O 2.096–2.211 Å）是频率验证的局部极小**（最低实频 36.17 cm⁻¹，比 r2SCAN CN=4 的 98.96 cm⁻¹ 软，但仍明显正）。至此 CFM08 阶段三在 wB97X/TZVP 层级完成：几何、S²、绝热 EA、实空间密度、频率、ZPE 校正 EA（见 §2.3）齐备。证据：`CFM08_STAGE3_WB97X_RADICAL_OPT.json` 的 `frequency` 字段。

## 2.3 追加：wB97X 阳离子 AnFreq —— **ZPE 校正绝热 EA = +0.6161 eV**（RCI01 更正）

作业 **5301372** `cfm08_cn4v_wb97x_cation_freq`（wB97X 优化阳离子几何上的解析 AnFreq，`! wB97X-D4 def2-TZVP TightSCF SlowConv AnFreq SMD(acetonitrile)`，电荷 1 多重度 1；sacct 00:37:23 × 4 核 = **2.4922 core-h**）`TERMINATED NORMALLY`（总运行 0h 37m 20.8s）：**93 模式、0 虚频**（最低五个实频 36.16、38.61、39.77、66.04、79.79 cm⁻¹），E = −625.723266651146 Eh，**ZPE 0.29071485 Eh**，H −625.41364637 Eh，G −625.47616386 Eh → 阳离子在 wB97X/TZVP 下也是频率验证极小。

| EA 定义（CN=4 两双齿 DME 还原态，wB97X-D4/def2-TZVP/SMD） | 值 (eV) |
|---|---:|
| 电子绝热 EA | 0.6015 |
| ΔZPE = ZPE(cat 0.29071485) − ZPE(rad 0.29017932) | **+0.0146** |
| **ZPE 校正绝热 EA** = (E_cat+ZPE_cat) − (E_rad+ZPE_rad) = EA_elec + ΔZPE | **+0.6161** |
| H 基（焓差：H_cat − H_rad） | +0.6125 |
| G 基（吉布斯自由能差：G_cat − G_rad） | +0.6394 |

→ 首次给出该态的 **ZPE 校正（及 H/G 基）绝热 EA**；此前"ZPE 校正 EA NOT_ESTIMABLE（缺阳离子频率）"在 **wB97X/TZVP 层级对该态不再成立**（r2SCAN 的 ZPE 校正 EA 仍 NOT_ESTIMABLE）。ZPE 修正很小（+0.0146 eV），不改变任何排序或结论。**RCI01 更正（2026-12-23）**：此前本文件与相关 JSON/报告把 ZPE 校正 EA 写成 +0.5869 eV（ΔZPE −0.0146），是零点能项符号写反；按 EA = E⁺ − E⁰ 的定义，EA_ZPE = (E⁺+ZPE⁺) − (E⁰+ZPE⁰) = EA_elec + ZPE⁺ − ZPE⁰ = 0.6015 + 0.0146 = **+0.6161 eV**。H 基（H⁺−H⁰ = +0.6125 eV）与 G 基（G⁺−G⁰ = +0.6394 eV）不变。

## 3. 对 CFM26 的含义

CFM26 的 13 态表仍以 r2SCAN/wB97X 固定几何证据为基线（ACCEPT 5 / ESCALATE 7 / ABSTAIN 1）。本结果对"wB97X/TZVP 的 CN=4 态"增加了**几何/绝热 EA**与**实空间密度**证据：绝热 EA 为正且与 r2SCAN 接近；实空间自旋紧凑、Li 中心（VorLi 0.501、rms 2.660 Å、Loewdin 0.889）→ 满足 ACCEPT 的布居/实空间判据；**频率验证已完成（93 模式、0 虚频，最低实频 36.17 cm⁻¹）** → wB97X/TZVP 的 CN=4 弛豫态现在满足频率门。鉴于 CFM26 的 13 态表是在紧格点 NumFreq（CFM03）更正后按固定脚本生成的（其中 wB97X/TZVP 行对应的是**垂直** CN=4 态，仍为 ESCALATE），本结果**不改动 CFM26 表**；它作为该表的补充证据：wB97X/TZVP 的 CN=4 **弛豫**态 = LI_CENTERED_COMPACT、频率验证极小、绝热 EA +0.6015 eV（"wB97X 更高层级垂直 EA 为负"不适用于弛豫极小）。
