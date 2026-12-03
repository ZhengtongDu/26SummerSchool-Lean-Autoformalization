# Harness Schema

## TaskRecord

内部记录，可包含 `gold_statement`、`risk_tags` 和 `notes`。`TaskRecord` 只能由 runner/evaluator
读取，不得传给 model client。

## PromptTask

model client 唯一允许接收的任务类型，字段固定为 `task_id`、`track`、`nl_statement`、
`nl_proof`、`imports`、`context_id`、`output_contract`。它不包含 gold、真实 source identifier、
review notes 或 contamination annotation。runner 必须通过 `TaskRecord.to_prompt_task()` 建立
此边界。

## AgentEvent

每行 JSON 包含 `schema_version`、`seq`、`task_id`、`condition`、`round`、`kind` 和
`payload`。`kind` 取 `generate / compile / repair / stop`。生成事件保存完整候选和内容哈希；
编译事件保存原始 stdout/stderr、结构化 diagnostics、耗时与退出码。

## Semantic label

评测从独立 fixture annotation 读取 `faithful=true/false/unknown`，再与 Lean validity 交叉为
`V+F / V-F / notV+F / notV-F / UNKNOWN`。这不是模型自评，也不是真实 benchmark oracle。
