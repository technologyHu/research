# 调研报告

本目录保存对象调研，由 [research](../.agents/skills/research/SKILL.md) 作为入口。

- 报告：`<主题路径>/<对象 ID>[__<专题>]__YYYYMMDD-HHmmss/report.md`。在 [YAML 文档头](../.agents/skills/research-common/references/markdown-metadata.md) 记录调研视角、工作分类和关联主题。
- [themes.yaml](../themes.yaml) 的父子关系对应逐层展开的路径，如 `harness/architecture/`。同一主题可包含多个对象的成果。
- 工具将对象 ID 与专题组合为报告名。如 `harness/architecture/codex__overall-architecture__20261124-202557/report.md`。对象与专题相同时只写一次，旧名称保持原样。
- survey 论文归 paper，target 使用 `survey-<专题标识>`；其他命名要求沿用[交付规范](../.agents/skills/research-common/references/delivery-policy.md)。
- 对象调研计划和报告只归入叶子主题。每个叶子主题按需维护一份 `plan.md`。父主题通过自动生成的 README 浏览子主题与汇总成果，例如 [Harness](harness/README.md)。
- 时间后缀为北京时间，用 `__` 与专题连接，日期与时间之间用 `-`；创建时自动生成，修订后通过 stamp-report 更新目录与引用，旧日期分隔符保持原样。报告 ID 和原创建时间保持稳定。

本目录报告产出后，提交单独使用 [提交调研报告](../.agents/skills/research-commit/SKILL.md)，也可直接提交已有成果。基于已有成果形成的主题或问题分析，使用独立的[分析洞察入口](../.agents/skills/research-analysis/SKILL.md)，成果保存到 [analysis-reports](../analysis-reports/README.md)。两类报告使用同一提交技能，生成报告不自动提交。

按[研究对象](../docs/indexes/objects.md)或[调研视角](../docs/indexes/perspectives.md)查找跨主题成果。
