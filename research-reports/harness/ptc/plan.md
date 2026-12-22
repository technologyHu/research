---
kind: research-plan
theme: harness-ptc
title: Harness / PTC 调研计划
status: active
created_at: "2026-12-16"
updated_at: "2026-12-22"
created_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
updated_by:
  github: null
  email: yangzequ1@huawei.com
changes:
  - "2026-12-22 T006（The Bitter Lesson of Tool Calling）重新调研阶段交付（partial），复算表 2–6 并记录 6 项审计异常；entry ID 清单、随机种子、合成语料与评测 harness 仍未公开。"
  - "2026-12-22 T005（Compiling Agent Traces into Typed Workflows）完整交付（complete），核对 arXiv:2611.36322 v1 及 GitHub v1.0.0（pricing.py/audit.txt/plans/p1.json），分族核算含/不含轨迹回本次数（31–50 次）与零模型调用样本对均值/中位数的影响。"
  - "2026-12-22 T003（Deploying Programmatic Tool Calling）阶段交付（partial），核对 EMNLP 2026 Industry Track PDF 与 ACL 页面，拆解三层 AST 覆盖/遗漏边界、19 Agent 加权 −77.2% vs 等权 −9.4% 及 66% 单 Agent 流量偏斜；无公开代码与正确率指标。"
  - "2026-12-22 T007（Is Bash All You Need?）阶段交付（partial），核对 arXiv:2609.11999 v1 全文及表 1–12 并复算差值与 cache-read 占比；无公开代码仓库与数值化执行预算。"
  - "2026-12-22 按用户要求删除 T006 调研报告目录，任务状态恢复为 planned，移除成果索引引用并同步重建图谱。"
  - "2026-12-22 T002（Beyond Plain MCP）免训练范围交付（complete），严格排除微调路由器结果，核验 confirmatory-freeze-v1 协议与三层样本范围。"
  - "2026-12-22 T008（Six Pitfalls in Measuring the Cost of Coding Agents）交付（complete），已精读全文并远程核验公开仓库 v1.0 的 MANIFEST 与三份分析 JSON；全部 P0 论文初轮调研完毕。"
  - "2026-12-22 完成 T004 临时任务目录清理，删除25个文件、1,542,484字节；正式报告、图片和计划保留。"
  - "2026-12-22 按用户规范统一 T004 图示：按正文顺序编号图 1–3，逐图补名称、描述与图源括号说明。"
  - "2026-12-22 修正 T004 配图与版本表述：Figure 1 裁去原图注并移到方法节，补自绘编译/运行流程图，删除不必要的历史版本比较文字。"
  - "2026-12-21 完成 T004 FlashScript 调研并交付报告；论文未报告编译/人工成本，无公开代码和补充材料，保留跨模板泛化与成本缺口。"
  - "2026-12-21 按用户要求将 T001 任务状态标记为完成（done），保留历史 v1.0 缺口记录；报告本身仍为 partial。"
  - "2026-12-21 T006（The Bitter Lesson of Tool Calling）阶段交付（partial），已完成全文精读、表 2–6 复算与方法/一致性审计；保留样本 ID 清单与评测 harness 未公开缺口。"
  - "2026-12-21 补充 T001 正式成果关联，用于知识星图与索引同步，研究状态和缺口不变。"
  - "2026-12-21 审批模式生效后完成 I-PTC 两个临时任务目录清理，删除356文件；正式成果保留并通过文件与链接检查。"
  - "2026-12-21 用户授权清理 I-PTC 临时资料；两任务通过清理检查，但删除命令被工具策略拒绝，尚有残留。正式报告与 partial 缺口保留。"
  - "2026-12-18 T001 重新调研，补全方法、源码链路、三个运行案例与实验综合；Qwen分数差异已解释，历史v1.0差异仍待补。"
  - "2026-12-18 T001 交付部分报告；方法、基准和当前实现已核对，保留历史版本差异与论文分数冲突。"
  - "2026-12-17 r4 统一工作分类定义与任务标注，支持一项工作归入多类。"
---

# Harness / PTC 调研计划

## 研究范围与分类

程序化工具调用（Programmatic Tool Calling，PTC）让模型编写程序，由执行环境调用工具、处理数据，再把需要模型判断的结果送回上下文。本计划从 Agent Harness 的角度，考察如何组织这些调用、如何保留和复用执行结果，以及这些设计在什么条件下能提高任务通过率或降低成本。

本轮收录 **2026 年的 8 篇论文**，只研究无需额外训练或微调模型的方案。Beyond Plain MCP 只取免训练的 Code Mode 对照。FlashScript 和 Compiling Agent Traces 作为跨任务程序复用的延伸工作，单独核算编译开销和重复执行收益。

每篇论文只登记一次，按主要贡献多选工作分类。8 篇论文共对应 11 项主要贡献。下表中的篇数可重叠。

| 工作分类 | 篇数 | 判断依据 |
| --- | ---: | --- |
| PTC 方法优化 | 5 | 改变工具接口、状态管理、程序校验或复用方式，能说明执行过程发生了什么变化。 |
| 效果分析 | 4 | 以比较调用方式、解释结果差异或检验成本估算为主要目标。只为验证自有方法做实验的论文不另加此标签。 |
| 工程实践 | 1 | 记录实际部署、运行规模和上线前后的变化，能说明生产条件与约束。 |
| Benchmark | 1 | 提出可供不同调用方式共用的评测任务、环境和判分规则。使用现成基准做对照的工作归入效果分析。 |

## 核心问题

| ID | 主题共同研究问题 | 范围与判断标准 | 关联任务 | 当前回答与缺口 |
| --- | --- | --- | --- | --- |

## 对象与任务

8 项任务均以论文（`paper`）为调研对象。PTC-Bench 随 I-PTC 一并验收。任务编号沿用论文清单的顺序，表格按建议调研顺序排列。各项均可独立开展，无前置任务。

先查 **P0** 的方法、基准和成本计量，确定如何比较不同调用方式。再查 **P1** 的工具接口、部署数据和替代方案，核对结论的适用边界。最后查 **P2** 的重复任务，判断在什么条件下值得编译和复用程序。

截至 2026-12-16，初评依据为各行所链接的论文和作者公开材料。各篇的独立复现与外部采用情况均待核实。优先级只表示调研顺序。

| ID | 优先级 | 研究对象（研究工作） | 计划调研视角 | 工作分类 | 选取依据与调研目标 | 交付与验收 | 缺口与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T001 | P0 | [I-PTC](https://arxiv.org/abs/2611.01446) | paper、open-source、benchmark | PTC 方法优化、Benchmark | 同一基准覆盖传统调用、无状态 PTC 和有状态 I-PTC，适合分辨不同机制的作用。 | 分解持久状态、按需查看接口和文档修正的贡献。对 PTC-Bench 的单轮、多轮、错误恢复三类任务各举一例，说明判分、第二轮调用量和故障恢复指标。 | 已重构[有状态程序化工具调用与 PTC-Bench 报告](i-ptc__20261218-165946/report.md)，覆盖方法过程、固定commit源码映射、三个官方任务的手写运行案例、主表/子集/全组合消融/外部基准/成本分析。Qwen 71.8%（完整）与77.8%（Raw）是配置差异，纠正旧报告冲突判断。剩余缺口：取得论文历史v1.0快照、逐任务答案/验证器/Token修订与原始运行配置；当前单次上传且无tag/release，不能严格还原原论文。 | done | i-ptc |
| T006 | P0 | [The Bitter Lesson of Tool Calling](https://arxiv.org/abs/2608.06370) | paper | 效果分析 | 14 个模型的对照可用于判断不同模型、不同调用结构下的收益是否一致。 | 分列 JSON 调用与 PTC 的总体和分项表现，说明串联、并行及上下文干扰实验各自的样本来源，并列出 PTC 落后的情形。 | 已重新交付[The Bitter Lesson of Tool Calling 重研报告](bitter-lesson-of-tool-calling__20261222-170021/report.md)（`partial`），复算表 2–6 并列出 6 项一致性审计异常（宏均值 76.96% < 78.64%、表 6 配对行重复、时间线矛盾、缺链长 ≥12 明细、工具名不一致、Flood 绝对值 8/14 仍是 JSON 更高）。剩余缺口：309 条抽样与完整 entry ID 清单、随机种子、并行合成语料及评测 harness 均未公开，区分论文报告结果与可核验实现。 | partial | bitter-lesson-of-tool-calling |
| T008 | P0 | [Six Pitfalls in Measuring the Cost of Coding Agents](https://arxiv.org/abs/2612.15434) | paper | 效果分析 | 同时考察缓存计费和成功率，可识别节省 Token 却增加实际成本的情形。 | 列出六类计量偏差及控制办法。用同一组公开数据对照每次任务成本与每个成功任务成本，注明缓存、定价及失败任务的处理方式。 | 已交付[六类成本计量偏差与反转分析报告](six-pitfalls__20261222-103326/report.md)（`complete`），核对 `Max6617/agent-cost-pitfalls@v1.0` 的 `MANIFEST.json`、`quality-guard`、`anthropic-cost-bracket` 与 `rerun-compare` JSON，完整列出六类偏差及表 10 对策、每任务 vs 每成功任务美元对照和五条反转链路。剩余边界：62-run pilot/表 4 原始日志不在校验和清单内，2026-10-02 早期 7 模型面板已损毁，未本地运行 Node 校验脚本或重跑模型。 | done | six-pitfalls |
| T002 | P1 | [Beyond Plain MCP](https://arxiv.org/abs/2611.19123) | paper | PTC 方法优化、效果分析 | 在大型工具目录下，可单独考察 Code Mode 及返回结构提示对工具使用的影响。 | 仅比较原生 MCP 与无路由器的 Code Mode，按模型和工具规模记录任务得分、Token 与延迟。标明返回结构提示实验的样本范围。 | 已交付[免训练 Code Mode 与返回结构提示报告](beyond-plain-mcp__20261222-105902/report.md)（`complete`），严格排除微调路由器与 `B`/`D`/`D-oracle`，完整区分预注册测试（119 实例、21 家族）、Ext-1（同 119 实例）与探索性开发集（118–119 cells、39 任务延迟、10 任务规模臂）。剩余边界：全为合成即时工具、无缓存感知实付账单、未本地运行模型或复算 traces。 | done | beyond-plain-mcp |
| T003 | P1 | [Deploying Programmatic Tool Calling for Large-Scale Agentic Systems](https://aclanthology.org/2026.emnlp-industry.78/) | paper | PTC 方法优化、工程实践 | 生产部署同时提供程序校验机制和上线前后数据，能检验实验室结论的适用范围。 | 逐层说明三层抽象语法树（AST）校验能发现和遗漏的错误。核对 19 个 Agent 的配对统计，区分回答率、正确率和脚本执行成功率。 | 已交付[Deploying PTC 调研报告](deploying-ptc__20261222-165449/report.md)（`partial`），核对三层 AST 覆盖/遗漏边界、回答率/正确率/执行成功率区分与 26,528 次调用流量偏斜（单一 Agent 占 66%，致加权 −77.2% vs 等权 −9.4%/中位 −15.4%）。剩余缺口：AWS 闭源系统无代码/AST 规则/每 Agent 明细，全文无正确率与实付账单，且捆绑 TOON、缓存与残余 ReAct 回退。 | partial | deploying-ptc |
| T007 | P1 | [Is Bash All You Need?](https://arxiv.org/abs/2609.11999) | paper | 效果分析 | 把 PTC 与通用 Shell 放在同一企业任务中比较，可检验可用操作范围对结果的影响。 | 按两个基准、模型和五种接口列出任务得分与消耗，说明固定工具目录和通用执行权限对结论的限制。 | 已交付[Is Bash All You Need? 报告](is-bash-all-you-need__20261222-164939/report.md)（`partial`），覆盖五接口×双基准×双模型表 1–12 与归因审计（表 12 显示 Shell 含无类型对应物的 OCR/文档脚本，cache-read 占输入 80.1%–95.4%，PTC 调用成功率最低）。剩余缺口：无公开代码仓库、完整提示词、工具 schema JSON、PTC 运行时白名单与数值化执行预算。 | partial | is-bash-all-you-need |
| T004 | P2 | [FlashScript](https://arxiv.org/abs/2610.33876) | paper | PTC 方法优化 | 关注相同流程换一批数据后的复用，补充单次任务实验无法衡量的收益。 | 追踪一条成功记录如何变成参数化程序，标明保留的模型判断。与 Skill 引导执行比较正确性、调用一致性、Token 和耗时。 | 已交付[FlashScript 调研报告](flashscript__20261222-013909/report.md)，覆盖 arXiv:2610.33876v1 方法（llm<T> 固定调用、input/computation/output 三层、caching/codifying/clubbing）、WorkBench 120 个 Analytics 任务/108 个同模板未见实例/组合任务证据与租赁周报案例。核对结论：论文未报告编译与人工修订成本或回本次数；未见实例均为同模板，无跨模板泛化；无公开代码，figshare 补充材料被 WAF 拦截，未取得生成指令。后续缺口：取得补充材料与实现，验证跨模板泛化及含编译成本的回本条件。 | done | flashscript |
| T005 | P2 | [Compiling Agent Traces into Typed Workflows](https://arxiv.org/abs/2611.36322) | paper | PTC 方法优化 | 引入有类型的工作流节点，适合分析哪些步骤可以脱离模型，以及重复多少次才能收回编译成本。 | 对照 EXECUTE、DECIDE、GENERATE 三类节点的定义和实际使用，按任务族核算收集轨迹、编译和单次运行开销，给出回本次数及假设。 | 已交付[Compiling Agent Traces 调研报告](compiling-agent-traces__20261222-165751/report.md)（`complete`），核对 `jgcarrasco/agent-trace-compiler-appworld@v1.0.0` 的 `pricing.py`、`audit.txt` 与 `plans/p1.json`（证实 heldout 0 未见指令，主包 0 个 GENERATE，Songs 10/30 零调用拉大均值 139× vs 中位 98.5×，含轨迹回本 50/41/31 次大于各族实例供给 25/24/27）。剩余边界：未下载 Zenodo 本地执行 audit，未测跨模板泛化、失败轨迹与运行时路由开销。 | done | compiling-agent-traces |

## 交付与比较规则

每项预期交付一篇报告，按研究专题直接归入本主题目录。计划调研视角列出预期覆盖范围，成稿按实际取证情况记录。报告注明论文版本、证据所在章节或表格、适用条件和未验证部分。作者实验、依据公开数据重算的结果和自行运行的实验分别记录。

- **调用次数**分别记录模型推理轮次、模型发起的工具调用次数和程序内部的 API 调用次数。多轮任务另列追问阶段的数据。
- **正确性与成本**同时记录任务判分标准、样本量和失败任务。区分原始 Token、去除重复前缀后的轨迹 Token 和实际费用。缺少计费数据时只报告可核实的用量。
- **可比性**先在同一篇论文内对照模型版本、任务集、工具权限和执行预算。跨论文条件不一致时，列明差异，避免按原始分数排名。

## 成果索引

- T001：[I-PTC：有状态程序化工具调用、实现链路与 PTC-Bench](i-ptc__20261218-165946/report.md)
- T004：[FlashScript：将重复 Agent 工作流编译为可复用神经符号程序](flashscript__20261222-013909/report.md)
- T008：[Six Pitfalls in Measuring the Cost of Coding Agents：六类成本计量偏差与成本结论反转分析](six-pitfalls__20261222-103326/report.md)
- T002：[Beyond Plain MCP：大型工具目录下免训练 Code Mode 与返回结构提示分析](beyond-plain-mcp__20261222-105902/report.md)
- T007：[Is Bash All You Need?：五种企业工具接口与权限边界对照](is-bash-all-you-need__20261222-164939/report.md)
- T003：[Deploying Programmatic Tool Calling：三层 AST 校验与大规模生产部署](deploying-ptc__20261222-165449/report.md)
- T005：[Compiling Agent Traces into Typed Workflows：三类节点编译、开销与回本分析](compiling-agent-traces__20261222-165751/report.md)
- T006：[The Bitter Lesson of Tool Calling：14 个模型上的 JSON 与 PTC 对照重研](bitter-lesson-of-tool-calling__20261222-170021/report.md)

## 执行记录

- 2026-12-18：开始 T001，run_id `20261218t035246z-247eacc5`。沿用原验收，无前置依赖，不改核心问题。

- 2026-12-18：T001 阶段交付，报告 ID `report-d6f971b43f14443cb4247d8f8d2c38e6`，修订时间 12:03:15。采用 arXiv v1 和源码 `fa4462e5ad1ea3cde2011aaf6396de5d76da4489`。对照起始 r4 和当前任务，目标、视角、验收和依赖未变，核心问题仍空。结果结构有效、报告 verify 通过，研究完整度 partial；4 项上游离线回归测试及异常后状态保留/无状态丢失变量探针通过，三个 JSONL 数量为 100/70/70；未调用真实模型或执行完整基准。静态抽查发现礼品卡贪心参考和会议结束时间未逐项验证，未全面审计所有验证器。无硬依赖或已知下游采用。临时资料保留以便补查；未暂存、提交或重建图谱。

- 2026-12-18：按优化后的技能重新开展 T001，run_id `20261218t071603z-debabc01`，整篇重构方法、代码映射、案例与实验分析，保留原报告身份和历史。

- 2026-12-18：T001 重新调研交付。保留 report_id `report-d6f971b43f14443cb4247d8f8d2c38e6` 与初始创建时间，采用 arXiv v1、源码 `fa4462e5ad1ea3cde2011aaf6396de5d76da4489`。11 项本轮问题中 10 项有实质回答，历史版本逐项修订仍未知，任务保持 partial。三个官方模拟任务的研究者手写程序均经真实执行器及当前 verifier 通过；日历追问 0 新 API，删除结束字段仍可过判分；文档生成使用固定替身，仅验证应用管线。上游 4 项计量测试通过。未运行模型端到端 240 任务，未全面审计验证器。起始与回写范围核对一致，主题核心问题仍为空，无硬依赖或已知下游采用；前次记录的Qwen冲突判断已由本条及报告§7.8更正。文件/证据校验与研究完整度分开记录。未暂存、提交或重建图谱；保留工作资料用于历史补查。

- 2026-12-21：用户明确授权清理 I-PTC 调研临时资料，保留正式报告、引用资料、图片和计划。旧任务 `20261218t035246z-247eacc5` 经 superseded 检查可清理，317 文件、12,801,328 字节；当前任务 `20261218t071603z-debabc01` 经当前回执检查可清理，39 文件、2,301,347 字节。两者均位于本报告的 `.tmp/`，未发现链接属性。原生 PowerShell 删除命令在启动前被工具策略以 `blocked by policy` 拒绝，未执行删除；两任务仍残留，不能记为清理完成。报告此前已本地提交 `9263f021`；正式报告与附件不修改，历史 v1.0 核心缺口和 T001 partial 状态保留。同步调整技能：不再仅凭 partial 或未来补查保留全部临时文件，明确已有清理授权、归档收口和策略拒绝的处理。

- 2026-12-21：追查清理拒绝原因。当前会话日志确认 `approval_policy=Never`；本地 Codex 的 Windows 命令检查将 `Remove-Item -Force` 判为危险命令，exec_policy 在 Never 模式下将其拒绝，可解释上次启动前拦截。用户规则文件仅有 allow 条目，未找到针对 I-PTC 的禁止规则。只读属性检查发现旧任务克隆中 `.git` 为隐藏目录、三个 pack 文件为只读；当前任务没有隐藏／只读／系统／链接项。正式报告、引用与图片哈希仍与有效回执一致。尚未重试删除或变更执行策略，等待可审批执行模式或用户手动处理；两任务残留及原研究缺口保持如实记录。

- 2026-12-21：用户切换审批模式并再次明确清理范围后，经执行审批完成清理。重新核对路径、链接属性及两个 cleanup-plan 的 plan_id，先删除旧任务 `20261218t035246z-247eacc5`，再删除当前任务 `20261218t071603z-debabc01`；共删除356文件、15,102,675字节，两个任务目录均已不存在。删除前后正式报告、引用资料、四张图片及计划共7个文件的哈希一致；本条仅补记清理结果。独立文件检查通过（2份Markdown、4张图片、61个链接），不宣称工作证据清理后重新完成研究一致性校验。正式成果和本计划保留，T001 partial及历史v1.0缺口不变；后续补查需按保留的版本与来源重建执行资料。本轮未提交或推送。

- 2026-12-21：开始 T006（The Bitter Lesson of Tool Calling），run_id `20261221t115733z-b16503b7`，报告 ID `report-c31af20018944a19b1c3f8e9a4290daf`，视角 `paper`，工作分类 `效果分析`。沿用原验收要求，无前置依赖，主题核心问题仍为空。

- 2026-12-21：T006 阶段交付，报告目录 `bitter-lesson-of-tool-calling__20261221-202919/`，报告 ID `report-c31af20018944a19b1c3f8e9a4290daf`，run_id `20261221t115733z-b16503b7`。采用 `arXiv:2608.06370` v1（2026-08-06）HTML/abs，未调用模型复跑。11 项字段中 9 项完成（`confirmed`/`inferred`）、2 项核心未知（`evidence-sampling`、`implementation`，因论文声称随 harness 发布的 entry ID 清单、随机种子、合成语料及代码仓库均未公开）。已完成表 2–6 算术复算、润色快照检查（`changed_protected_content: {}`）、`stamp-report` 与 `verify`（`verified: true`，`completion: partial`，`research_digest: d7526ff6117c8ff3addc92bad43c40347cf2684c8f35285f51c365869c2408f1`）。关键审计发现：14 模型主集宏均值 PTC 76.96% < JSON 78.64%；表 6 并行配对行数值完全重复；§4.1 对 GPT-5.4-mini 发布时间线自相矛盾；§1 宣称链长 ≥12 差距 18.8% 但无分链长表；Context Rot PTC +5.5pp 主要由 3 个 `\n` 失败模型反弹拉动（剔除后仅 +0.57pp，Flood 绝对值 8/14 仍是 JSON 更高）。未提交、未推送、未重建图谱；临时目录 `.tmp/20261221t115733z-b16503b7` 待确认清理。

- 2026-12-21：按用户明确要求，将 T001 任务状态由 partial 改为 done，缺口说明保留作为已知限制记录；报告自身状态仍为 partial，未修改研究成果内容。

- 2026-12-21：开始 T004，run_id `20261221t154246z-744ae170`。对照计划起始范围与验收，无前置依赖，核心问题仍为空；采用 arXiv:2610.33876v1 与 e-print 源文件。

- 2026-12-21：T004 交付。报告 ID `report-7a1b867cb0c2466cbad227923ab16046`，创建 23:42:46、修订 23:50:13。全文阅读论文 6 页与 LaTeX 源文件，提取并核对 Figure 1、Figure 2，核对 Table I/II；未运行实验或独立复现。结论：NSP 在 120 个 Analytics 任务三次运行全对且工具调用一致，输入 Token 约 321 vs 21,986/23,138，运行时间 1.5s vs 4.3/4.4s；组合任务 10 子任务 Skill 准确率约 23% 而 NSP 全对；108 个未见实例为同模板复用（NSP 100%，Skill 96%），没有跨模板泛化。编译与人工修订成本、回本分析未报告；无公开代码，figshare 补充材料访问被 WAF 拦截。结果结构有效、completion complete、verify 通过（report.md、2 张图片）；润色快照与 check 通过。计划回写 T004 done；临时资料待交付确认后按需清理；未提交或推送。

- 2026-12-22：按用户反馈修订 T004 报告。Figure 1 改为裁去论文原图注的完整图并移至 §3.1，补充图 3（自绘 Mermaid，编译与重复运行流程），删除“只有 v1、没有历史版本可比对”等不必要表述；重新 stamp-report 为修订时间 2026-12-22 01:33:13，目录更新为 `flashscript__20261222-013313`。润色快照/check 通过，任务 verify 重新通过（report.md 与 2 张原图）。

- 2026-12-22：按用户图示规范修订 T004 报告：三张图按正文出现顺序编号为图 1（论文 Figure 1）、图 2（自绘流程图）、图 3（论文 Figure 2），每图均补编号、名称、描述和括号内图源；修正 Figure 2 源文件名为 `composite.pdf`。重新 stamp-report 为 2026-12-22 01:39:09，目录更新为 `flashscript__20261222-013909`；润色快照/check 通过，任务 verify 重新通过。

- 2026-12-22：用户确认清理 FlashScript 临时任务目录 `research-reports/harness/ptc/flashscript__20261222-013909/.tmp/20261221t154246z-744ae170`。重新运行 cleanup-plan（plan_id `38dc6f0547b637ee9a8d6cf0b55095bc9207220c823e3a8c5a5be64771df86eb`），核对解析后的绝对路径与文件属性（25文件、1,542,484字节，无链接属性），用原生 PowerShell 删除并确认目录不存在。删除后正式报告 [report.md](flashscript__20261222-013909/report.md)、2张图片与计划保留，独立文件检查通过；不宣称清理后重新完成研究一致性 verify。未提交或推送。

- 2026-12-22：开始 T008（Six Pitfalls in Measuring the Cost of Coding Agents），run_id `20261222t015841z-7c687c0f`，报告 ID `report-de45df4265f54e23a273757277462a82`，视角 `paper`，工作分类 `效果分析`。沿用原验收要求，无前置依赖，主题核心问题仍为空。

- 2026-12-22：T008 完整交付，报告目录 `six-pitfalls__20261222-103326/`，报告 ID `report-de45df4265f54e23a273757277462a82`，run_id `20261222t015841z-7c687c0f`。精读 `arXiv:2612.15434` v1（2026-12-09）HTML/abs 并远程核验 `Max6617/agent-cost-pitfalls@v1.0` 的 `README.md`、`artifact/MANIFEST.json` 与三份分析 JSON；未本地运行 Node 校验脚本或重跑模型。11/11 字段完成（`confirmed`/`inferred`），通过润色检查（`changed_protected_content: {}`）、`stamp-report`、`validate_report.py`（33 链接无误）与任务 `verify`（`verified: true`，`completion: complete`，`research_digest: 6649e3bbaf78570c3713aceac7c205a4a4c84fc4458217702d651bfc6d543f18`）。核心发现：cold vs billed 翻转 3/6 模型符号；断点位置令 Haiku 总价差 3.35×；兼容端点 6,669 请求 128.14M 输入 tokens 缺拆分致成本面板报 $266.87 vs 账单 $144.33；GLM batch 1 经校正/反平衡从 −20.8% 翻至 +15.4%；Haiku 每任务 vs 每成功任务从 +53.84% 放大至 +100.66%（tasks-b +6.21% → +62.43%）；tasks-b 复现 R1 仅 0/4 通过。临时目录 `.tmp/20261222t015841z-7c687c0f` 待确认清理。

- 2026-12-22：开始 T002（Beyond Plain MCP），run_id `20261222t025132z-3da313aa`，报告 ID `report-9bea6c67b0e1413f84174d37e36ad54e`，视角 `paper`，工作分类 `PTC 方法优化、效果分析`。仅取免训练的原生 MCP 与无路由器 Code Mode 对照及返回结构提示实验，排除微调路由器结果；无前置依赖，主题核心问题仍为空。

- 2026-12-22：T002 免训练范围完整交付，报告目录 `beyond-plain-mcp__20261222-105902/`，报告 ID `report-9bea6c67b0e1413f84174d37e36ad54e`，run_id `20261222t025132z-3da313aa`。精读 `arXiv:2611.19123` v1（2026-11-14）HTML/abs 并远程核验 `abhishek085/mcp-decision-layer` 的 `main/README.md` 与 `confirmatory-freeze-v1/docs/PREREG.md`；严格排除微调路由器及 `B`/`D`/`D-oracle`。11/11 字段完成，通过润色检查（`changed_protected_content: {}`）、`stamp-report`、`validate_report.py`（26 链接无误）与任务 `verify`（`verified: true`，`completion: complete`，`research_digest: 9010219044f82c1fcb7941a401cd2168091ded51f191fdaf5ddb1d0bafa57582`）。核心发现：封存测试集 119 实例（21 家族）上 `C` 相对 `A` 降 Token 69.5%–89.9%（Qwen ΔU=+0.364、Nemotron ΔU=+0.861 显著；Gemma +0.118 不显著且存在 890s 长尾）；2,000 工具规模下 `A` 溢出归零而 `C` 保持 90% 成功率；返回结构提示是一阶变量（Ext-1 上 Gemma +22.7pp、Nemotron +39.5pp，无提示反输 `A`）。临时目录 `.tmp/20261222t025132z-3da313aa` 待确认清理。

- 2026-12-22：按用户要求删除 T006 报告目录 `research-reports/harness/ptc/bitter-lesson-of-tool-calling__20261221-202919`（1 个文件，38,489 字节，无链接属性）。T006 任务状态由 partial 恢复为 planned，移除成果索引引用；历史交付记录保留。同步重建图谱与索引。

- 2026-12-22：开始 T007（Is Bash All You Need?），run_id `20261222t083109z-62bd922a`，报告 ID `report-44fdb3a846934d12acf51dce034330d3`，视角 `paper`，工作分类 `效果分析`。沿用原验收要求，无前置依赖，主题核心问题仍为空。

- 2026-12-22：T007 阶段交付，报告目录 `is-bash-all-you-need__20261222-164939/`，报告 ID `report-44fdb3a846934d12acf51dce034330d3`，run_id `20261222t083109z-62bd922a`。核对 `arXiv:2609.11999` v1（2026-09-10）abs/html 全文及表 1–12 并复算差值与 cache-read 占比；未本地搭建双基准或复跑模型。11 项字段中 10 项完成（`confirmed`/`inferred`）、`implementation` 因无公开代码仓库、提示词正文、工具 schema JSON 及数值化执行预算记为 `unknown`。通过润色快照检查（`changed_protected_content: {}`）、`sync-report-note`、`stamp-report` 与任务 `verify`（`verified: true`，`completion: partial`，`research_digest: 8a8e38f7967e223cb659bc7ca67067e4859e03f3f2f281807e86fe50a3e62d08`）。临时目录 `.tmp/20261222t083109z-62bd922a`（13 文件，427,471 字节）待确认清理。

- 2026-12-22：开始 T003（Deploying Programmatic Tool Calling），run_id `20261222t083013z-86bae23c`，报告 ID `report-b713c0d280444371a8e3d25effc963a6`，视角 `paper`，工作分类 `PTC 方法优化、工程实践`。沿用原验收要求，无前置依赖，主题核心问题仍为空。

- 2026-12-22：T003 阶段交付，报告目录 `deploying-ptc__20261222-165449/`，报告 ID `report-b713c0d280444371a8e3d25effc963a6`，run_id `20261222t083013z-86bae23c`。完整提取并核对 EMNLP 2026 Industry Track PDF（433,690 字节，8 页）与 ACL Anthology 页面，记录题名微差（ACL 与 PDF 首页）、三层 AST 覆盖/遗漏边界、回答率/正确率/执行成功率区分及 26,528 次调用流量偏斜（单一 Agent 占 66%，致加权 −77.2% vs 等权 −9.4%）。11 项字段中 10 项完成、`implementation` 因闭源系统无代码/规则/日志记为 `unknown`。通过润色检查（`changed_protected_content: {}`）、`sync-report-note`、`stamp-report`、`validate_report.py` 与任务 `verify`（`verified: true`，`completion: partial`，`research_digest: 2888834a197727ac819cb066ff3fc6e596b5b9cb53c61bbe4fa806790d056700`）。临时目录 `.tmp/20261222t083013z-86bae23c`（12 文件，547,933 字节）待确认清理。

- 2026-12-22：开始 T005（Compiling Agent Traces into Typed Workflows），run_id `20261222t083123z-cb9f1870`，报告 ID `report-d4f995c2810d4cd4a33cc62a3876c8f3`，视角 `paper`，工作分类 `PTC 方法优化`。沿用原验收要求，无前置依赖，主题核心问题仍为空。

- 2026-12-22：T005 完整交付，报告目录 `compiling-agent-traces__20261222-165751/`，报告 ID `report-d4f995c2810d4cd4a33cc62a3876c8f3`，run_id `20261222t083123z-cb9f1870`。核对 `arXiv:2611.36322` v1 全文并远程核验 `jgcarrasco/agent-trace-compiler-appworld@v1.0.0` 的 `README.md`、`bench/pricing.py`、`bench/appworld/audit.txt` 与 `plans/p1.json`。11/11 字段完成（`confirmed`/`inferred`），通过润色检查、`sync-report-note`、`stamp-report`、`validate_report.py`（7 链接无误）与任务 `verify`（`verified: true`，`completion: complete`，`research_digest: 6beed04441366f53209514bcea19b40daac0c1463c5a24630ee94a1974424e75`）。临时目录 `.tmp/20261222t083123z-cb9f1870`（18 文件，580,229 字节）待确认清理。

- 2026-12-22：开始重新调研 T006（The Bitter Lesson of Tool Calling），run_id `20261222t083134z-df0cbec6`，报告 ID `report-9a5bf261652f4517a8a82da4dcd578c5`，视角 `paper`，工作分类 `效果分析`。沿用原验收要求，无前置依赖，主题核心问题仍为空。

- 2026-12-22：T006 重新调研阶段交付，报告目录 `bitter-lesson-of-tool-calling__20261222-170021/`，报告 ID `report-9a5bf261652f4517a8a82da4dcd578c5`，run_id `20261222t083134z-df0cbec6`。核对 `arXiv:2608.06370` v1（2026-08-06）abs/html 全文并独立复算表 2–6，记录 6 项一致性审计异常；公开检索确认无配套代码/entry ID 清单/合成语料，11 项字段中 9 项完成、`evidence-sampling` 与 `implementation` 如实记为 `unknown`。通过润色检查（`changed_protected_content: {}`）、`sync-report-note`、`stamp-report`、`validate_report.py`（2 链接无误）与任务 `verify`（`verified: true`，`completion: partial`，`research_digest: 3ae17704e2391527c8f7337cbbf58efb79205a473583af74b60c15431e8d01f9`）。临时目录 `.tmp/20261222t083134z-df0cbec6`（13 文件，325,322 字节）待确认清理。
