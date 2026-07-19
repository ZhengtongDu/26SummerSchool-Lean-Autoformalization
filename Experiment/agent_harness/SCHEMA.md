# Harness Schema

## TaskRecord

`task_id`、`natural_language`、`gold_statement`、`imports`、`risk_tags`、`notes`。

## AgentEvent

每行 JSON 包含 `schema_version`、`seq`、`task_id`、`condition`、`round`、`kind` 和
`payload`。`kind` 取 `generate / compile / repair / stop`。生成事件保存完整候选和内容哈希；
编译事件保存原始 stdout/stderr、结构化 diagnostics、耗时与退出码。

## Semantic label

评测从独立 fixture annotation 读取 `faithful=true/false/unknown`，再与 Lean validity 交叉为
`V+F / V-F / notV+F / notV-F / UNKNOWN`。这不是模型自评，也不是真实 benchmark oracle。
