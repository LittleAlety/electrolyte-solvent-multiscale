# EA_COUNTEREXAMPLES — EA13 反事实测试与追加勘误

## 1. 动态验收器结构

`ea_r3_li.py` 不再写死 verdict / interpretation / 自旋数字 / EA 数字。它只做三件事：

1. 从原始 `job.out` 解析能量、SCF 状态、终止状态、几何收敛、频率、`<S**2>`、Mulliken 与 Loewdin 自旋布居；
2. 从冻结的裸溶剂证据文件 `U11_EA_UNIFIED_R2SCAN3C.json` 读取参考值并记录 sha256（基线冻结于 `U11_EA_BARE_REFERENCE_FREEZE.json`）；
3. 调用 `scripts/uer_v1.1/ea_state_acceptance.py` 的纯函数逐项判定，输出 `U11_EA_R3_LI_ACCEPTANCE.json` 与 `docs/EA_STATE_ACCEPTANCE.csv`。

每个记录分别给出以下验收位（互不替代）：

| 字段 | 含义 |
|---|---|
| job_terminated | 阳离子与自由基作业均 ORCA TERMINATED NORMALLY |
| scf_converged | 最终 SCF 收敛（最后状态不是 SCF NOT CONVERGED） |
| geometry_converged | 阳离子 Opt 收敛；对 SP 自由基仅当几何与阳离子一致时继承 |
| frequency_verified | 自由基态有频率块、优化收敛且 0 虚频（垂直 SP 无频率 → False，不冒充已验证） |
| wavefunction_stable | 仅当自由基态有收敛的 STAB 稳定结果才为 True；未做 STAB 时为 False 且 stab_status=NOT_ASSESSED |
| spin_purity | `<S**2>` 接近二重态 0.75（±0.05）且 Mulliken/Loewdin 总自旋均守恒 |
| population_available | Mulliken 与 Loewdin 自旋布居均存在 |
| electron_localization | 两种布居方案、默认阈值 0.75（LI≥0.75；SOLVENT≤0.25；其间 MIXED）；冲突/缺失/自旋不守恒一律 UNRESOLVED |
| target_state_eligible | 以上全部通过且几何匹配、EA 为正、裸溶剂参考哈希未变——缺一不可 |
| scientific_verdict | 由上述各位动态拼接的状态判定；分别区分“计算完成”与“科学验收” |

几何一致性：阳离子 Opt 终几何（结果目录 `job.xyz`）与自由基 SP 输入几何（`orca_jobs/ea_r3_li_<sol>_radical_sp/job.xyz`）逐原子比较，保存坐标 sha256（元素+坐标保留 6 位小数）与最大/均方根位移；容差 1e-3 Å。Round 173 数据实测最大位移 1e-8 Å，哈希一致。

## 2. 当前 Round 173 数据重审结果（不是新结论，而是验收分级）

| 溶剂 | 电子定位（Mulliken/Loewdin） | 几何匹配最大位移 Å | EA_垂直 eV | target_state_eligible | scientific_verdict |
|---|---|---:|---:|---|---|
| acetonitrile | LI_CENTERED（0.9988 / 0.9864） | 1e-8 | +1.4201 | False | LI_CENTERED_NO_FREQUENCY_VERIFICATION |
| DME | LI_CENTERED（0.9904 / 0.9573） | 1e-8 | +1.4874 | False | LI_CENTERED_NO_FREQUENCY_VERIFICATION |
| EC | LI_CENTERED（0.9962 / 0.9808） | 1e-8 | +1.4693 | False | LI_CENTERED_NO_FREQUENCY_VERIFICATION |
| DMC | LI_CENTERED（0.9994 / 0.9762） | 1e-8 | +1.4760 | False | LI_CENTERED_NO_FREQUENCY_VERIFICATION |

汇总（由 `aggregate_verdict` 动态产生）：`PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`。

要点：
- 垂直 SP 本身没有频率验证，且四个 Li 络合物自由基态均**未做 STAB**；因此即使四个作业正常终止、两种布居方案一致、几何完全匹配，**科学验收位仍为 False**，不能输出“已确认的统一 Li 中心结论”，只能是 PROVISIONAL。
- Round 173/174 已对弛豫后的还原络合物做了 Opt AnFreq（0 虚频，见 `U11_EA_R3_LI_RADOPT.json`），但那是另一组记录；即使该组频率通过，STAB 仍未评估。当前没有任何 Li 络合物自由基态满足全部验收位。
- 几何一致性检查已使“阳离子最终几何 = 自由基 SP 输入几何”从口头声明变为可核查的哈希与位移。

## 3. 反事实测试（`tests/unified/test_ea_state_acceptance.py`，13 项全部通过）

用一个所有验收位显式为 True 的基态记录做对照（`LI_CENTERED_ACCEPTED`），逐项施加以下反事实：

| # | 反事实 | 期望且实际得到的动态输出 |
|---|---|---|
| 1 | 四个计算均完成但电子全在溶剂 | 每记录 SOLVENT_CENTERED；汇总 `UNIFIED_SOLVENT_CENTERED_ACCEPTED`，不含 LI_CENTERED |
| 2 | 两个 Li 中心、两个溶剂中心 | 汇总 `HETEROGENEOUS_LI_CENTERED_SOLVENT_CENTERED`，非统一结论，ACCEPTED 不出现 |
| 3 | 自旋布居缺失 | population_available=False、electron_localization=UNRESOLVED；汇总 `UNRESOLVED_POPULATION_MISSING` |
| 4 | Mulliken 与 Loewdin 判定冲突 | method_conflict=True、UNRESOLVED；单记录 `UNRESOLVED_METHOD_CONFLICT`，汇总 `UNRESOLVED_MULLIKEN_LOEWDIN_CONFLICT` |
| 5 | 总自旋不守恒（sum=1.25） | spin_conserved=False、spin_purity=False、UNRESOLVED；汇总含 `TOTAL_SPIN_NOT_CONSERVED` |
| 6 | SCF 收敛但 STAB 失败（stable=False） | 单记录 `LI_CENTERED_STAB_UNSTABLE_NOT_ELIGIBLE`；汇总 `PROVISIONAL_...MISSING_wavefunction_stable`，不输出 ACCEPTED |
| 7 | 几何不匹配（最大位移 0.05 Å） | 单记录 `UNRESOLVED_GEOMETRY_MISMATCH`；汇总 `UNRESOLVED_GEOMETRY_MISMATCH` |
| 8 | EA 符号反转（EA_eV<0） | ea_sign_ok=False；单记录 `LI_CENTERED_EA_SIGN_INVERSION_REVIEW`；汇总只 PROVISIONAL 且缺 ea_sign_ok |
| 9 | 裸溶剂参考文件版本变化 | `reference_status` 返回 REFERENCE_VERSION_CHANGED；汇总 `REFERENCE_VERSION_MISMATCH_BLOCKED` |
| 10 | 只有三个作业成功 | 汇总 `INCOMPLETE_3_OF_4`（三记录或四记录中一记录未终止均如此） |

另有两项基础测试：坐标哈希/位移比较函数；0.78 与 0.72 阈值下 Mulliken/Loewdin 冲突与阈值敏感性标记。

## 4. 追加勘误（保留 Round 173 原文，不覆盖）

1. **`delta_vs_bare_eV` 撤回其“配位增益”解释。** `U11_EA_R3_LI.json` 中若出现 `delta_vs_bare_eV`（+0.3071/+1.0524/+0.4763/+0.6440 eV），是把**阳离子几何上的垂直络合物 EA** 减去**裸溶剂绝热 SMD EA**；两者定义不同（垂直 vs 绝热）且还原目标不同（Li 中心中性加合物 vs 溶剂 π* 阴离子）。按 EA14 规则，该差值不得解释为配位增益。原值保留为历史记录，`U11_EA_DEFINITION_AUDIT.json` 与 `EA_DEFINITION_AUDIT.md` 记录其撤回状态。
2. **“计算完成”不等于“科学验收”。** Round 173 原文以“8 个作业正常终止 + 自旋在 Li 上”给出 LI_CENTERED 结论；EA13 重审后的准确表述应为：四个垂直记录 `scientific_verdict=LI_CENTERED_NO_FREQUENCY_VERIFICATION`、`target_state_eligible=False`；汇总为 `PROVISIONAL_UNIFIED_LI_CENTERED:MISSING_frequency_verified+wavefunction_stable`。Round 174–175 的弛豫络合物频率（0 虚频）只补上了频率验证，STAB 仍未评估（`wavefunction_stable=False/NOT_ASSESSED`）。
3. **裸溶剂参考版本受冻结保护。** `U11_EA_UNIFIED_R2SCAN3C.json` 的基线 sha256 登记在 `U11_EA_BARE_REFERENCE_FREEZE.json`（首个基线为 8e5ee2438dd21aaf…完整值见文件）；若未来该文件被修改，验收器将输出 REFERENCE_VERSION_MISMATCH_BLOCKED，直到人工复核。
4. Round 174–175 的 `U11_EA_R3_LI_RADOPT.json` 中“还原络合物为真极小、自旋仍集中在 Li”仍然是该组计算的事实描述；其科学验收同样应按 EA13 位逐项报告（频率通过；STAB 未做；配位模式单一；基组/方法单一）。

## 追加更新（Round 179）

- 上表第 2 节写于弛豫络合物 STAB 之前。Round 179 已对四个 r2SCAN-3c/SMD 弛豫还原络合物完成 STAB（jobs 5261467–5261470），4/4 `stable`（最低本征值 +0.01248/+0.01803/+0.01559/+0.02427），与 Opt 终能量一致（<2e-7 Eh）。因此 **弛豫组**记录现在满足全部验收位：`target_state_eligible=True`、`scientific_verdict=LI_CENTERED_ACCEPTED`、汇总 `UNIFIED_LI_CENTERED_ACCEPTED`（范围限定见 `EA_SCIENTIFIC_CONCLUSIONS.md` Round 179 更新）。垂直 SP 组仍 PROVISIONAL（无频率/STAB）。全部数值仍由 `ea_r3_li.py` 动态解析，无手写 verdict。
- EA15 两初猜（A 默认、D-变体阳离子轨道 MOREAD）在固定阳离子几何上收敛到同一 Li 中心解；B/C/E 未运行，NOT_LOCATED。
