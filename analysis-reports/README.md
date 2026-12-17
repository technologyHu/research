# 分析洞察报告

本目录保存基于已有调研成果、围绕主题或问题形成的分析／洞察报告，由 [research-analysis](../.agents/skills/research-analysis/SKILL.md) 独立处理。

- 报告：`<主题路径>/<专题>__YYYYMMDD-HHmmss/report.md`，[YAML 文档头](../.agents/skills/research-common/references/markdown-metadata.md) 使用 `kind: analysis`，通过 `source_reports` 关联有稳定 ID 的来源报告。
- 主题层级由 [themes.yaml](../themes.yaml) 推导。例如 `agent/memory/architecture/mechanisms__tradeoffs__YYYYMMDD-HHmmss/report.md`。
- 可选专题 target 的片段间用 `__` 分隔，片段内用 `-` 连接单词，片段数量不固定；旧单连字符及双连字符名称原样维护，修订不自动改变原主题拼接格式。
- 分析计划和分析洞察可放在任意已登记主题，包括跨子主题综合研究的父主题。当前计划保存在 `<主题路径>/plan.md`。已有旧版计划原地复用，每个主题只维护一份。
- 时间后缀采用北京时间，用 `__` 与前面的名称连接，日期与时间之间用 `-`；真实修订后通过 stamp-report 更新目录和引用，保留最初创建时间及旧名称的日期分隔符。
- 输入报告作为来源引用，通常位于 [research-reports](../research-reports/README.md)；保留实际版本、散列和适用边界，不复制基础报告。

本目录报告产出后，用户可独立选择 [research-commit](../.agents/skills/research-commit/SKILL.md) 提交已有分析报告，无需重新分析。目录命名、附件和清理遵循共用的[交付规范](../.agents/skills/research-common/references/delivery-policy.md)。基础事实有缺口时，可按已授权范围使用对象证据子技能取得必要资料，再继续当前分析。
