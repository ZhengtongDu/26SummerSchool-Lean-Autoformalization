# Workspace Instructions

默认按以下顺序读取：

1. `README.md`
2. `Task/PROJECT_ZONES.md`
3. `Inbox/MAINLINE_PROGRESS.md`
4. `Task/CURRENT_OBJECTIVE.md`
5. `Task/APPROVED_PLAN.md`
6. `Context/PROJECT_CONTEXT.md`
7. 与任务直接相关的区域 README

规则：

- `Inbox` 中未批准的草案不能直接执行。
- 正式研究实验开始前建立 goal，并先冻结合同、输入 checksum、环境和预算。
- 任何 LLM 调用都写入对应 run 的 trajectory 和 API ledger；不得记录 secret 值。
- 编译通过不等于语义忠实；报告必须区分 validity、faithfulness、proofability。
- `Experiment` 保存原始事实，`Context` 保存当前理解，`Paper` 只引用可追溯事实。
- `Archive` 默认不作为当前事实来源。
- 教程发布物不得包含研究、个人日志、API 配置或实验轨迹。
- 默认中文写作；Lean 标识符、schema 字段、模型名和 metric 保持英文。
