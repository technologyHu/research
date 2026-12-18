# 主题、调研视角与 Markdown 元数据

## 选择归属

对象调研的主主题必须是叶子主题，分析的主主题可以有子主题。只存一份报告。根据主要研究目标选一个已注册的主主题 `theme`，用 `related_themes` 记录其他相关主题的 ID。父主题由注册表推导。专题 `target` 用于命名目录，研究对象在 `items` 里记录。例如 Harness / 架构设计主题下的 Codex 整体架构可用 `overall-architecture`，PTC 主题下研究 Codex 的实现可用 `ptc-implementation`，工具结合对象 ID 自动生成 `codex__ptc-implementation__<时间>`。

计划以研究对象为行，分别记录计划调研视角和工作分类。多选用顿号分隔。已有计划的「类型／对象」列可以继续读取。分类由本主题计划解释，只选对象的主要贡献，名称在主题内保持一致。

### 工作分类的继承与校验

在主主题的 `plan.md` 中用一张表定义分类。名称在本主题内唯一，判断依据不能为空。名称中不使用顿号或中英文逗号。不同主题可以有同名分类，关联主题不提供可用分类。

| 工作分类 | 判断依据 |
| --- | --- |
| 事件与轮次调度 | 追踪请求、模型响应和工具事件如何驱动一轮执行。 |
| 状态与恢复 | 追踪会话如何保存并从中断处继续。 |

「对象与任务」或「调研任务」表中，同一工作只登记一次。例如 `T001` 的对象 ID 为 `codex`，工作分类为「事件与轮次调度、状态与恢复」。创建任务时按对象 ID 匹配。同一对象有多项不同分类的任务时，用 `--plan-task T001` 指定行，或重复传入 `--category` 明确选择。比较任务默认合并各对象的分类并去重。

报告的 YAML 文档头使用列表，例如 `categories: [事件与轮次调度, 状态与恢复]`。续查默认保留报告已有分类，显式指定任务编号则重新取计划行，显式分类优先级最高。计划记录预期归属，报告只填实际覆盖的分类。修订已有执行记录后重新同步报告并验证。未分类时列表为空。没有定义表时不能为新版对象报告写入自定义分类。旧版报告仍按原格式读取。

创建前在 [对象索引](../../../../docs/indexes/objects.md)、已有计划和报告中核对对象 ID。正式单对象任务用 --item 明确给出已有或新建的英文 ID 和名称，避免将通用占位 ID 当作真实对象。跨主题复用同一 ID，名称相同但身份不明时核对原始来源。分类只解释主主题中的主要贡献。父主题通过自动生成的 README 汇总子主题，不维护对象调研计划。

## 从计划到执行

| 视角 | 需要回答的内容 |
| --- | --- |
| [paper](../../research-paper/SKILL.md) | 研究问题、方法、实验与局限 |
| [open-source](../../research-open-source/SKILL.md) | 固定版本的源码、关键路径与实现约束 |
| [product](../../research-product/SKILL.md) | 用户流程、功能边界和产品表现 |
| [benchmark](../../research-benchmark/SKILL.md) | 任务、评分协议、对照和可比性 |

同一对象可组合多个视角。分别列出问题与验收依据，复用相同证据，按研究问题合写正文。例如精读 I-PTC 时可同时分析实现和 PTC-Bench。仅在论文里看到一个仓库链接，不足以认领源码视角。

从项目根创建多视角任务的示例（仅在获准执行时使用）：

```text
python .agents/skills/research-common/scripts/research_task.py create --workspace . --topic "I-PTC 的持久状态与评测" --theme harness-ptc --target i-ptc --item i-ptc=I-PTC --perspective paper --perspective open-source --perspective benchmark --category "PTC 方法优化" --category Benchmark --field mechanism=跨轮次保留什么状态 --field implementation=状态如何隔离 --field scoring=如何判定故障恢复
```

`--perspective`、`--category` 和 `--related-theme` 均可重复。第一个视角为旧任务接口兼容所用的主类型，沿用 `--type paper` 相当于只选择 paper。分析使用 `--type analysis`。多个独立对象有不同主类型时分别维护任务。同一对象的多个视角不新增 item。full 任务的字段可用 `applies_to` 限定视角，有交集才适用。多视角变化需重新核对证据指纹。

计划记录预期覆盖范围，执行配置只填实际开展的视角。成稿前逐项核对。整项未覆盖时，收窄本次任务的视角并重新校验受影响证据，将未做的范围留在计划里。已取证但仍有缺口时按实际范围标记部分完成。

## 文档头

所有新文档使用 YAML Front Matter，首行为 `---`，结束行后写 Markdown 标题。计划的 `kind` 为 `research-plan` 或 `analysis-plan`，见[计划模板](theme-plan-template.md)。调研报告和分析报告分别使用以下文档类型。

```yaml
kind: research
```

```yaml
kind: analysis
```

两者的状态词表分别沿用计划、报告规范。

- 报告由 `report-note` 预览、`sync-report-note` 写入。标题取正文一级标题。修订用 `stamp-report`，保留 `report_id` 和 `created_at`，同步北京时间与引用，保留 created_by 并更新 updated_by。格式迁移不重设调研时间。
- 计划文档头记录 `kind`、`title`、`theme`、`status`、`created_at`、`updated_at`、`created_by` 和 `updated_by`；不使用 `schema_version`、`revision` 或 `archived_at`，不设置归档状态。`created_by` 与 `updated_by` 各含 `github`（GitHub 登录名，不含 `@`）和 `email`（邮箱）。创建时两者相同，后续保留创建者，仅更新上一次更新者及更新日期。GitHub 账户沿用用户明确指定或已确认的账户，必要时按[调研人署名](task-management.md#调研人署名)核对；邮箱使用用户指定或当前 Git 配置中的地址。历史创建者依已有记录或 Git 作者信息核实，未知子字段用 `null`，不将本次更新者倒填为历史创建者。
- 报告文档头记录 `kind`、`title`、`theme`、`status`、`created_at`、`updated_at`、`created_by`、`updated_by`，另记录 `report_id`、`target`、`related_themes`、`items`、`categories` 和实际 `perspectives`。不使用 `schema_version`、`revision` 或 `researcher`。创建者与上一次更新者均按上述 `github`／`email` 结构填写；创建时相同，后续保留创建者，只更新本次修改者。未知身份子字段记 `null`，不猜测邮箱。工作分类和关联主题均可为空。报告时间使用带时区的 ISO 8601 格式，按北京时间记录；状态为 `complete`、`partial` 或 `blocked`。
- 报告的 `items` 仅记录对象身份，每项只保留 `id` 和 `name`，列表不能为空，ID 在同篇报告中唯一。同一对象跨报告沿用稳定 ID；同一对象采用多个视角仍只登记一项。`type`、`version` 和 `completion` 保留在任务配置、证据结果或本次执行上下文中，不写入报告 `items`；正文继续交代影响结论的采用版本与对象级缺口。
- 分析报告的 `perspectives` 为空。采用仓库报告时，工具从已核实的本地来源提取可用的稳定 ID 到 `source_reports`，同时保留本地引用路径，正文用相对链接。普通外部网址在正文引用。
- 保留必要的任务标识、局部修订范围、未决问题、冲突、来源沿用记录和额外交付说明。文档头的 `research_digest` 用于检测证据变化，完整执行记录与校验回执放在任务目录。正文说明对结论有实质影响的版本或缺口。
- 旧版带 schema_version／revision／researcher 的文档头、旧类型目录、同名 JSON 及旧内嵌摘要可继续读取；report-note、sync-report-note、apply-update 和 stamp-report 一律生成新文档头，不因旧任务缺少 report_format 而回退到旧字段或旧 JSON 写法。续查旧同名 JSON 时，核对报告 ID 和创建时间后，将原文件完整保存在本任务 scratch/legacy-metadata/，主报告改用新文档头；两套元数据同时存在、身份冲突或稳定身份不足时停止，不覆盖或猜测历史信息。已有报告用原路径恢复，避免把两套元数据同时写入同一交付。迁移须保留原 ID、正文、附件、来源、时间和可恢复的任务记录，核对引用及校验结果。
