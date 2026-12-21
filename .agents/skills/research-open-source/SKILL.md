---
name: research-open-source
description: 对开源库、框架、中间件、算法库、应用或工具开展架构与源码调研，分析核心流程、扩展机制、工程质量和适用场景。一般功能开发或修复不属于该技能。
---

# 开源项目调研规范

## 与公共流程的关系

本技能提供对象类型规范，不另建一套保存、搜索或清理流程。

- 接收已明确的对象与问题，将本类型维度用于当前 fields；需要执行和成稿时可分别使用 [research-deep](../research-deep/SKILL.md) 与 [research-report](../research-report/SKILL.md)，不回调顶层入口。
- 用户直接调用本技能时，按 [共用计划规则](../research-common/references/theme-planning.md) 明确问题与范围，固定类型为 `open-source`，再按需使用执行与成稿子技能；不重复进行类型路由，也不回调顶层入口。
- 单对象和对比均适用。用户仅要某个维度或计划时，按该范围裁剪。

## 类型重点

固定版本或提交，沿关键入口、调用链、数据结构与错误路径阅读源码。按 [项目类型裁剪](references/project-types.md) 选择分析视角。下载、构建、执行测试与源码阅读是不同证据层级，不因仓库有测试文件就声称测试已通过。

完整项目调研按 [内容展开要求](references/report-template.md#内容展开要求) 串起整体架构、关键实现、代表用例与技术评价。框架自身和所承载的应用分别解释，初始化、运行、事件回传与状态恢复按实际路径区分。关键机制要说明数据结构、代码行为及设计取舍，目录清单、README 摘要或接口枚举不能代替实现分析。局部源码问题保持本轮范围。

源码分析由 research-deep 按 [源码理解接入](../research-common/references/code-understanding.md) 调用 code-understanding；本类型只规定分析维度，不另设选仓、后端或回写步骤。

## 按阶段读取

- 选择／排序项目，或分析其权威性、影响力与维护／资金背景时，读取 [类型评估与背景标准](references/selection-criteria.md)，使用开源项目定义及“计划中的背景字段”，区分项目与其关联公司。
- 规划问题和组织报告时读取 [报告模板](references/report-template.md)，根据主题与深度裁剪，保留研究目标所需内容。
- 搜集证据与交付前读取 [检查清单](references/checklist.md)。
- 来源、事实与推断遵循 [证据规范](../research-common/references/evidence-policy.md)，保存与清理遵循 [交付规范](../research-common/references/delivery-policy.md)。
