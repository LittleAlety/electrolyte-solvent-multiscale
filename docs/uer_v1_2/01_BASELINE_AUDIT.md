# UER v1.2 — 01 BASELINE AUDIT（A01 版本冻结）

生成时间：2026-12-26T13:06:58+08:00；脚本 `scripts/uer_v1_2/audit/a01_baseline_freeze.py`；零新增算力。

## 1. 分支与冻结版本

| 项 | 值 |
|---|---|
| v1.2 worktree | `05_code/uer-v1.2-boundary`（独立 worktree，未触碰 main） |
| v1.2 分支 | `research/uer-v1.2-boundary` |
| v1.2 HEAD（建基线时） | `bce3ae5d`（父 `94384a81` = v1.1 Round 54 state commit） |
| v1.1 分支 / HEAD | `research/uer-v1.0` / `bce3ae5d` |
| 远端 `research/uer-v1.0` | `bce3ae5d6787f923f6b4694ba83b0793ba792470` |
| 远端是否已有 `research/uer-v1.2-boundary` | `None` |
| Prompt 参考 HEAD | `cd8f76ddececb0cf943bba36a999b889746dcf89`（= Round 53 state `cd8f76dd`） |
| 参考 HEAD 之后的增量提交 | 2 个：`94384a81`（Round 54 内容）、`bce3ae5d`（Round 54 state） |

**结论**：远端 `research/uer-v1.0` 在 prompt 给出的参考 HEAD `cd8f76dd` 之后确实有更新（Round 54），已读取并保留；v1.2 分支从更新后的 `bce3ae5d` 分出，没有回退或覆盖任何更新成果。

## 2. 计数口径（冻结时）

| 指标 | 值 |
|---|---|
| 测试（unified） | 289 |
| 资产（ASSET_REGISTRY 行） | 314 |
| WP 关联（WP_ASSET_LINKS 行） | 397 |
| 成本台账 | 652.47 core-h / 402 条作业 |
| 冻结证据目录文件数（已逐个 sha256） | 242，清单摘要 `71cbefcee0d78138…` |
| v1.1 工作树与 release 副本逐字节一致（CRLF） | True |
| v1.2 worktree 检出文件与 release 副本内容一致（git 检出时 CRLF→LF 规范化） | True |

> 注：prompt PART 2 写的是“约 650.84 core-h、397 条作业、313 项资产、395 项 WP 关联、288 项测试通过”，那是 Round 53 结束时的口径；Round 54（wB97X DME CN=3 NDO）之后为 652.47 core-h / 402 作业 / 314 资产 / 397 关联 / 289 测试。本审计以实际台账与注册表为准，并记录该口径差。

## 3. 成本与种子基线

- 台账 `total_core_hours_this_session = 652.47`，作业 402 条，HPC 队列 `empty`；v1.2 迄今新增 core-h = 0。
- v1.2 预算 50 / 200 / 500 core-h 为**规划上限**，不是已获批授权；本轮不提交任何新的 HPC 作业。
- 历史 GROMACS `gen-seed` 记录在案：[20261230, 20261231, 20261232, 20261233, 20261234, 20261235, 20261236, 20261237]；v1.2 分析脚本一律使用显式整数种子的 `numpy.random.default_rng`。

## 4. 环境

- Python 3.12.14；平台 Windows-11-10.0.26100
- 包版本：{"numpy": null, "scipy": "1.18.1", "pandas": "3.0.6", "scikit-learn": "1.9.1", "pyscf": "2.15.1", "pytest": "9.1.1", "statsmodels": null, "matplotlib": "3.11.2"}

## 5. 冻结证据政策

- v1.2 脚本只写 `08_evidence/uer_v1_2/`、`07_runs/uer_v1_2/`、`outputs/uer_v1_2/`、`registry/uer_v1_2/`、`docs/uer_v1_2/`；`run_guard._check_target` 拒绝写入 `08_evidence/07_*` 与 `07_runs/06_*`。
- 原始两个历史子仓库保持只读；v1.2 不修改 main、不 force push、不重写历史。
