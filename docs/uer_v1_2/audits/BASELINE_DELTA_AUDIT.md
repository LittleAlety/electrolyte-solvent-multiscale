# UER v1.2 — BASELINE_DELTA_AUDIT

生成时间：2026-12-26T13:06:58+08:00；脚本 `scripts/uer_v1_2/audit/a01_baseline_freeze.py`。

## 1. 远端检查

- `git ls-remote origin`：`refs/heads/research/uer-v1.0` = `bce3ae5d6787f923f6b4694ba83b0793ba792470`；`refs/heads/research/uer-v1.2-boundary` = `None`（新建前不存在）。
- `git fetch origin` 后本地 `origin/research/uer-v1.0` = `bce3ae5d6787f923f6b4694ba83b0793ba792470`（与远端一致）。
- `main` = `86dd0e14391253a6664e24e6d64465c1454cb7f4`（未触碰）。

## 2. 相对 prompt 参考 HEAD 的新增提交

参考 HEAD：`cd8f76ddececb0cf943bba36a999b889746dcf89`（Round 53 state，`cd8f76dd`）；参考内容提交：`83183f27`（Round 53 content，`83183f27`）。

| 提交 | 说明 |
|---|---|
| `bce3ae5d6787` | RESEARCH_STATE: head 94384a81 (Round 54: RCI15 NDO extension 8 - wB97X DME CN=3 NDO: relaxed Li Loewdin 0.8895, vertical 0.8502, both strongly Li-centred; vertical->relaxed +0.0393 (r2SCAN 0.8015 -> 0 |
| `94384a81c86f` | Round 54: RCI15 NDO extension 8 - wB97X-D4/def2-TZVP/SMD NDO for the DME n=2 CN=3 (bidentate + monodentate) reduced state [Li(DME)2] (nao 506; jobs 5394929/5394930 relaxed at the wB97X-relaxed radical |

## 3. 增量内容（Round 54，已保留，未回退）

- 内容提交 `94384a81`：RCI15 NDO extension 8 —— wB97X-D4/def2-TZVP/SMD 层级 DME n=2 CN=3（bidentate + monodentate）弛豫态与垂直态的 NDO；作业 5394929/5394930（弛豫 radical/cation）、5394935/5394936（垂直 radical/cation）、5395172（molden）= **1.6305 core-h**。
- 关键结果：弛豫主导附着 NDO Li Löwdin 0.8895（Mulliken 1.0594）；垂直 0.8502（Mulliken 1.1664）；垂直→弛豫 +0.0393（r2SCAN 同向 0.8015→0.866）；自由基单点在 wB97X 阳离子几何上比阳离子低 0.7352 eV（束缚，与 CN=4 的 +0.0408 eV 不束缚不同）。
- state 提交 `bce3ae5d`：ledger 652.47 core-h / 402 jobs；assets 314；links 397；tests 289。
- 对 v1.2 的影响：C05（DME 高层级 NDO）中 CN=3 的 relaxed/vertical 已完成，剩余 CN=2 与 n=1；H1203/H1204 的 wB97X 证据集更完整；v1.2 的 C02 四点循环因此可同时覆盖 EC2 trans、EC2 cis、DME CN=4、DME CN=3。

## 4. 未发现的内容

- 远端没有其他分支/提交触及 `research/uer-v1.0`；`main` 无变化；两个原始历史子仓库未改动。
- 无需要回滚或覆盖的冲突；v1.2 分支从 `bce3ae5d` 新建，未修改历史。
