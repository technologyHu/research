---
name: research
description: 统筹论文、开源项目、产品和评测的对象调研与计划。先复用已有成果，再执行新调研、续查、增补或同类型比较，交付调研报告和实际缺口；单个事实查询直接回答。
---

# Research：调研报告入口

先确定主主题和专题，再按实际目标组合[调研视角](../research-common/references/markdown-metadata.md)。一个对象的论文、实现和评测可共用一次取证与一篇报告。工作分类只在本主题计划中定义。每个任务按对象 ID 和任务编号匹配一行，多选分类用顿号分隔，成稿时核对实际归属。

负责 `paper`、`open-source`、`product`、`benchmark` 的对象调研，正式报告保存到 `research-reports/<主题路径>/<对象 ID>[__<专题>]__<时间>/report.md`。OpenJiuwen Harness 是组织归属，不限定研究对象。

独立完成已明确范围的对象调研与报告交付。公共规则按需读取 [research-common](../research-common/SKILL.md)，范围外的工作保留为待办，不调用其他顶层入口。

## 确定任务与复用成果

用户要求“参考某篇报告调研另一个对象”时，默认借鉴参考报告的问题、证据深度和呈现方式，按本次对象的资料重新取证。只有任务明确要求比较时，才把参考对象纳入对照并撰写异同。

用户只要求登记主题或子主题时，按 [主题注册表](../research-common/references/theme-registry.md) 更新 `themes.yaml`，校验后即可交付。需要调研或维护计划时，再核对 [计划纳入条件](../research-common/references/theme-planning.md#计划纳入条件)。只有主题名称或宽泛方向时，先明确具体目标或要维护的已有报告，暂不写计划或任务条目。

对象调研先从注册表选取叶子主题。用户指定父主题时，按研究问题定位合适的叶子主题，跨方向任务分别写入对应计划。仅需浏览或汇总进展时读取父主题 README，不在父主题创建调研计划或报告。细分主题的迁移规则见[计划纳入条件](../research-common/references/theme-planning.md#计划纳入条件)。

先读取项目根的 themes.yaml，按 [主题注册表](../research-common/references/theme-registry.md) 复用规范主题 ID；新主题先登记。主题逐层建目录。先查对象索引和已有成果，跨主题复用对象 ID。具体路径与北京时间戳由工具按注册表生成。target 表示本篇报告的研究专题，多个片段用双下划线分隔，片段内单词用单连字符连接，如 codex__context-engineering__context-compaction；片段数量不固定，旧单连字符和双连字符名称原样维护。items 中的 codex 仍表示研究对象，两者不必相同。完整规则见 [交付规范](../research-common/references/delivery-policy.md#目录命名)。

1. 提取目标、实际对象、深度、版本／时间范围和交付范围。按 [类型与成果复用](../research-common/references/routing.md) 选择对象类型；仅需源码解释时使用代码理解入口。已有信息可推定时直接推进，只澄清会改变方向或位置的关键缺口。
   用户未限定局部问题的单篇论文调研，按 [论文报告模板](../research-paper/references/report-template.md) 规划问题、方法详解、研究增量、案例、实验综合及适用的代码映射；计划验收中的专题重点叠加于这些内容，不自动替代整篇分析。明确的 brief、局部问题和续查保持已授权范围，记录裁剪理由。full 是证据记录方式，不代表已经达到内容深度要求。
   其他类型同样先按类型模板确定内容深度：开源项目串起架构、关键实现和代表用例；产品串起任务、机制、结果证据和价值判断；评测串起能力、任务、执行、判分和成绩解释。适用时按 [同类型比较](../research-common/references/routing.md#同类型比较的内容要求) 统一目标、条件和比较维度，再解释差异与取舍，避免只汇总字段或榜单。
2. 按 [已有成果核对](../research-common/references/routing.md#已有成果核对与复用) 查找用户指定及相关主题的计划、报告与仍在的任务，逐问题判断可复用内容、失效部分和实际缺口。用户提供本地文件或目录时，按 [本地参考资料](../research-common/references/routing.md#用户指定的本地参考资料) 确定覆盖范围。先记录用户指定的网页，创建或恢复执行任务后再获取。跨类型对象分别采用已有成果，只补查缺口。
3. 符合纳入条件的正式对象调研（含单对象、brief 和已有报告补查）先按 [创建前核对归档路径](../research-common/references/theme-planning.md#创建前核对归档路径) 确定主题、类型、计划位置和预期报告目录，在开始说明中交代这两处路径，然后创建或复用计划。缺少计划时使用 [共用计划模板](../research-common/references/theme-plan-template.md)，按领域梳理或同类选型选择任务表，再按进度补列，补建时区分既有成果与本次工作。只要求计划时保存后结束，只查询事实或讨论待优化清单时不创建。
   新建或整体优化计划时，交付前从实际主表逐项核对分类、比较字段和共用标签。按[分类与标签说明](../research-common/references/theme-planning.md#范围分类与标签的说明)检查首次阅读计划的人能否判断对象为何归入该类、每个标签看什么，以及易混标签如何区分。
4. 需要执行或修订报告时，按 [任务管理](../research-common/references/task-management.md) 创建／恢复任务，位置遵循 [交付规范](../research-common/references/delivery-policy.md)。单对象 brief 可用 light，其余按复杂度用 full。结论更新先按 [局部更新](../research-common/references/report-updates.md) 登记实际范围，保留未复核部分；一般文字更正直接编辑。追加对象或问题使用下列公共能力，不把跨类型对象塞入同一任务。
   主题计划的 [核心问题](../research-common/references/theme-planning.md#核心问题的确认) 只填用户已确认的共同研究问题。暂无确认时留空，登记任务及已授权调研仍按本轮范围推进。
5. 简要说明采用成果、补查范围和关联任务。需要执行的部分交给 [research-deep](../research-deep/SKILL.md)，按对应类型规范取证，再用 [research-report](../research-report/SKILL.md) 成稿、校验及回写计划。已有结果足以回答且未要求新报告时直接引用回答。仅要计划或证据时停在该交付点。

## 类型规范

- 论文：[research-paper](../research-paper/SKILL.md)，包括 survey；单篇 survey 目录使用 `survey-<专题标识>`。
- 开源项目：[research-open-source](../research-open-source/SKILL.md)
- 产品：[research-product](../research-product/SKILL.md)
- 评测：[research-benchmark](../research-benchmark/SKILL.md)

需要源码实现证据时按 [源码理解接入](../research-common/references/code-understanding.md) 调用统一入口；仅规划时不准备后端或建立索引。执行与回写前按 [流程交接](../research-common/references/theme-planning.md#流程接入与交接) 核对范围和依赖。

## 共用能力与边界

按本轮范围使用计划模板、任务工具、证据规则、成稿与校验能力；子技能只处理当前被请求的阶段。

- [增加对象](../research-add-items/SKILL.md)、[增加维度](../research-add-fields/SKILL.md)：增补所需对象或问题，只复核受影响部分。
- 取证时就检查 [值得纳入的图与演示类型](../research-common/references/writing-policy.md#值得纳入的图与演示类型)。在提纲中安排已有素材与需要新绘的图。新绘优先选择目标 Markdown 阅读器支持的 [内联格式](../research-common/references/writing-policy.md#图表与代码)。

本技能的交付范围为报告产出、校验与计划回写。用户另行授权的 Git 跟踪、图谱重建、提交、推送及发布按 [Git 跟踪与图谱同步](../research-common/references/delivery-policy.md#git-跟踪与图谱同步) 处理。

证据、执行与写作分别遵循 [证据规范](../research-common/references/evidence-policy.md)、[执行规范](../research-common/references/execution-policy.md) 和 [写作规范](../research-common/references/writing-policy.md)。保存与清理只以 [交付规范](../research-common/references/delivery-policy.md) 为详细来源，沿用已授权的精确清理范围。

命令从项目根执行；技能引用相对本技能目录，配置按其路径基准解析，正文链接相对当前 Markdown。持久配置不硬编码个人机器目录。
