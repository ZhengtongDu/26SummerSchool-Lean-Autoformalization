# Offline Demos

```bash
python3 Experiment/demos/run_demo.py diagnostics
python3 Experiment/demos/run_demo.py repair
python3 Experiment/demos/run_demo.py drift
python3 Experiment/demos/run_demo.py viewer
```

前三个命令直接调用真实 Lean；viewer 从已保存 trajectory 生成静态数据文件。所有 Demo 使用
fixture，不连接网络或模型 API。
