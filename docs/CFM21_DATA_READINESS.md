# CFM21（L0 强基线）数据可用性核查（2026-12-22，零计算）

## 目标
在冻结的 100 体系静态介电面板上建立 L0a/L0b/L0c 强基线，并用分组外验证（leave-one-system/family/DOI-out）报告真实性能。

## 已核实的联接关系（真实检查结果）
| 检查项 | 结果 |
|---|---|
| 冻结面板 `06_data/04_冻结研究面板/panel_dielectric_static_293_303K_v1.csv` | 100 体系，列 `inchikey,n_obs,T_mean,eps_mean,eps_median,panel_id` |
| 与 `molecule_identity_normalized_v1.csv`（364 条）联接 | **原始字符串联接 0 命中；去除连字符并大写后 100/100 命中** → 必须做 InChIKey 规范化 |
| 与 `dielectric_observations_normalized_v1.csv`（2529 条观测）联接 | 规范化后 **100/100 命中**，且面板体系全部有观测记录 |
| 分组键可用性 | 观测级有 `original_doi`、`source_sha256`、`source_row_index`（可按实验来源分组）；identity 有 `family`（化学家族分组） |
| 标签分布 | `n_obs`：1 条=48 体系、2–5 条=31、≥6 条=21（最多 35）→ 多来源体系可用于来源敏感性分析 |
| 计算环境 | `rdkit 2026.03.6`、`sklearn 1.9.1` 可用；已有历史特征块 `dielectric_association_features_feature_block.csv` 等 |

## 结论与下一步
- **联接可行**（规范化 InChIKey 即可 100/100），因此 L0 基准**不是数据缺失问题**；但必须用规范化键，否则会误判为“无重叠”。
- 下一步（下一轮执行）：构建 L0a（结构描述符）/L0b（孤立分子物理）/L0c（纯液体实验量，注意其已含集体响应，不能称纯单分子信息）特征表；统一外层划分（leave-one-system、leave-one-family、leave-one-DOI），超参只在训练折内选择；保存逐样本 OOF；同时报告 system-level 与 composition-level 指标，**不得跨粒度比较 MAE**。
- 数据不足处的处理：若某家族样本 <3 或来源分组过碎，输出 `NOT_ESTIMABLE`，不强行拆分。
