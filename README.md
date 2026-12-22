# openJiuwen Harness 项目组内部调研报告

项目组在这里记录产品、开源项目、论文和评测的调研成果，为 openJiuwen Harness 的方案讨论和试点验证提供参考。报告说明采用的版本、证据来源和待核实的问题。分析洞察围绕具体问题综合已有报告，主题计划记录任务目标、验收条件和后续安排。

## 当前调研方向

- **Team Agent** 关注团队如何委派任务、共享上下文和接续工作，以及组织身份与权限如何影响 Agent 执行。
- **Personal Agent** 关注个人助理如何记住用户偏好、调用外部服务并持续跟进购物、预约等日常事务。

<!-- research-graph:start -->

[按研究对象浏览](docs/indexes/objects.md) · [按调研视角浏览](docs/indexes/perspectives.md)

主题导航　[Agent OS](research-reports/agent-os/README.md) · [Harness](research-reports/harness/README.md) · [Super Agent](research-reports/super-agent/README.md)

## 调研报告总览

| 主题 | 调研报告 | 贡献者 |
| --- | --- | --- |
| Agent OS | [HachimoDock 调研：从桌面 Agent 状态跟随到宠物语音控制](research-reports/agent-os/hachimodock__20261119-203934/report.md) | technologyHu |
| Agent OS | [Muse Gadget SDK 调研](research-reports/agent-os/muse-gadget-sdk__20261118-155515/report.md) | technologyHu |
| Harness / 架构设计 | [Codex 整体架构：客户端、Agent 核心与执行环境](research-reports/harness/architecture/codex__20261217-151640/report.md) | technologyHu |
| Harness / 事件驱动 | [Codex 的事件驱动机制](research-reports/harness/event-driven/codex__20261118-172802/report.md) | technologyHu |
| Harness / PTC | [The Bitter Lesson of Tool Calling：14 个模型上的 JSON 与 PTC 对照重研](research-reports/harness/ptc/bitter-lesson-of-tool-calling__20261222-170021/report.md) | — |
| Harness / PTC | [Compiling Agent Traces into Typed Workflows：三类节点编译、开销与回本分析](research-reports/harness/ptc/compiling-agent-traces__20261222-165751/report.md) | — |
| Harness / PTC | [Deploying Programmatic Tool Calling：三层 AST 校验与大规模生产部署](research-reports/harness/ptc/deploying-ptc__20261222-165449/report.md) | — |
| Harness / PTC | [Is Bash All You Need?：五种企业工具接口与权限边界对照](research-reports/harness/ptc/is-bash-all-you-need__20261222-164939/report.md) | — |
| Harness / PTC | [Beyond Plain MCP：大型工具目录下免训练 Code Mode 与返回结构提示分析](research-reports/harness/ptc/beyond-plain-mcp__20261222-105902/report.md) | — |
| Harness / PTC | [Six Pitfalls in Measuring the Cost of Coding Agents：六类成本计量偏差与成本结论反转分析](research-reports/harness/ptc/six-pitfalls__20261222-103326/report.md) | — |
| Harness / PTC | [FlashScript：将重复 Agent 工作流编译为可复用神经符号程序](research-reports/harness/ptc/flashscript__20261222-013909/report.md) | technologyHu |
| Harness / PTC | [I-PTC：有状态程序化工具调用、实现链路与 PTC-Bench](research-reports/harness/ptc/i-ptc__20261218-165946/report.md) | technologyHu |
| Super Agent / Personal Agent | [Meta Muse 产品调研｜个人目标、周期购物与授权履约](research-reports/super-agent/personal-agent/meta-muse__20261217-193757/report.md) | technologyHu |
| Super Agent / Team Agent | [Claude Tag 产品调研：共享任务、组织身份与长期协作](research-reports/super-agent/team-agent/claude-tag__20261109-154839/report.md) | technologyHu |

### 调研报告排名

| 排名 | 贡献者 | 报告数 |
| --- | --- | --- |
| 1 | technologyHu | 8 |

## 分析洞察报告总览

暂无分析洞察报告。

### 分析洞察报告排名

暂无已署名的分析洞察报告。

## 调研与分析计划总览

| 主题计划 | 类别 | 状态 |
| --- | --- | --- |
| [Agent OS](research-reports/agent-os/plan.md) | 调研 | 进行中 |
| [Harness / 架构设计](research-reports/harness/architecture/plan.md) | 调研 | 进行中 |
| [Harness / 事件驱动](research-reports/harness/event-driven/plan.md) | 调研 | 进行中 |
| [Harness / PTC](research-reports/harness/ptc/plan.md) | 调研 | 进行中 |
| [Super Agent / Benchmark](research-reports/super-agent/benchmark/plan.md) | 调研 | 进行中 |
| [Super Agent / Personal Agent](research-reports/super-agent/personal-agent/plan.md) | 调研 | 进行中 |
| [Super Agent / Team Agent](research-reports/super-agent/team-agent/plan.md) | 调研 | 进行中 |

## 调研图谱

按主题、调研视角和工作分类筛选已有报告，查看任务依赖和关联资料。

[![调研图谱动态预览](docs/research-graph/preview.gif)](https://technologyhu.github.io/research/)

[在线图谱](https://technologyhu.github.io/research/) · [本地图谱](docs/research-graph/index.html) · [图谱维护指南](docs/research-graph-guide.md)

<!-- research-graph:end -->

## 如何贡献

1. 先查看[调研与分析计划总览](#调研与分析计划总览)，确认相关任务、已有成果和待查问题。新增主题时在[主题注册表](themes.yaml)登记。
2. 调研具体对象或续查已有报告，使用 [research](.agents/skills/research/SKILL.md)。围绕一个问题综合已有调研成果，使用 [research-analysis](.agents/skills/research-analysis/SKILL.md)。
3. 交付报告时写明调研人、采用版本、关键证据和待确认事项，并将报告链接、验收结果和后续待查事项回写到主题计划。

操作示例和提交检查见[仓库贡献指南](docs/repository-guide.md)与[项目约定](AGENTS.md)。
