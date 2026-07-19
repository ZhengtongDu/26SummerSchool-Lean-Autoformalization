# Environment Rules

- 本地 Python：`python3`，当前基线为 3.14.0。
- P00 Lean：`lean --version` 对应 Lean 4.28.0-rc1，只使用 Lean core。
- 教程 playground 与 P00 可共用本机 Lean，但 P01–P03 必须服从各自合同的版本 pin。
- P00 编译超时默认 10 秒；临时 `.lean` 文件放在系统临时目录。
- 本轮模型实现仅允许 `FixtureModelClient` 和 `ReplayModelClient`。
- 真实 API adapter 启用前需要批准；secret 只能从环境变量读取，日志只保存变量名。
- 禁止把本机绝对临时路径当作可复现 artifact；轨迹使用项目相对路径和内容哈希。
