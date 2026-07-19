# Lean Autoformalization Exploration

这是关于 Lean statement autoformalization 的研究与工程工作区：把自然语言数学命题转换为
Lean theorem statement，并区分 `validity`、`faithfulness`、`proofability` 与
`repository correctness`。仓库优先保存可追溯的事实、合同、输入 checksum、编译诊断和
trajectory，便于后续复现实验与审阅。

当前基线是离线 harness：已完成本地 fixture 回放和 compiler-feedback loop 验收，尚未进行
真实模型调用，也不包含经验性 SOTA 结论。正式实验须先通过 `Task/` 中的门禁并冻结运行合同。

## Repository map

- `Context/`：当前研究理解与文献事实。
- `Experiment/`：代码、实验合同、输入、轨迹、原始结果与验证工具。
- `Paper/`：只引用可追溯证据的综述、图表和汇报材料。
- `Task/`：当前目标、批准计划与执行协议。
- `Inbox/`：待审阅草案和进度，不作为未批准实验的执行依据。
- `Env/`：Lean、Python 和模型调用的环境边界（不保存 secret）。
- `tutorial-site/`：与研究材料物理隔离的 Lean 教程源码。
- `Archive/`：历史方案和迁移证据，默认不是当前事实来源。

## Quick checks

Run the offline harness tests:

```bash
PYTHONPATH=Experiment/agent_harness \
  python3 -m unittest discover -s Experiment/agent_harness/tests
```

Run the local demos:

```bash
python3 Experiment/demos/run_demo.py all
```

Serve the tutorial site:

```bash
cd tutorial-site
python3 serve.py --open
```

详见 `Task/CURRENT_OBJECTIVE.md`、`Task/PROJECT_ZONES.md` 和
`Context/PROJECT_CONTEXT.md`。任何 LLM/API 运行都必须把 trajectory 和 API ledger 写入
对应 run，并且只能记录环境变量名，不能记录 secret 值。
