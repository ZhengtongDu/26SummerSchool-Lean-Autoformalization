# 真实 Compiler-Feedback Micro-Pilot 待审计划

状态：WAITING_FOR_USER_REVIEW  
前置条件：P00 离线 harness 已通过；本文件批准前不得调用模型 API。

## 目标

在同一 12 条本地 statement task 上完成真实模型工程小跑，检查自然生成候选的报错分布、修复
轨迹和语义漂移。该阶段仍是 smoke pilot，不用于发表统计结论。

## 条件

1. `ONE_SHOT`：一次生成、一次 Lean 编译后停止。
2. `COMPILER_FEEDBACK`：共享相同初始候选；失败时最多三轮，将完整 Lean diagnostic 返回模型。
3. `BLIND_RETRY`：若前两组出现明显差异，再以相同调用上限重跑，但只告知失败、不提供报错正文。

三个条件使用相同模型 ID、system prompt、temperature、任务顺序和输出 token cap。每个 item 的
初始候选只生成一次，再复制给需要的条件，避免初始 sampling 差异。

## 运行前必须冻结

- API provider、精确 model ID、route、temperature、top-p、seed 支持情况。
- 每题 generation/compile/token/time 上限和总费用上限。
- 12 条任务 manifest、checksum、prompt 和 Lean 4.28.0-rc1 环境。
- reviewer 表格与两人盲审安排；看不到 condition 和 trajectory。
- API ledger 路径、raw response 保存策略和 secret 环境变量名。

## 输出与指标

- 每轮 candidate、hash、diff、完整 stdout/stderr、diagnostic category、stop reason。
- V+F、V-F、notV+F、notV-F、UNKNOWN；validity 与 faithfulness 分开。
- generation/compile calls、input/output tokens、wall time、费用、time-to-valid。
- per-item transition、重复循环、无进展停止、feedback 造成的 semantic regression。

## Gate

- **继续扩展：** harness 无隐藏重试，人工标签可执行，并出现稳定且可解释的真实错误类型。
- **停止修框架：** schema、预算或轨迹无法可靠记录。
- **进入 Mathlib/Lean-GAP：** 12 条 smoke 完成后另建 20 条正式 manifest；不得把本地 12 条结果
  当作 benchmark 结论。
