# EA17 方法与基组敏感性（第一阶段：四种溶剂冻结几何，r2SCAN-3c vs wB97X-D4/def2-TZVP vs def2-TZVPD）

脚本：`prep_ea17_method_sens.py`（生成输入）、`ea_method_sensitivity.py`（解析能量+布居并动态判定）、`ea_orbital_character.py`（Li s/p/d 自旋分解）。证据：`U11_EA_METHOD_SENSITIVITY.json`、`U11_EA_ORBITAL_CHARACTER.json`；表：`EA_METHOD_SENSITIVITY.csv`、`EA_ORBITAL_CHARACTER.csv`。

## 设计
在 r2SCAN-3c/SMD(乙腈) 优化的 Li⁺–溶剂阳离子几何上**冻结**（不重优化），同一 SMD(乙腈) 连续介质、仅电子能，比较三种层级：
- r2SCAN-3c/SMD（已有垂直 SP 记录，参考；def2-mTZVPP）
- wB97X-D4/def2-TZVP, SMD(乙腈)
- wB97X-D4/def2-TZVPD, SMD(乙腈)
每个层级对阳离子（+1, 1）与单电子还原中性自由基（0, 2）各做固定几何单点；EA_vertical = E(cation) − E(radical)。局部化由 **Mulliken 与 Loewdin 两种自旋布居**共同判定（默认阈值 0.75；阈值 0.60/0.70/0.75/0.80/0.90 敏感性检查），不是单一电荷判定。

## 结果（16 个 EA17 作业全部 SCF 收敛、ORCA TERMINATED NORMALLY；仅电子能，无 ZPE/热修正；SP 未做 STAB/频率，均为 PROVISIONAL 电子态身份证据）

| 溶剂 | 方法/基组 | EA_vertical (eV) | `<S**2>` 自由基 | Li 自旋 Mulliken | Li 自旋 Loewdin | 溶剂自旋 M / L | 默认阈值定位 | 阈值敏感（0.60–0.90） |
|---|---|---:|---:|---:|---:|---|---|---|
| 乙腈 | r2SCAN-3c | +1.4201 | 0.750056 | 0.9988 | 0.9864 | +0.0012 / +0.0136 | LI_CENTERED | 否 |
| 乙腈 | wB97X-D4/def2-TZVP | **+1.5504** | 0.750039 | 0.9953 | 0.9877 | +0.0047 / +0.0123 | **LI_CENTERED** | 否 |
| 乙腈 | wB97X-D4/def2-TZVPD | **+1.5640** | 0.750034 | 1.0482 | 0.9616 | −0.0482 / +0.0384 | LI_CENTERED | 否（Loewdin 0.9616 在 0.90 仍 LI） |
| DME | r2SCAN-3c | +1.4874 | 0.750137 | 0.9904 | 0.9573 | +0.0096 / +0.0427 | LI_CENTERED | 否 |
| DME | wB97X-D4/def2-TZVP | **+1.5874** | 0.750077 | 0.9874 | 0.9669 | +0.0126 / +0.0331 | **LI_CENTERED** | 否 |
| DME | wB97X-D4/def2-TZVPD | **+1.6053** | 0.750063 | 1.2336 | 0.8361 | −0.2336 / +0.1639 | LI_CENTERED（含警示） | **是**（0.90 时 Loewdin→MIXED） |
| EC | r2SCAN-3c | +1.4693 | 0.750082 | 0.9962 | 0.9808 | +0.0038 / +0.0192 | LI_CENTERED | 否 |
| EC | wB97X-D4/def2-TZVP | **+1.5947** | 0.750063 | 0.9870 | 0.9870 | +0.0130 / +0.0130 | **LI_CENTERED** | 否 |
| EC | wB97X-D4/def2-TZVPD | **+1.6088** | 0.750049 | 1.1127 | 0.8546 | −0.1127 / +0.1454 | LI_CENTERED（含警示） | **是**（0.90 时 Loewdin→MIXED） |
| DMC | r2SCAN-3c | +1.4760 | 0.750112 | 0.9994 | 0.9762 | +0.0005 / +0.0238 | LI_CENTERED | 否 |
| DMC | wB97X-D4/def2-TZVP | **+1.5834** | 0.750064 | 0.9940 | 0.9792 | +0.0060 / +0.0208 | **LI_CENTERED** | 否 |
| DMC | wB97X-D4/def2-TZVPD | **+1.6004** | 0.750053 | 1.2097 | 0.8465 | −0.2097 / +0.1535 | LI_CENTERED（含警示） | **是**（0.90 时 Loewdin→MIXED） |

## 能量位移（固定几何，仅电子能）
- **方法位移（r2SCAN-3c → wB97X-D4/def2-TZVP）：** 乙腈 +0.1303、DME +0.1000、EC +0.1254、DMC +0.1074 eV。
- **基组位移（def2-TZVP → def2-TZVPD，wB97X-D4）：** 乙腈 +0.0136、DME +0.0179、EC +0.0141、DMC +0.0170 eV。
- 注意：这些位移是**固定 r2SCAN-3c 几何、SMD 平衡溶剂化、电子能、垂直 EA** 下的数值；与裸溶剂的方法位移/基组位移不是同一参考（不混用）。各层级之间相对大小保持稳定（wB97X-D4/TZVP 与 TZVPD 下四溶剂 EA 排序 DME≈EC≈DMC > AN，差距 <0.06 eV，且均 Li 中心）。

## 电子定位结论
1. **所有 12 条方法/基组记录在默认阈值（0.75, Mulliken 与 Loewdin 双判据）下均为 LI_CENTERED。** 在 wB97X-D4/def2-TZVP 下，Li 自旋 Mulliken 0.987–0.995、Loewdin 0.967–0.988，溶剂自旋 ≤0.033；**未观察到电子转移到溶剂中心**。
2. **def2-TZVPD 出现弥散基组布居警示：** 四溶剂 Mulliken 自旋 on Li 均 >1（1.0482–1.2336），溶剂 Mulliken 自旋为负（−0.0482～−0.2336），Loewdin Li 分数降至 0.8361–0.9616；DME/EC/DMC 在阈值 0.90 时 Loewdin 变 MIXED，乙腈因 Loewdin 0.9616 仍 LI 不敏感。Mulliken 自旋 >1 / 负溶剂自旋是弥散基组下 Mulliken 划分的伪影/自旋极化表现，也提示自旋密度尾部更弥散；用纯布居阈值不能区分"强 Li 中心 + 弥散尾"与真正的 DIFFUSE 态，需 EA16 的密度差分/实空间电子扩展指标，目前仅记为**阈值敏感的 LI_CENTERED（含弥散/划分警示）**，不宣称 DIFFUSE。
3. **轨道角动量分解**（Mulliken reduced orbital spin，总自旋密度分解，不是单 SOMO 等值面）：
   - r2SCAN 弛豫态：Li s 0.769–0.810、p 0.186–0.234（s 占 Li 自旋 0.770–0.813），溶剂总自旋 0.0002–0.0088。
   - wB97X-D4/def2-TZVP：乙腈 Li s 0.7173/p 0.2780（s 占 0.7207），DME 0.6946/0.2928（0.7035），EC 0.7329/0.2541（0.7426），DMC 0.7198/0.2742（0.7242）；溶剂总自旋 +0.0046～+0.0130。
   - wB97X-D4/def2-TZVPD：乙腈 Li s 0.7624/p 0.2858（s 占 0.7274，溶剂 −0.0482），DME 0.9652/0.2685（0.7824，溶剂 −0.2336），EC 0.8620/0.2507（0.7747，溶剂 −0.1127），DMC 0.9439/0.2659（0.7802，溶剂 −0.2097）。
   - 均为 Li 的 s/p 混合原子轨道特征（约 70–81% s、19–29% p），以 Li 为中心；TZVPD 下 s 成分上升、p 稳定，溶剂负 Mulliken 自旋提示极化尾/划分伪影。

## 未完成/限制
- 所有 EA17 记录是固定 r2SCAN-3c 几何 SP，**无 STAB、无频率、无 ZPE/热/自由能修正**；是 PROVISIONAL 的方法/基组敏感性证据，不替代 EA13 全门验收（全门验收目前只对 r2SCAN-3c/SMD 的 4 个弛豫还原络合物成立）。
- 未做关键体系在 wB97X-D4/TZVP 或 TZVPD 下的几何重优化与频率/STAB；未做增广基组（ma-def2-TZVP 等）的 Li 络合物检验；EA16 高阶定位判据（SOMO、附着密度/密度差分、片段电子数变化、实空间分区、电子扩展指标）未完成；EA15 B/C/E 初猜、EA19 构象、EA20 配位数、EA21 通道竞争未做。
