# AI4Math Summer School 项目结构与协作规则改造计划

状态：WAITING_FOR_USER_REVIEW  
日期：2026-07-16  
执行门禁：本文件只是一份 Inbox 草案。用户明确批准前，不创建 Task、Context、Experiment、Paper、Env、Archive 等目标结构，不迁移现有内容。

## 1. 目标

参考 LeanSpec-MVCL-Retrieval 的区域职责、审批门禁与当前事实管理方式，把本项目改造成同时支持两条主线的长期工作区：

1. Tutorial：教程网站、官方课程材料、可运行 Lean 示例与可分发版本。
2. Research：文献证据、研究判断、pilot 实验、汇报与后续论文材料。

改造后，任何文件都应能回答三个问题：

- 它属于当前规则、当前事实、实验事实、最终产出还是历史记录？
- 哪个路径是唯一权威副本？
- Codex 是否已经获得修改它的批准？

## 2. 采用的原则

- 复用 LeanSpec 的 Archive / Inbox / Task / Experiment / Env / Context / Paper 七区模型，并增加 Tutorial 作为独立产品区。
- 未审批方案只进入 Inbox；用户批准后才压缩进 Task/APPROVED_PLAN.md。
- Task 只保存当前生效目标与执行协议，不堆叠旧版本。
- Context 保存仍然有效的理解、研究判断和长期路线，不记录流水命令。
- Experiment 保存 pilot 合同、代码、运行日志、raw evidence、成本和结果。
- Paper 保存面向汇报、论文或演示的最终产出。
- Archive 保存历史决策、过期草案和迁移证据，默认不主动读取。
- Tutorial 与研究区物理分离；发布压缩包不得带入研究材料、个人笔记、日志或开发缓存。
- 每个 active artifact 只有一个权威路径；不用软链接维持旧目录。
- 除 Archive 和迁移图外，文档只写当前事实、当前规则和下一步。

## 3. 当前状态快照

当前顶层结构：

    README.md
    tutorial-site/
    summer-school-research/
    packages/
    Inbox/0716_PROJECT_STRUCTURE_REFACTOR_PLAN.md

当前内容规模：

- tutorial-site：约 15 MB，包含站点、官方材料、Lean playground、运行数据和验证脚本。
- summer-school-research：约 41 MB。
- packages/lean-tutorial-prototype.zip：约 10 MB。
- 文献区：31 个结构化 paper capsule，另有 read-paper workspace 与资产。
- pilot：P01、P02、P03，均为 NOT_STARTED。
- 当前研究判断：停止广泛文献扩张，主线转向 preflight 与 AgentEvalLean；pilot 尚未获准执行。

已发现的结构问题：

- summer-school-research 内仍有指向旧 research/... 路径的引用。
- 00_index 同时混放文献队列、证据注册、benchmark 表和实验索引。
- reports 同时包含历史决策、当前研究路线、验证报告和演示材料。
- proposals 中既有当前研究判断，也有已停止或仅作追溯的候选方案。
- readpaper_skill 是原始阅读证据工作区，papers 是规范化 capsule，两者缺少明确权威关系。
- tutorial-site 中运行数据、开发验证脚本、发布输入和面向用户的运行时文件尚未分层。
- packages 位于项目根目录，尚无确定性构建脚本和发布清单。

## 4. 目标一级结构

批准后建立八个一级区域：

    AGENTS.md
    README.md
    .gitignore

    Archive/
      README.md
      project-history/
      research-legacy/
      tutorial-release-history/

    Inbox/
      README.md
      MAINLINE_PROGRESS.md
      DRAFT_NEXT_PLAN.md
      0716_PROJECT_STRUCTURE_REFACTOR_PLAN.md

    Task/
      README.md
      PROJECT_ZONES.md
      CURRENT_OBJECTIVE.md
      APPROVED_PLAN.md
      EXECUTION_PROTOCOL.md

    Env/
      README.md
      ENVIRONMENT_RULES.md

    Context/
      PROJECT_CONTEXT.md
      curriculum/
      research/
        problem-framing/
        literature/
        project-selection/
        roadmap/
        syntheses/

    Experiment/
      README.md
      artifact-index/
      literature-audit/
      pilots/
        P01/
        P02/
        P03/
      llm-api-audit/

    Paper/
      README.md
      reports/
      slides/
      figures-tables/
      submission-notes/

    Tutorial/
      README.md
      site/
      tools/
      releases/

根目录不再保留 tutorial-site、summer-school-research 或 packages 三个临时分区名。

## 5. 各区权威职责

| 区域 | 权威内容 | 写入规则 |
| --- | --- | --- |
| Archive | 旧路径、历史决策、过期方案、旧发布清单、迁移记录 | 默认不读取；只在追溯时使用 |
| Inbox | 用户想法、待审阅计划、进度快照、下一审批 gate | 用户可随时修改；不能直接作为执行依据 |
| Task | 当前目标、已批准计划、区域规则、执行协议 | 只有用户批准后才能更新 |
| Env | Python、Lean、Lake、浏览器验证、远端与 secret 边界 | 只记录环境名、版本和变量名，不记录 secret 值 |
| Context | 当前仍有效的课程理解、研究判断、文献综合和长期路线 | 不写运行日志，不保留过期版本对比 |
| Experiment | pilot 合同、脚本、原始证据、运行日志、成本和结果 | 每次运行必须可重放；保存 checksum 和环境 |
| Paper | 汇报、论文、图表和投稿材料 | 只从 Context 与 Experiment 的已验证事实生成 |
| Tutorial | 网站源码、官方材料、Lean 示例、构建工具和发布包 | 与研究材料隔离；发布由 manifest 驱动 |

## 6. 精确迁移映射

### 6.1 教程与发布

| 当前路径 | 目标路径 | 处理 |
| --- | --- | --- |
| tutorial-site/ | Tutorial/site/ | 整体迁移，保持站内相对链接 |
| tutorial-site/scripts/verify_reader.mjs | Tutorial/tools/verify_reader.mjs | 从运行时站点移出 |
| packages/lean-tutorial-prototype.zip | Tutorial/releases/lean-tutorial-prototype.zip | 保留当前已验证包 |
| tutorial-site/README.md | Tutorial/README.md | 改为教程区入口；站点运行说明压缩到 Tutorial/site/RUN.md |
| tutorial-site/__pycache__/ | 不迁移 | 生成缓存 |
| tutorial-site/lean-playground/.lake/ | 不迁移 | 可重建缓存 |
| tutorial-site/data/study-log.jsonl | 本机运行数据，不纳入版本权威区 | 由服务器按需创建 |
| tutorial-site/data/chapter0-notes.json | 改为 chapter0-notes.example.json | 运行副本由服务器按需创建 |
| tutorial-site/notes/chapter0-functional-programming.md | 本机生成数据 | 不作为教程源码 |

### 6.2 文献与研究上下文

| 当前路径 | 目标路径 | 权威关系 |
| --- | --- | --- |
| summer-school-research/papers/Pxxxx/ | Context/research/literature/paper-capsules/Pxxxx/ | 规范化论文事实的权威副本 |
| summer-school-research/readpaper_skill/ | Experiment/literature-audit/readpaper-workspace/ | 原始提取、图片和 skill 执行证据 |
| summer-school-research/syntheses/ | Context/research/syntheses/ | 当前综合判断 |
| summer-school-research/proposals/（除 paper_packaging.md） | Context/research/project-selection/ | 项目筛选、碰撞审计与 stop 条件 |
| summer-school-research/00_index/READING_BATCHES.md | Context/research/literature/index/READING_BATCHES.md | 阅读批次说明 |
| summer-school-research/00_index/SOURCE_MANIFEST.md | Context/research/literature/index/SOURCE_MANIFEST.md | 来源清单 |
| summer-school-research/00_index/papers_master.csv | Context/research/literature/index/papers_master.csv | 论文主索引 |
| summer-school-research/00_index/reading_queue.jsonl | Context/research/literature/index/reading_queue.jsonl | 待读队列 |
| summer-school-research/00_index/second_tier_triage.md | Context/research/literature/index/second_tier_triage.md | 二级筛选 |
| summer-school-research/00_index/read_paper_execution_log.csv | Experiment/literature-audit/read_paper_execution_log.csv | 执行证据 |
| summer-school-research/00_index/evidence_registry.jsonl | Experiment/artifact-index/evidence_registry.jsonl | 证据注册表 |
| summer-school-research/00_index/claim_source_map.csv | Experiment/artifact-index/claim_source_map.csv | claim 到 source 的映射 |
| summer-school-research/00_index/benchmark_matrix*.csv | Experiment/artifact-index/ | benchmark 核验事实 |
| summer-school-research/00_index/experiments.yaml | Experiment/artifact-index/experiments.yaml | 实验索引 |
| summer-school-research/00_index/extract_handoff.awk | Experiment/literature-audit/tools/extract_handoff.awk | 审计工具 |

### 6.3 Pilot、路线与产出

| 当前路径 | 目标路径 | 处理 |
| --- | --- | --- |
| summer-school-research/pilots/P01-P03/ | Experiment/pilots/P01-P03/ | 保留合同与 NOT_STARTED 状态；修正旧 research/... 路径 |
| summer-school-research/reports/RESEARCH_PROGRAM_DRAFT.md | Context/research/roadmap/RESEARCH_PROGRAM.md | 去掉历史叙述，只保留当前路线 |
| summer-school-research/reports/ICLR_ROADMAP.md | Context/research/roadmap/ICLR_ROADMAP.md | 长期路线与冻结条件 |
| summer-school-research/reports/DEEP_RESEARCH_VALIDATION.md | Experiment/literature-audit/reports/DEEP_RESEARCH_VALIDATION.md | 文献审计交付 |
| summer-school-research/reports/SUMMER_SCHOOL_REPORT.md | Paper/reports/SUMMER_SCHOOL_REPORT.md | 暑校汇报正文 |
| summer-school-research/reports/SUMMER_SCHOOL_DECK_OUTLINE.md | Paper/slides/SUMMER_SCHOOL_DECK_OUTLINE.md | 演示结构 |
| summer-school-research/reports/DECISION_LOG.md | Archive/project-history/0716_RESEARCH_DECISIONS.md | 历史决策，不继续作为 current 文档 |
| summer-school-research/proposals/paper_packaging.md | Paper/submission-notes/PAPER_PACKAGING.md | 当前论文包装边界 |
| summer-school-research/proposals 中已停止项目的历史细节 | Archive/research-legacy/project-selection/ | 仅在当前 project-selection 摘要不再需要时归档 |

## 7. 需要新增的规则文件

### 7.1 AGENTS.md

默认阅读顺序：

1. README.md
2. Task/PROJECT_ZONES.md
3. Inbox/MAINLINE_PROGRESS.md
4. Task/CURRENT_OBJECTIVE.md
5. Task/APPROVED_PLAN.md
6. Context/PROJECT_CONTEXT.md
7. 任务相关的 Tutorial、Experiment 或 Paper README
8. 只有追溯旧路径时读取 Archive/project-history/MIGRATION_MAP.md

核心规则：

- 未审批 Inbox 草案不得执行。
- 正式研究实验前创建 goal。
- 有实质进展或结束回复前同步 MAINLINE_PROGRESS 与 CURRENT_OBJECTIVE。
- 默认中文；路径、schema、metric、模型名保持英文且可 grep。
- 不回显或提交 token、账号、认证文件和 .env。
- 删除 cache、模型、论文资产或旧归档前先确认。
- 教程发布包不得包含 Research、Inbox、Task、Context、Experiment、Paper 或个人运行数据。

### 7.2 Task/PROJECT_ZONES.md

明确八区权限，并增加 Tutorial 特殊规则：

- Tutorial/site 是网站运行权威副本。
- Tutorial/releases 是生成物，不反向修改源码。
- official-materials 视为来源资产；替换时记录来源 URL、日期和 checksum。
- 研究文档不得放进 Tutorial/site。
- 教程页面中的研究结论只能引用 Context 或 Experiment 的当前事实。

### 7.3 Task/EXECUTION_PROTOCOL.md

标准流程：

1. 读取 zones、progress、objective、approved plan。
2. 判断任务属于 Tutorial、Research Experiment 还是 Paper。
3. 未批准的新方案写 Inbox。
4. 执行任务创建 goal；纯文档审阅或小型只读检查可不创建。
5. 实验运行记录环境、命令、输入 checksum、输出路径、耗时和成本。
6. 教程改动运行静态链接、JavaScript、Python、Lean 和浏览器检查。
7. 发布包从 Tutorial/site 自动生成，不手工修改 zip。
8. 完成后更新进度、当前目标和必要日志。

### 7.4 Env/ENVIRONMENT_RULES.md

冻结以下当前事实：

- 教程服务：Python 标准库，默认 python3 serve.py --open。
- 教程核心浏览不依赖 Lean。
- 代码实验室可选依赖 Lean/Lake v4.28.0-rc1；缺失时必须优雅降级。
- Lean playground 的 .lake 可重建，不纳入发布或权威源码。
- 研究 pilot 的 Lean/Mathlib 版本以各自 EXPERIMENT_CONTRACT.yaml 为准，不强行统一为教程版本。
- API secret 只允许通过环境变量注入；不读、不写、不记录变量值。

## 8. 教程发布机制

新增 Tutorial/tools/build_release.py，使用 Python 标准库生成确定性 zip。

固定输入：

- Tutorial/site 中的 HTML、assets、serve.py、start 脚本、Lean 源码和 official-materials。
- data/tutorial-modules.json。
- clean chapter0-notes.json 与空 study-log.jsonl 由构建脚本注入。

固定排除：

- README、项目目标说明和研究材料。
- Inbox、Task、Context、Experiment、Paper、Archive。
- scripts、tests、截图、开发报告。
- .DS_Store、__pycache__、.lake、pytest cache。
- 个人 notes、study log、浏览器导出和临时文件。
- Git 元数据、secret、.env 和认证文件。

构建输出：

- Tutorial/releases/lean-tutorial-prototype.zip。
- Tutorial/releases/RELEASE_MANIFEST.json，保存在 zip 外，记录文件数、未压缩大小、SHA-256、构建时间和 Lean optional 状态。
- zip 内只包含 lean-tutorial/ 一个顶层目录，不包含用途说明文件。

## 9. 执行阶段

### Phase 0：审批与基线冻结

- 用户批准本计划。
- 将本文件压缩复制到 Task/APPROVED_PLAN.md。
- 创建 Task/CURRENT_OBJECTIVE.md，状态设为 structure_migration_in_progress。
- 生成迁移前 manifest：路径、大小、SHA-256、文件数。
- 不删除任何当前文件。

### Phase 1：建立控制区

- 创建 AGENTS.md、Task、Env、Context、Experiment、Paper、Archive 的 README 与规则文件。
- 创建 Inbox/MAINLINE_PROGRESS.md 和 DRAFT_NEXT_PLAN.md。
- 写入目标树和唯一权威路径。
- 先不迁移大文件。

### Phase 2：迁移 Tutorial

- tutorial-site 移入 Tutorial/site。
- 验证相对链接、服务器、Lean API 和启动脚本。
- 将验证脚本移入 Tutorial/tools。
- 添加确定性发布脚本。
- 把当前 zip 移入 Tutorial/releases，并重建一次对比 manifest。

### Phase 3：迁移研究上下文与文献证据

- 按第 6 节映射迁移 00_index、papers、readpaper_skill、syntheses 和 proposals。
- paper capsule 与 raw read-paper workspace 分别指定权威角色。
- 使用路径替换清单修正 research/...、summer-school-research/... 和旧 reports/... 引用。
- 不改写论文结论和实验数据内容。

### Phase 4：迁移 Pilot 与产出

- pilots 移入 Experiment/pilots。
- reports 按 Context、Experiment、Paper、Archive 分类。
- 修正三个 STATUS.md 和合同中的路径。
- 保持 P01/P02/P03 为 NOT_STARTED，不触发模型调用或实验。

### Phase 5：建立当前事实入口

- 从现有报告提炼 Context/PROJECT_CONTEXT.md。
- 创建 Task/CURRENT_OBJECTIVE.md，只写当前 preflight 目标和审批 gate。
- 当前选择结论写入 Context/research/project-selection/README.md。
- 历史决策日志进入 Archive，不在 current 文档重复方案演变。

### Phase 6：验证与旧目录退场

- 对迁移前后 manifest 做文件数、大小和 checksum 对照。
- 运行全路径扫描；除 Archive/MIGRATION_MAP 外不得出现失效旧路径。
- 通过所有教程、Lean、JSON、链接、压缩包和无 Lean 降级检查。
- 确认新权威路径可读后，旧 tutorial-site、summer-school-research、packages 目录才退出。
- 生成 Archive/project-history/MIGRATION_MAP.md。
- 更新 MAINLINE_PROGRESS、CURRENT_OBJECTIVE 和 goal 状态。

## 10. 验收标准

### 目录与规则

- 根目录只有八个职责区、AGENTS.md、README.md 和 .gitignore。
- 每个一级区有 README，说明权威内容、读取顺序和写入权限。
- Inbox 草案和 Task 批准计划能明确区分。
- active 内容不存在两个权威副本。

### 路径与证据

- 迁移前后所有非缓存文件均在 manifest 中对应。
- 31 个 paper capsule、3 个 pilot 合同、3 个 pilot 状态文件完整保留。
- P01/P02/P03 状态仍为 NOT_STARTED。
- rg 扫描不存在失效的 research/...、summer-school-research/...、tutorial-site/... 和 packages/... 引用；迁移图中的历史路径除外。
- 所有 CSV、JSON、JSONL 和 YAML 保持可解析。

### 教程

- Python 语法检查通过。
- JavaScript 与 JSON 检查通过。
- 本地链接全部存在。
- lake build 通过。
- 桌面与移动页面无横向溢出。
- 有 Lean 时实验室可以编译；没有 Lean 时正文可浏览且 API 返回 unavailable。
- 三种启动脚本仍可用。

### 发布包

- zip 完整性检查通过。
- 解压后可从新目录启动。
- zip 内只有 lean-tutorial/ 一个顶层目录。
- zip 内没有研究资料、项目目的说明、个人日志、个人笔记、cache、Git 元数据或绝对本机路径。
- RELEASE_MANIFEST 中 SHA-256 与实际文件一致。

## 11. 不在本次改造中执行

- 不运行 P01、P02、P03。
- 不新增文献搜索或 read-paper 批次。
- 不改写研究结论、项目排序或论文主张。
- 不重新设计教程页面。
- 不改变 Lean toolchain。
- 不提交、推送或发布压缩包到外部服务。
- 不删除原始论文资产、官方课件或历史归档。
- 不把 LeanSpec-MVCL-Retrieval 的项目专属规则原样复制过来，例如 official qrels、远端 GPU 或 AAAI Overleaf 规则。

## 12. 审批后的第一批交付

用户批准后，第一批改动只包含：

1. 八区空骨架和 README。
2. AGENTS.md、PROJECT_ZONES.md、EXECUTION_PROTOCOL.md、ENVIRONMENT_RULES.md。
3. APPROVED_PLAN.md、CURRENT_OBJECTIVE.md、MAINLINE_PROGRESS.md、DRAFT_NEXT_PLAN.md。
4. 迁移前 manifest 与 MIGRATION_MAP 草稿。

第一批经检查后再移动 Tutorial 和 Research 内容。这样目录规则先稳定，批量迁移不会依赖实施者现场决定。
