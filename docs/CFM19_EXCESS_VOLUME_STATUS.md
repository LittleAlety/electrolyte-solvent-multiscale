# CFM19 — 超额摩尔体积（正丙醇–甲酰胺）数据可用性核查（2026-12-22，零计算）

## 核查结果
1. **指定来源 DOI 10.18596/jotcsa.1349140 不在本地 ThermoML 密度归档中**（归档为 `06_data/90_隔离与冲突/待分层/ML/data/raw/_archive/thermoml/density_api_20260926212004/`，94 页、370 MB、共 4697 条记录元数据）。
2. 归档中与"丙醇–甲酰胺"相关的独立实验记录（真实元数据，可追溯 DOI）：
   - **`10.1016/j.jct.2006.07.021`**（J. Chem. Thermodyn. 2006）：Compound 含 formamide、ethanol、**propan-1-ol**、1,2-ethanediol、1,2-propanediol；`PureOrMixtureData` 第 2 个数据集组分 = propan-1-ol(RegNum 3) + formamide(RegNum 1)；性质 Mass density (kg/m³)，方法 Pycnometric；约束 101 kPa，液相；**binary 408 data points / 4 data sets**（含全部 4 个二元体系）。
   - `10.1016/j.tca.2013.02.010`：formamide + propan-2-ol/propan-1-ol 的二元数据（含过量摩尔焓与密度，binary 88 点等）。
3. **但这些归档记录只有元数据（Component/Property/Variable/Constraint），数值数组（NumValues）已被剥离**（`NumValues` 仅出现在 `tml_elements` 列表中，无任何 `nNumValue/nVarValue` 数值）→ **无法从本地快照计算 V^E**。

## 判定
- CFM19 = **NOT_ESTIMABLE（本地数据缺数值）**；阻塞点：缺少 DOI 10.18596/jotcsa.1349140 的原文表格或完整 ThermoML XML；归档 API 缓存为元数据模式。
- 解锁条件：从出版方/作者开放存档获取原文表格，或获取 `10.1016/j.jct.2006.07.021` 的完整 ThermoML XML（NIST TRC）。获得数值后按预注册公式 `V^E = (x_A M_A + x_B M_B)/ρ_mix − x_A M_A/ρ_A − x_B M_B/ρ_B` 独立重算，并分别保存原文实测/原文派生/独立重算/质量冲突状态；混合焓须由独立数据或合法模拟获得，不得由密度推断。
- 本次未访问网络获取受限全文，未编造任何 V^E 数值。
