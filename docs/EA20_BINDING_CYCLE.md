# EA20 逐级结合电子能循环（DME）

脚本 `scripts/uer_v1.1/ea20_binding_cycle.py`；证据 `U11_EA20_DME_BINDING_CYCLE.json`。所有能量从 ORCA `job.out` 解析并冻结于证据 JSON，参考能量无硬编码。

定义：`B_plus = E(C2+) − E(C1+) − E(M)`；`B_zero = E(C2^0) − E(C1^0) − E(M)`；恒等式 `EA2 − EA1 = B_plus − B_zero`。负值表示结合放能。

几何协议：C2+、C1+ 各自 r2SCAN-3c/SMD(乙腈) 优化几何；还原态 C2^0、C1^0 在对应阳离子几何上的垂直 SP；M 为中性 DME 的 r2SCAN-3c/SMD 优化几何。仅电子能。

| C1 参考 | B_plus (eV) | B_zero (eV) | EA2−EA1 (eV) | B_plus−B_zero (eV) | 闭合误差 (eV) |
|---|---:|---:|---:|---:|---:|
| bidentate n=1 C1 (basis for n=2 candidate) | -0.6734 | -0.1630 | -0.5103 | -0.5103 | +0.00e+00 |
| monodentate O1 n=1 C1 (secondary) | -1.2566 | -0.5841 | -0.6724 | -0.6724 | +0.00e+00 |

说明：
- 以双齿 n=1 为 C1：B_plus = −0.6734 eV，B_zero = −0.1630 eV，EA2−EA1 = −0.5103 eV；第二 DME 对阳离子的稳定化比对当前垂直还原态强约 0.51 eV，完全解释 EA 下降。
- 以单齿 O1 n=1 为 C1：B_plus ≈ −1.2565 eV，B_zero ≈ −0.5842 eV，EA2−EA1 = −0.6724 eV；同样闭合。
- 这是**固定阳离子几何的电子能循环**，不是弛豫结合自由能；无 ZPE、热/熵、BSSE、构象系综或玻尔兹曼权重。
- B_zero 由原始总能量直接复算（非用代数式反推）；闭合误差数值上为零是同一批总能量代数恒等式的自洽检验，不构成独立实验验证。
