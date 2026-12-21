# EA20 逐级结合电子能循环（DME）

脚本 `scripts/uer_v1.1/ea20_binding_cycle.py`；证据 `U11_EA20_DME_BINDING_CYCLE.json`。所有能量从 ORCA `job.out` 解析并冻结于证据 JSON，参考能量无硬编码。

定义：`B_plus = E(C2+) − E(C1+) − E(M)`；`B_zero = E(C2^0) − E(C1^0) − E(M)`；恒等式 `EA2 − EA1 = B_plus − B_zero`。负值表示结合放能。

几何协议：C2+、C1+ 各自 r2SCAN-3c/SMD(乙腈) 优化几何；还原态 C2^0、C1^0 在对应阳离子几何上的垂直 SP；M 为中性 DME 的 r2SCAN-3c/SMD 优化几何。仅电子能。

| C1 参考 | B_plus (eV) | B_zero (eV) | EA2−EA1 (eV) | B_plus−B_zero (eV) | 闭合误差 (eV) |
|---|---:|---:|---:|---:|---:|
| CN=3 n=2 (bidentate+monodentate) vs bidentate n=1 C1 | -0.6734 | -0.1630 | -0.5103 | -0.5103 | +0.00e+00 |
| CN=2 n=2 (two monodentate) vs bidentate n=1 C1 | -0.0785 | +0.4413 | -0.5198 | -0.5198 | +0.00e+00 |
| CN=4 n=2 (two bidentate) vs bidentate n=1 C1 | -1.2140 | -0.1855 | -1.0285 | -1.0285 | +2.22e-16 |
| CN=3 n=2 vs monodentate O1 n=1 C1 (secondary) | -1.2566 | -0.5841 | -0.6724 | -0.6724 | +0.00e+00 |

说明：
- 以双齿 n=1 为 C1：CN=3 的 B_plus = −0.6734 eV，B_zero = −0.1630 eV，EA2−EA1 = −0.5103 eV；第二 DME 对阳离子的稳定化比对当前垂直还原态强约 0.51 eV，完全解释 EA 从 1.3253 降至 0.8150 eV。
- 以单齿 O1 n=1 为 C1（次要参考，仅 CN=3 算例）：B_plus = −1.2566 eV，B_zero = −0.5841 eV，EA2−EA1 = −0.6724 eV。
- **CN=2（两个单齿）：** B_plus = −0.0785 eV，B_zero = +0.4413 eV，EA2−EA1 = −0.5198 eV；B_zero 为正表示第二 DME 对垂直还原态（两个单齿）相对 C1^0+M 是失稳的，而阳离子仅轻微稳定 → EA 下降约 0.52 eV。
- **CN=4（两个双齿）：** B_plus = −1.2140 eV，B_zero = −0.1855 eV，EA2−EA1 = −1.0285 eV；第二 DME 对 CN=4 阳离子的稳定化极强（−1.214 eV），对垂直还原态仅 −0.186 eV，差异 −1.029 eV → EA 从 1.3253 骤降至 0.2968 eV。
- **比较：** 三个 n=2 候选相对同一双齿 n=1 参考的 EA 下降（−0.52、−0.51、−1.03 eV）均被各自的 B_plus−B_zero 精确闭合（误差 0）；但 B_plus 与 B_zero 的绝对值差别很大——CN=4 的阳离子异常强稳定化（−1.21 eV）而还原态稳定化有限，是其 EA 低至 0.297 eV 的直接能量来源。CN=3 的 B_zero（−0.163 eV）比 CN=2（+0.441 eV）更负，说明其垂直还原态更受第二 DME 稳定化；CN=4 的 B_zero（−0.1855 eV）与 CN=3 接近，但 B_plus 更负得多。
- 这是**固定阳离子几何的电子能循环**（还原态为各阳离子几何上的垂直 SP），不是弛豫结合自由能；无 ZPE、热/熵、BSSE、构象系综或玻尔兹曼权重。
- B_zero 由原始总能量直接复算（非用代数式反推）；闭合误差数值上为零是同一批总能量代数恒等式的自洽检验，不构成独立实验验证。
