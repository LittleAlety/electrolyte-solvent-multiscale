# EA17 方法与基组敏感性（第一步：EC、DME 冻结几何）

脚本 `prep_ea17_method_sens.py`（生成输入）、`ea_method_sensitivity.py`（解析能量与自旋布居并分类）、`ea_orbital_character.py`（Li s/p 轨道自旋分解）。证据：`U11_EA_METHOD_SENSITIVITY.json`、`U11_EA_ORBITAL_CHARACTER.json`；表：`EA_METHOD_SENSITIVITY_EA17.csv`、`EA_ORBITAL_CHARACTER.csv`。

## 设计
在 r2SCAN-3c/SMD(乙腈) 优化的 Li⁺–溶剂阳离子几何上冻结（不做几何重优化），比较：
- r2SCAN-3c/SMD（已有垂直 SP 记录，参考）
- wB97X-D4/def2-TZVP, SMD(乙腈)
- wB97X-D4/def2-TZVPD, SMD(乙腈)
对阳离子（+1, 1）与单电子还原中性自由基（0, 2）各做固定几何单点；EA_vertical = E(cation) − E(radical)（同方法、同基组、同几何、同溶剂模型、仅电子能）。局部化由 Mulliken 与 Loewdin 自旋布居共同判定（默认阈值 0.75，并做 0.60–0.90 阈值敏感性），不是由单一电荷判定。

## 结果（全部 SCF 收敛、正常终止；仅电子能，无 ZPE/热修正；未对 SP 做 STAB/频率）

| 溶剂 | 方法/基组 | EA_vertical (eV) | `<S**2>` 自由基 | Li 自旋 Mulliken | Li 自旋 Loewdin | 溶剂自旋 Mulliken/Loewdin | 电子定位（默认阈值） | 阈值敏感？ |
|---|---|---:|---:|---:|---:|---|---|---|
| EC | r2SCAN-3c | +1.4693 | 0.750082 | 0.9962 | 0.9808 | 0.0038 / 0.0192 | LI_CENTERED | 否 |
| EC | wB97X-D4/def2-TZVP | **+1.5947** | 0.750063 | 0.9870 | 0.9870 | +0.0130 / +0.0130 | **LI_CENTERED** | 否 |
| EC | wB97X-D4/def2-TZVPD | **+1.6088** | 0.750049 | **1.1127** | **0.8546** | **−0.1127 / +0.1454** | LI_CENTERED | **是**（阈值 0.90 时 Loewdin→MIXED） |
| DME | r2SCAN-3c | +1.4874 | 0.750137 | 0.9904 | 0.9573 | 0.0096 / 0.0427 | LI_CENTERED | 否 |
| DME | wB97X-D4/def2-TZVP | **+1.5874** | 0.750077 | 0.9874 | 0.9669 | +0.0126 / +0.0331 | **LI_CENTERED** | 否 |
| DME | wB97X-D4/def2-TZVPD | **+1.6053** | 0.750063 | **1.2336** | **0.8361** | **−0.2336 / +0.1639** | LI_CENTERED | **是**（阈值 0.90 时 Loewdin→MIXED） |

- 方法位移（r2SCAN-3c → wB97X-D4/def2-TZVP）：EC +0.1254 eV，DME +0.1000 eV。
- 基组位移（def2-TZVP → def2-TZVPD，wB97X-D4）：EC +0.0141 eV，DME +0.0179 eV。
- **电子态身份结论：** 在两种方法与两种基组下，Mulliken 与 Loewdin 均把多数自旋放在 Li 上，默认阈值（0.75）下全部为 **LI_CENTERED**；**没有观察到电子转移到溶剂中心**。但 def2-TZVPD 下出现明显异常：Mulliken 自旋 on Li >1（EC 1.1127、DME 1.2336），溶剂 Mulliken 自旋为负（−0.1127/−0.2336），Loewdin Li 分数降至 0.8546/0.8361；阈值 0.90 时 Loewdin 变为 MIXED。Mulliken 自旋 >1 是弥散基组下 Mulliken 划分的已知伪影/自旋极化表现，提示自旋密度尾部更弥散；是否应归类为 DIFFUSE 或 LI_CENTERED+弥散尾需要密度差分/实空间扩展指标（EA16 未完成），目前仅记为**阈值敏感的 LI_CENTERED，含弥散/划分警示**，不是单纯 LI_CENTERED 的强断言。
- 轨道角动量分解（Mulliken reduced orbital spin，总自旋密度分解，非单 SOMO 等值面）：
  - r2SCAN 弛豫态：Li s 0.769–0.810，Li p 0.186–0.234，Li s 占 Li 自旋 0.770–0.813，溶剂总自旋 0.0002–0.0088。
  - EC wB97X-D4/def2-TZVP：Li s 0.7329、p 0.2541（s 占 0.7426），溶剂总自旋 +0.0130；DME/TZVP：Li s 0.6946、p 0.2928（s 占 0.7035），溶剂 +0.0125。
  - TZVPD：EC Li s 0.8620、p 0.2507（s 占 0.7747），溶剂 −0.1127；DME Li s 0.9652、p 0.2685（s 占 0.7824），溶剂 −0.2336。均为 Li 的 s/p 混合（约 70–81% s、19–29% p），仍为 Li 中心原子轨道特征，但 TZVPD 下弥散/极化尾更明显。
- 其余溶剂（乙腈、DMC）在 wB97X-D4/TZVP 与 TZVPD 固定几何的单点 **尚未运行（EA17 扩展待做）**；关键体系重优化也未做。当前所有 EA17 记录为**固定几何 SP，无 STAB、无频率**，故仅为 PROVISIONAL 的电子态身份证据，不替代 EA13 的完整验收。
