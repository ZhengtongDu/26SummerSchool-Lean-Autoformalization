# Execution Protocol

## 开始前

1. 读取 zones、progress、objective、approved plan 和相关区域 README。
2. 实验先冻结 task manifest、环境、条件、预算、停止规则和输出 schema。
3. 检查输入与环境 checksum；失败时停止正式运行，只允许 smoke test。

## 运行中

- 每个 run 保存配置快照、prompt、候选、Lean stdout/stderr、结构化诊断、事件时间线、
  token/tool/compiler 次数、耗时和停止原因。
- 原始输出不可被聚合结果覆盖；修复解析器后应从原始输出重放。
- 自动 semantic reviewer 只产生辅助信号；人工标签和争议裁决单独保存。
- 不允许隐藏重试或条件间不同预算。

## 完成后

1. 运行单元测试、离线回放、Lean 编译、schema 与链接检查。
2. 更新 `Inbox/MAINLINE_PROGRESS.md` 和 `Task/CURRENT_OBJECTIVE.md`。
3. 只有满足合同 gate 的结果才能进入 `Paper/`。
