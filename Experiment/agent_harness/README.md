# Lean Agent Harness

标准库实现的离线实验骨架。它把模型、Lean、诊断、修复策略、预算、轨迹和评测拆成独立
接口。本轮仅实现 fixture/replay client，不会读取或调用模型 API。

```bash
PYTHONPATH=Experiment/agent_harness python3 -m lean_agent_harness.cli run
PYTHONPATH=Experiment/agent_harness python3 -m unittest discover -s Experiment/agent_harness/tests
```

事件 schema 见 `SCHEMA.md`。
