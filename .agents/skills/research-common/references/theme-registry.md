# 统一主题注册表

项目根目录的 [themes.yaml](../../../../themes.yaml) 是对象调研、分析任务和图谱共用的主题词表。主题名与子主题名不在各技能内分别维护；目录格式及时间规则以 [交付规范](delivery-policy.md) 为准。

用户仅登记主题或子主题时，只维护主题词表。计划任务按 [计划纳入条件](theme-planning.md#计划纳入条件) 另行登记。

执行 `themes --workspace .` 可查看派生的 `children` 和 `is_leaf`。这两个字段由注册表实时计算，无需写入 YAML。对象调研只选叶子主题，分析可选任意层级。新增首个子主题前核查原有计划及报告，按[拆分与归属规则](theme-planning.md#计划纳入条件)处理。

每项包含稳定 id、英文 slug、显示名 name、父主题 parent 和可选 aliases。parent 引用父主题 ID，完整路径沿父链依次展开，显示名使用面包屑。登记可持续研究的方向。Codex、Claude Code 等对象复用已有对象 ID，无需逐项注册主题。

```yaml
schema_version: 1
themes:
  - id: agent
    slug: agent
    name: Agent
    parent: null
  - id: agent-memory
    slug: memory
    name: 记忆
    parent: agent
    aliases: [智能体记忆]
```

以上主题的 ID 为 `agent-memory`，两个入口的目录均为 `agent/memory/`。持久配置保留规范 ID。ID、主题名及别名须无歧义，父链须有效且无环。同一父级的 slug 唯一，不使用 Windows 保留名。兼容键 theme_slug 仍按双下划线连接，不能直接作为新目录路径。

从项目根执行：

```text
python .agents/skills/research-common/scripts/research_task.py themes --workspace .
python .agents/skills/research-common/scripts/research_task.py add-theme --workspace . --id agent-memory-lifecycle --slug lifecycle --name 生命周期 --parent agent-memory --alias 记忆生命周期
```

首次在没有注册表的新工作区使用时可运行 init-themes --workspace .，建立 general 条目。注册工具保留条目数据，以 JSON 兼容的 YAML 写回。读取普通 YAML 需要 PyYAML。主题登记可独立交付，登记结果用 `themes --workspace .` 核对。Git 跟踪与提交按本轮实际授权处理。

新报告只能引用已注册主题。旧报告的未登记主题可兼容读取，不能将其静默映射为另一个主题；需要统一时先登记、核对范围和引用。修改 name 只影响展示；修改 slug 或 parent 会影响完整目录名，需要明确迁移范围、修订报告路径并更新引用，不能只改注册表后宣称目录已同步。

分析洞察使用同一词表。例如 agent → memory → architecture 对应 `analysis-reports/agent/memory/architecture/`。修订旧报告时保留原路径及报告身份。
