# P00: Compiler Feedback Micro-Pilot

P00 是离线工程验证，不是真实模型实验。12 条任务和全部候选均由 fixture 作者写定，模型
接口不联网；Lean 编译、diagnostic parsing、repair control、trajectory logging 和 aggregation
使用真实代码路径。

```bash
PYTHONPATH=Experiment/agent_harness python3 -m lean_agent_harness.cli run
```

输出位于 `runs/offline-fixture/`，必须同时显示 `NO_REAL_MODEL_CALLS` 与
`NO_EMPIRICAL_CLAIMS`。后续真实运行需要替换数据与 client，并重新审批合同。
