# Lean Agent Harness

标准库实现的离线实验骨架。它把模型、Lean、诊断、修复策略、预算、轨迹和评测拆成独立
接口，并用 `PromptTask` 将 model-visible input 与包含 gold 的内部 `TaskRecord` 隔离。本轮仅
实现 fixture/replay client，不会读取或调用模型 API。

```bash
PYTHONPATH=Experiment/agent_harness python3 -m lean_agent_harness.cli run
PYTHONPATH=Experiment/agent_harness python3 -m unittest discover -s Experiment/agent_harness/tests
```

事件 schema 见 `SCHEMA.md`。

## NLLEAN50 conditions

lean_agent_harness.conditions defines the four planned conditions:
bare_llm, codex_5_6_without_lean_mcp, codex_5_6_with_lean_mcp, and
m2f_adapter. run_four_condition_fixture_suite is replay-only and writes
condition specs into trajectories; it has no provider implementation and is
not a path around NLLEAN50's require-frozen compilation gate.
