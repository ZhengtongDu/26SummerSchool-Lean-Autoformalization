# Lean Local Tutorial

## 本地部署

```bash
python3 serve.py --open
```

也可以手动打开：

```text
http://127.0.0.1:8787/
```

## 文件

- `index.html`：总入口，含官网内容整理和学习路径。
- `tutorial.html`：基础班、提高班和元编程讲义合并后的能力模块地图。
- `tutorial-module.html`：可通过 `?id=...` 直接进入任意模块，含前置提示、检查点、错误解释和实验室入口。
- `basic-10h.html`：10 小时基础班教程。
- `advanced-5h.html`：5 小时提高班预习教程。
- `chapter0-reader.html`：Initial Algebra Chapter 0 的中文精读、定制注解与逐节笔记工作区。
- `lean-lab.html`：调用本机 Lean 的网页代码实验室，可检查、运行并显示诊断。
- `resources.html`：官网材料、外部 Lean 资源和 workshop 摘要。
- `study-log.html`：学习时长、专注、中断与总结的本地仪表盘。
- `serve.py`：静态站点与本地学习日志服务。
- `lean-playground/`：Chapter 0 与统一教程共用的 Lake 工程、可运行示例和元编程 API 探针。
- `data/study-log.jsonl`：每次结束计时后追加一行学习记录。
- `data/chapter0-notes.json`：Chapter 0 笔记的浏览器同步数据。
- `notes/chapter0-functional-programming.md`：可直接交给 Codex 整理或答疑的 Chapter 0 笔记。
- `official-materials/basic/`：从官网镜像到本地的 D1-D6 直连讲义与代码；D2/D4 的分段 Lean 示例仍通过官网 live 链接访问。
- `data/tutorial-modules.json`：统一模块的依赖、来源、时长和实验示例索引。

计时器同时写入浏览器本地存储和 `data/study-log.jsonl`。若直接双击 HTML 打开，计时与日志页仍可使用，但不会自动写 JSONL；可从日志页导出 CSV 或 JSON。

Chapter 0 精读页的笔记会即时保存在浏览器。通过 `serve.py` 打开时，还会同步生成 JSON 与 Markdown；直接双击打开时可用页面内的“导出 Markdown”。

完整教程的模块完成状态保存在浏览器的 `ai4math:tutorial:modules:v1`，每个模块页面的细分检查点另行保存。模块依赖是提示而不是硬门槛，因此可以从排错、elaboration 或研究模块直接开始。

代码实验室使用 `leanprover/lean4:v4.28.0-rc1`，首次使用前可单独验证工程：

```bash
cd lean-playground
lake build
```

网页中的 Lean 编译接口只接受本机回环连接，单次检查或运行限制为 12 秒；必须通过 `serve.py` 打开才能使用。

D2/D4 的 Lean 代码目前由官网以 `live.lean-lang.org` 链接发布，没有暴露成直连 `.lean` 文件；本地资源页保留了外链入口。

提高班内容同时参考 `https://initial-algebra.net/zju-26-07/`：当前只把 Chapter 0 作为 5 小时学习主线，Chapter 1-7 在页面中标为预留路线。
