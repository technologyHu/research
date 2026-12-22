---
kind: research
report_id: report-7a1b867cb0c2466cbad227923ab16046
title: FlashScript：将重复 Agent 工作流编译为可复用神经符号程序
theme: harness-ptc
target: flashscript
related_themes: []
perspectives:
- paper
categories:
- PTC 方法优化
items:
- id: flashscript
  name: FlashScript
status: complete
created_at: '2026-12-21T23:42:46+08:00'
updated_at: '2026-12-22T01:39:09+08:00'
created_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
updated_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
run_id: 20261221t154246z-744ae170
workflow: full
research_digest: a4c2ccba655f6328a4c0aa28edc28db575b0dee17bff6382eb29a1f1fe682a90
---
# FlashScript：将重复 Agent 工作流编译为可复用神经符号程序

FlashScript 把一次成功的 Agent 运行编译成可复用的神经符号程序（neuro-symbolic program，NSP）：动作与数据变换变成代码，实例特定值变成参数，需要模型判断的地方变成固定位置的带类型调用 `llm<T>`。它试图解决重复任务的三个问题：每次运行过程不一致、换新数据后难以泛化、每次都重跑完整 Agent 带来额外 Token 和时间成本。

论文在 WorkBench 的 120 个 Analytics 任务上，把 NSP 与普通 Agent、任务级 Skill 引导 Agent 对比：NSP 三次运行全部正确且工具调用完全相同，输入 Token 比两个 Agent 少约 70 倍，运行时间约为三分之一；在 10 个子任务的组合任务上，Skill 引导 Agent 准确率降到约 23%，NSP 仍全对。不过，这些是**每次运行**的结果，论文没有报告编写 NSP 的一次性编译成本与人工修订成本；108 个未见实例也属于同 12 个模板，不是跨模板泛化。实验只有 Claude Haiku 4.5 一个执行模型、一个基准、三次重复，且没有公开代码仓库，补充材料本次也未能取得，因此结论应限定在作者实验范围内。

## 1. 研究对象与版本

| 项目 | 核对结果 |
| --- | --- |
| 论文 | FlashScript: Compiling Recurring Agent Workflows into Reusable Neuro-Symbolic Programs |
| 作者 | Sadra Sabouri（USC，部分工作完成于 Microsoft 实习）、Hosein Hasanbeig、Adam Sage、Shreya Sinha、Cale Darling、Ashish Tiwari、Katie Garms、Souti Chattopadhyay、Sumit Gulwani |
| 机构 | University of Southern California；Microsoft |
| 论文版本 | arXiv:2610.33876v1，2026-10-24 提交；主分类 cs.HC，另列 cs.AI、cs.SE |
| 原文 | [arXiv 摘要页](https://arxiv.org/abs/2610.33876)、[HTML 全文](https://arxiv.org/html/2610.33876v1) |
| 篇幅与图表 | 正文 6 页；Fig. 1、Fig. 2；Table I、Table II |
| 公开材料 | 正文脚注给出一个 figshare 补充材料短链（FlashScript 生成指令等）；未发现公开代码仓库。本次访问该 figshare 链接被 AWS WAF challenge 拦截（HTTP 202），未取得内容 |
| 研究视角 | paper |

论文标题、作者机构、提交日期与版本来自 arXiv 摘要页和配套 LaTeX 源文件。本报告采用 arXiv:2610.33876v1（2026-10-24 提交），下文引用与数据均来自该版本。

## 2. 问题、贡献与研究定位

### 2.1 研究问题

重复出现的 Agent 任务通常有新数据或小改动，但 Agent 每次都要从头生成推理与动作，运行路径和输出可能不同。把先前运行蒸馏成 Skill 可以让 Agent 少犯已见过的错误，却仍要求模型每轮重新解释 Skill 并执行完整过程，既保留变化又承担调用成本；编程示范（PBE）和机器人流程自动化（RPA）记录并回放具体动作序列，又在新输入或环境变化时泛化较差。

作者把目标写成三个判据：

- **C1 一致**：输出格式、样式和过程与用户已经审阅、修正过的运行一致；
- **C2 可泛化**：换新数据或换用另一实例（论文例子是换一个城市）仍能得到正确解；
- **C3 便宜**：重复运行成本合理，用户之前投入的澄清和修正不会每次清零。

论文定位为初步结果（Preliminary Results）。它没有提出新的大模型训练方法，重点在于给出一套编写指导，把成功轨迹转成可审查、可重复执行的程序。[论文 §I–II](https://arxiv.org/html/2610.33876v1)

### 2.2 与已有工作的关系及增量

表中三类相关工作都尝试复用既有运行经验，FlashScript 的差别在于把过程落成固定控制流代码，并在必要处保留带类型的模型调用。

| 方向 | 已有做法 | FlashScript 的变化与主张 |
| --- | --- | --- |
| 经验记忆与工作流引导（ExpeL、Agent Workflow Memory、AutoGuide） | 从轨迹提取演示、指南或自然语言流程，检索后引导后续运行 | 不再让模型重新解释自然语言指导，而是把过程落成固定控制流代码，模型只在明确位置被调用 |
| PBE 与 RPA（CoScripter、SUGILITE、Rousillon 等） | 录制并回放具体动作序列，保留执行细节 | 把实例值参数化，并在必要处保留带类型的模型判断，以兼顾一致性与输入变化 |
| 轨迹编译（SKILL-DISCO、神经符号程序化技能学习、TraceCompiler、PreAct 等） | 把轨迹转成可复用技能、程序化技能或大致确定的工作流 | 明确区分 input/computation/output 三层模型调用，提出 caching、codifying、clubbing 三种减少调用技巧，并强调不一致性与程序生命周期 |

作者的主张是：NSP 不消除非确定性，而是把非确定性**局部化**到有限个带类型、固定位置的模型调用中，使确定性代码和神经调用可以分别测试与维护。需要区分的是，论文只与普通 Agent 和任务级 Skill 引导 Agent 做实验，没有直接与 SKILL-DISCO、TraceCompiler 等最接近的轨迹编译方法比较；因此“相对这些方法更优”并未被实证，论文支持的是“相对 Skill 引导执行更一致、更省”以及“可控地保留模型判断”的设计主张。[论文 §I、§III](https://arxiv.org/html/2610.33876v1)

## 3. 方法详解：FlashScript 与 NSP

### 3.1 整体过程

FlashScript 从用户与 Agent 的一次已完成会话（run/trajectory）出发，写出一段带额外操作 `llm<T>` 的脚本。`llm<T>` 向模型发送提示，返回声明类型 `T` 的值（如 string、Boolean、option）。脚本的控制流决定何时调用模型、调用什么、返回值怎么用；这样每次运行中变化的部分被限制在这些调用内。

![图 1：从 Agent 运行编译为神经符号程序](assets/fig1_flashscript_overview.png)

**图 1：从 Agent 运行编译为神经符号程序。** 上半部分是租赁信息周报的简化 Agent 运行，下半部分是 FlashScript 编译出的 `rental_report` 程序；黄色标出变成参数的实例值，编号 1、2、3 分别标出 input、computation、output 三层神经调用的位置，图中对照展示动作如何变成代码、实例值如何变成参数、哪些判断保留为模型调用。（图源：论文 Figure 1，arXiv:2610.33876v1，PDF 第 1 页；已裁去原图注区域并核对整图。）

以论文的租赁周报为例，可把过程整理为：

| 步骤 | 执行者与操作 | 输入／读取状态 | 输出／状态变化 | 设计意图与依据 |
| --- | --- | --- | --- | --- |
| 1. 选择输入 | 参考运行读取工作簿，推理 LA 指向 Los Angeles sheet | 用户请求、工作簿 sheet 列表 | 代码中以 `SHEETS` 缓存观察值，`city` 变成函数参数 | 实例值变成参数；用缓存避免重复询问模型（Fig. 1） |
| 2. 取数与合并 | 代码调用 `fetch_merge`、`diff` | `wb[name]`、`SOURCES[name]` | 确定性代码产出新数据与变化集合 | 可写成代码的动作不再交给模型（§III Fixing the Actions） |
| 3. 语义判断 | 每条 listing 调用一次 `llm<bool>` | 行文本 | Boolean 判断结果进入列表推导 | 难以规则化的判断保留为 computation 层调用（Fig. 1 编号 2） |
| 4. 更新与渲染 | 代码 `highlight` 更新工作表；`return llm<str>` 生成摘要 | 变化集合、模型判断结果 | 更新后的工作簿、自然语言回复 | 展示结果交给代码，语言表述交给 output 层调用（Fig. 1 编号 3） |

更一般地，作者把“固定动作、定位神经部分、高效决策”作为三个设计目标。把编写输入、程序结构与重复运行放在一起，可以概括为图 2：

```mermaid
flowchart TB
    R["参考运行 R：成功轨迹"] --> C["按 FlashScript 指令编译（论文由 Claude Code Opus 5.5 编写）"]
    T["请求模板 T：变量与变体"] --> C
    C --> N["NSP：确定性代码 + 参数 + 固定位置 llm 调用"]
    N --> P["重复运行：input / computation / output 三层"]
    P --> O["输出与用户审查"]
    O -.->|"修正参数、guard 或规则"| C
```

**图 2：FlashScript 编译与 NSP 重复运行流程。** 展示模板 T 与参考运行 R 如何进入编译，产出的 NSP 如何在固定控制流中运行并通过三层模型调用输出结果；图中把参考运行放回“编译”和“用户审查后修正”两个位置，说明它既提供缓存线索，也暴露可审查的决策，R 单独作为输入时的过拟合结果见 §6.4。（图源：自绘，依据论文 §III–IV 整理。）


- **Fixing the Actions（对应 C1）**：NSP 自己选择输入、检查模型响应类型、在代码固定点发起调用；模型何时被查询由程序控制流决定，运行间变化被局限在调用内部。
- **Locating the Neural Part（对应 C2）**：模型调用按信息流分为三层（见下表）。
- **Efficient Decision Making（对应 C3）**：每个 NSP 只支付其预期数量和大小的模型调用，而不是 Agent 每步都读取增长中的历史。三种技巧进一步减少调用频率或规模。

### 3.2 三层模型调用

三层模型调用按信息流分工：输入层把非结构化文本转成带类型值，计算层做难以规则化的语义判断，输出层把已算出的结果渲染成自然语言。

| 层 | 作用 | 论文例子 | 设计含义 |
| --- | --- | --- | --- |
| Input layer | 把非结构化文本转成带类型值，供后续代码使用 | 把“L.A.”解析为工作簿中的哪个 sheet；缓存未命中时 `llm<wb.sheets>(city)` 仍从已有 sheet 中选择 | 让程序的输入边界保持可控，同时保留对用户表达的灵活性 |
| Computation layer | 做难以写成规则的语义判断 | 每条 listing 是否属于“看房前要求转账”的诈骗；`llm<bool>(f"Is this a scam? {r}")` | 只把必要判断留给模型；逐条判断可替换为规则、缓存或批量调用 |
| Output layer | 把已由代码算出的结果渲染成自然语言 | `return llm<str>(f"Summarize: {changes}")` | 数值与变化由代码保证准确，模型只负责措辞，因此跨运行只有回复文字变化 |

作者指出：完全没有模型调用的程序是固定脚本，一致但只适用于生成它的输入；完全依赖模型调用则退化为 reason-action Agent 循环。NSP 位于两者之间，通用性取决于保留多少模型决策：委派越多，覆盖变化越多，但一致性与效率越低。[论文 §III](https://arxiv.org/html/2610.33876v1)

### 3.3 三种减少模型调用的技巧

三种技巧分别减少调用频率、稳定判断和问题数量：缓存用 guard（判断缓存值是否仍适用的条件）决定能否直接复用观察值，规则化把可重复判断写回代码，合并把独立问题压缩成更少调用。各自代价见下表。

| 技巧 | 做法 | Fig. 1 或实验中的体现 | 代价与边界 |
| --- | --- | --- | --- |
| Caching（带 guard 的缓存） | 保存运行中观察到的值，未来运行先检查 guard 条件，不满足才调用模型 | `SHEETS = {'LA': 'Los Angeles'}`，`SHEETS.get(city) or llm<wb.sheets>(city)` | guard 过窄会漏掉可复用情况；过宽可能错误复用。R+T 比 T-only 能设置更包容的 guard，调用从 1.8 降到 1.5 次/运行 |
| Codifying（规则化） | 把可重复判断写成启发式规则或正则，而不是每次问模型 | 正文举例用 `(send\|pay).*(Venmo\|Zelle).*before.*` 识别可疑转账请求；主实验中 computation-layer 决策全部变为规则 | 规则写得过拟合会失效；论文报告主实验 NSP 的 computation 层全部规则化，但也因此可能只覆盖已预见模式 |
| Clubbing（合并或并行提问） | 把独立问题合并为一次调用、并行执行，或交给较小分类模型 | 10 子任务的模型问题从 5.8 个降到 2.0 个 | 只适用于相互独立的问题；若问题有依赖或需共享上下文，合并可能损失信息 |

这些技巧与“局部化非确定性”的关系是：caching 减少重复调用，codifying 把稳定判断移回确定性代码，clubbing 压缩仍需模型处理的问题数量。作者也把它与 PAL/Program-of-Thoughts 区分开：这里模型不执行生成代码，模型被当作程序固定位置的带类型语义函数。[论文 §III](https://arxiv.org/html/2610.33876v1)

### 3.4 从哪些输入编写 NSP

论文用 Claude Code Opus 5.5 作为编写者，按 FlashScript 指令生成 NSP，比较三种输入：

| 输入 | 内容 | 论文报告的作用 |
| --- | --- | --- |
| T | 请求模板（模板变量、变体计划） | 已经能泛化到未见实例和组合任务；正确性主要来自模板与规划指令 |
| R | 仅参考运行轨迹 | 对生成它的实例正确，但对未见实例仅 0.89、组合任务 0.53，容易写死具体流程 |
| R+T | 模板加 Skill 使用的同一参考运行 | 泛化保持 1.00，并通过更紧的 cache guard 把平均神经调用从 T-only 的 1.8 降到 1.5；还暴露参考运行中的捷径供审查 |

作者进一步区分正确性与效率来源：模板与“先规划、把决策编码为规则、按层放置调用”的指令决定正确性；参考运行主要贡献缓存效率与可审计性。早期的简单指令（只要求从模板或轨迹写 NSP）准确率为 0.96/0.88，但在改写请求与边界情况失败；加入规划与分层指令后才达到 1.00（指令在补充材料中）。[论文 §IV](https://arxiv.org/html/2610.33876v1)

### 3.5 用户接口与软件生命周期设想

论文讨论部分把 NSP 视为用户可长期维护的软件资产：程序可以暴露用户参数（如诈骗判断的偏好菜单或文本输入），用户改参数后可立即看到输出变化；固定控制流让开发者在部署前审查哪些步骤运行、在哪些位置调用模型。测试也可以拆分：符号外壳做常规单元/集成/回归测试，神经调用做契约、重复采样与蜕变测试，接口接缝检查外壳能否处理 `T` 的任意返回值；流程稳定后，可把部分神经调用重构为规则代码。

需要强调这些是论文的讨论与未来计划，不是本文已验证的产品功能或实验结论；当前论文没有实现或用户研究数据。[论文 §V–VI](https://arxiv.org/html/2610.33876v1)

## 4. 论文与代码实现映射

论文没有公开代码仓库、固定 commit 或可下载 artifact；本次只能核对论文描述与源码目录，无法建立可执行实现映射。

| 论文概念／步骤 | 论文定义与位置 | 实现线索 | 对应程度与缺口 |
| --- | --- | --- | --- |
| NSP 与 `llm<T>` | §III 开头：带额外 `llm<T>` 操作的脚本，返回声明类型 | 论文称 NSP 以 Python 脚本实现，神经调用使用同一模型（§IV Setup 首句） | 未找到公开代码；具体语法、类型检查与运行时实现未核实 |
| 三层调用 | §III Locating the Neural Part | Fig. 1 示例中的 `llm<wb.sheets>`、`llm<bool>`、`llm<str>` | 概念示意明确，但运行代码未公开 |
| Caching / Codifying / Clubbing | §III Efficient Decision Making | 主实验统计：69 个神经调用、37/49 个缓存命中、计算层规则化、5.8→2.0 问题合并 | 数量来自论文正文，未通过代码或日志复核 |
| FlashScript 生成指令 | §IV 末段，补充材料脚注 1 | figshare 短链 `https://figshare.com/s/c812d719d2d43bae034c` | 本次访问被 AWS WAF challenge 拦截，未取得指令原文与 prompt 模板 |
| Skill 与 NSP 生成 | §IV Setup | Claude Code Opus 5.5 从 grader 选出的最佳运行写出 Skill 与 NSP | 编写脚本、提示与输出未公开 |
| 实验与判分 | §IV Setup | WorkBench 12 个 Analytics 模板、120 任务；Claude Haiku 4.5 | 数据集公开，但运行脚本与逐任务结果未随论文提供 |

本次还检查了 arXiv 元数据与源文件：e-print 包只包含 `main.tex`、`IEEEtran.cls`、`references.bib`、`00README.json` 与 `figures/`（`composite.pdf` 为 Fig. 2，`teaserv2.tex` 为 Fig. 1 的 TikZ 源码），没有实验代码；2026-12-21 对 GitHub 仓库搜索 `FlashScript neuro-symbolic` 与 `FlashScript agent workflows` 均返回 0 条结果。该检索只覆盖关键词与当日公开仓库，不能证明不存在未公开或未命名实现。

## 5. 代表案例与失败分析

### 5.1 租赁信息周报：从 Agent 运行到 NSP

这是论文唯一完整展开的案例，也是 Fig. 1 的内容。

**输入与原始运行。** 用户请求“Update LA rentals and flag scams”，工作簿每个城市一个 sheet。简化 Agent 运行包含三步推理与动作：

1. REASON：用户说的 LA 指工作簿中的 Los Angeles sheet；ACT：`df = wb['Los Angeles']`。
2. REASON：第 5、7 行在到访前要求付款，可疑；ACT：`scam_rows = [5, 7]`。
3. REASON：第 3 行价格变化、第 4 行消失、两行新增；ACT：`print("2 added, 1 removed, 1 edited")`。

**编译后的 NSP。** FlashScript 写出 `rental_report(wb, city='LA')`：`SHEETS` 缓存观察到的 `'LA'`→`'Los Angeles'` 映射；`name = SHEETS.get(city) or llm<wb.sheets>(city)` 在缓存未命中时让模型在现有 sheet 中选择；`new = fetch_merge(...)`、`changes = diff(...)` 等由代码完成；`scams = [r for r in new.rows if llm<bool>(f"Is this a scam? {r}")]` 对每条记录做布尔判断；`wb[name] = highlight(new, changes, scams)` 更新工作表；最后 `return llm<str>(f"Summarize: {changes}")` 生成摘要。

**作者报告的运行差异。** 在动机段的初步沙盒中，Skill 引导 Agent 换到纽约市任务能泛化，但连续三次运行在新增列名和移除标记方式上不一致，平均每次约 38 秒、42k Token；同一案例的 NSP 标出相同 listings、生成相同 sheet，耗时约 6.7 秒、6.7k Token。这里的 38 秒/42k 与 6.7 秒/6.7k 属于动机段初步观察，和主实验 Table I 的整体均值口径不同，不能混为一谈。[论文 §II、Fig. 1](https://arxiv.org/html/2610.33876v1)

### 5.2 失败模式

论文报告了 Skill 引导 Agent 与 R-only NSP 的失败，但没有给出 NSP（R+T）在未见/组合任务上的失败轨迹：

- **Skill 继承参考运行的坏捷径**：某个模板要求比较指标“百分比增长”，但参考运行比较的是两者之和；由于该参考运行在当次实例上碰巧结果一致，grader（基准的判分与择优程序）接受了它，Skill 也保留了这个捷径，使该模板准确率降到 0.67，而普通 Agent 为 0.87。
- **Skill 正确但仍执行出错**：模型在推理中把每日值错误相加，例如 `2+3+6+3+8+5+…=148 visits`。
- **错误集中在需要数据判断的模板**：8 个模板需要判断阈值是否跨过或“Saturday”指哪个日期，这些模板占普通 Agent 39 个错误中的 34 个，占 Skill Agent 11 个错误中的全部。
- **R-only NSP 过拟合参考运行**：对生成实例正确率 1.00，但未见实例降至 0.89、组合任务 0.53，且有 8.6% 运行报错；只从运行出发会把具体实例写死。

论文没有提供 NSP 失败案例、错误分类或异常输入示例，因此“NSP 在何种情况下会失败”仍是证据缺口。[论文 §IV](https://arxiv.org/html/2610.33876v1)

## 6. 实验分析与综合判断

### 6.1 设置与口径

主实验在 WorkBench 的 Analytics 任务上比较普通 Agent、Skill 引导 Agent 与 NSP，并另设组合任务与输入消融，具体口径如下。

- **数据**：WorkBench 共 690 个任务，来自 69 个请求模板、每模板 10 个实例；论文只取 12 个 Analytics 模板（120 个任务），因为其他类别多为单条记录编辑，运行间差异空间小。Analytics 任务要求读取数据、计算结果、与阈值比较并决定是否画图。
- **基线与生成流程**：先让普通 Agent 在每个任务上运行 3 次，由 WorkBench grader 选出最佳运行；Claude Code Opus 5.5 据此写出每个模板的 task-specific Skill，也据 FlashScript 指令写出每个模板的 NSP（主比较采用 R+T：prompt template、工具描述和同一参考运行）。Skill Agent 与 NSP 各运行 3 次。
- **模型与参数**：全部运行使用 Claude Haiku 4.5，temperature 1；skill 与 NSP 由 Claude Code Opus 5.5 编写。
- **组合任务**：把不同模板的请求拼成“Please do all of the following: 1. ... 2. ...”，仅使用未参与创建 Skill/NSP 的实例，子任务独立以便分别判分。正文称创建了十个不同长度的组合任务，Fig. 2 图注则写 1、3、5、10 个子任务每档十个任务、三次运行；两处表述不一致，阅读论文 Figure 2 数值时以图注的每档十个任务为准并保留这一原文差异。
- **指标**：准确率（三次均值与标准差）、三次全对比例、与首次运行结果相同比例、与首次运行工具调用相同比例、输入/输出 Token、运行时间；组合任务还看每条子任务长度上的曲线与画图错误。

### 6.2 主结果：一致性、泛化与单次运行成本

主结果表明 NSP 在准确率、一致性、Token 和运行时间上均优于两个 Agent 基线，但只有三次重复，标准差样本量很小。

Table I（重复运行，120 个 Analytics 任务，均值±标准差）：

| 指标 | Agent | Agent + Skill | NSP |
| --- | ---: | ---: | ---: |
| Accuracy | 0.89±0.007 | 0.97±0.004 | 1.00±0 |
| Correct in all three runs | 0.79 | 0.96 | 1.00 |
| Same outcome as first run | 0.82±0.021 | 0.99±0.004 | 1.00±0 |
| Same tool calls as first run | 0.72±0.004 | 0.97±0.008 | 1.00±0 |
| Input tokens | 21,986±309 | 23,138±45 | 321±0 |
| Output tokens | 439±3.9 | 488±5.0 | 95±0.3 |
| Runtime (s) | 4.3±0.04 | 4.4±0.01 | 1.5±0.003 |

读法：NSP 相对 Skill Agent 的准确率提高 3 个百分点（0.97→1.00），三次全对比例提高 4 个百分点（96%→100%），工具调用一致率从 97% 提升到 100%；输入 Token 从 23,138 降到 321（约 72 倍），输出 Token 从 488 降到 95（约 5.1 倍），运行时间从 4.4 秒降到 1.5 秒（约 66% 减少，约为三分之一）。相比普通 Agent，准确率提高 11 个百分点，输入 Token 约减少 68.5 倍。所有标准差按三次重复计算，样本量很小。

### 6.3 组合任务：任务规模增大时的一致性

子任务数量增加时，两个 Agent 基线的准确率和一致性下降、Token 与时间上升，NSP 的各项曲线基本保持水平。

![图 3：不同子任务数量下的准确率、一致性与成本](assets/fig2_composite_tasks.png)

**图 3：不同子任务数量下的准确率、一致性与成本。** 六幅子图分别展示 1、3、5、10 个独立子任务下：(a) 准确率、(b) 三次运行全对比例、(c) 与首次结果一致、(d) 与首次工具调用一致、(e) 输入 Token（对数轴）、(f) 运行时间；阴影带为重复运行的一倍标准差。NSP 曲线在所有子图几乎保持水平，Skill 引导 Agent 与普通 Agent 的准确率、一致性随子任务数量增加明显下降，而 Token 与时间持续上升，支持“任务越长，Skill 引导执行的累积不一致越严重”的论点，但子任务被刻意设计为相互独立。（图源：论文 Figure 2，arXiv:2610.33876v1；由源文件 `figures/composite.pdf` 渲染。）

论文报告：组合任务上 NSP 每次运行全对；10 个子任务时 Skill 引导 Agent 仅约 23% 准确率，仅 10% 复现首次运行结果，平均每次多画出 1.6 张图、漏画 0.6 张图（相对由各模板首个实例组装的 anchor tasks），NSP 无画图错误。输入 Token 与运行时间在组合任务上均显著低于两个 Agent 基线：NSP 运行时间从 1.4 秒增至 6.0 秒，而 Agent 系约为 26–30 秒。作者同时承认，因为子任务相互独立、错误不会跨子任务传播，当前设置可能**低估**现实有依赖任务中 Agent 准确率的下降；这既让组合任务成为对 NSP 有利的设定，也意味着不能把该数字直接外推到真实长流程。

### 6.4 泛化与输入消融

输入消融只改变参考运行与请求模板的组合，结果显示正确性主要来自模板与规划指令，参考运行主要提升缓存效率与审计线索。

在 108 个同模板未见实例上：NSP 全部正确（100%），且重复首个实例的工具调用序列；Skill 引导 Agent 为 96% 正确、98% 工具序列一致；普通 Agent 为 90% 正确、78% 工具序列一致。这支持 NSP 在同模板新实例上的稳定性，但不等同于跨模板泛化。

Table II（从参考运行 R、请求模板 T 或两者 R+T 编写 NSP；组合值为四个长度平均）：

| 指标 | R | T | R+T |
| --- | ---: | ---: | ---: |
| Accuracy, same instance | 1.00 | 1.00 | 1.00 |
| Accuracy, unseen instances | 0.89 | 1.00 | 1.00 |
| Accuracy, composite tasks | 0.53 | 1.00 | 1.00 |
| Same outcome, composite tasks | 0.99 | 1.00 | 1.00 |
| Runs that raise an error | 8.6% | 0% | 0% |
| Neural calls per run | 1.3 | 1.8 | 1.5 |

Table II 并不支持把结果概括为“R+T 比 T 更准”：两者在同模板未见实例和组合任务上都达到 1.00，差别在神经调用次数（R+T 1.5 vs T 1.8）和可审计性。这支持作者关于“正确性主要来自模板与规划指令，参考运行主要提升 cache 效率与审计线索”的分工判断。R 单独使用时同实例正确，但泛化显著下降并有 8.6% 运行报错，说明直接照搬一次轨迹会把样本特定步骤固定进程序。

### 6.5 成本分解与编译成本缺口

论文给出了三种技巧的调用次数分解，但没有报告编写 NSP 的一次性成本与人工修订成本。

论文在结果段报告全部 NSP 静态共有 69 个神经调用，其中 49 个带 guard 的 input 调用、20 个 reply/output 调用；运行时平均每个任务 1.5 次神经调用。三种技巧的贡献分别是：caching 从 49 个 guarded input 调用中直接命中 37 个；codifying 把每个 computation-layer 决策变成规则；clubbing 把 10 子任务任务从 5.8 个模型问题降到 2.0 个。

但计划要核查的**编译成本与人工修订成本没有出现在论文中**：

- 论文没有报告每个 NSP 的一次性编写成本，也没有报告 Claude Code Opus 5.5 编写 Skill/NSP 消耗的 Token、时间或调用次数；
- 没有统计用户审阅、修改 NSP、编写/修正规则、设计 guard 或处理失败的时间；
- 没有给出“同一流程重复多少次才能收回编译成本”的盈亏平衡分析，也没有把编写成本计入 Table I/II；
- 因此“输入 Token 少约 70 倍、运行时间约三分之一”只描述每次执行的边际成本，不能直接代表包含一次编写和人工维护的总成本优势；论文没有提供足以计算总账的数据。

另外，论文也没有报告运行时每条 NSP 的完整源码、每次运行的原始 Token 账单或跨模型成本。真正要判断“值得编译”还需要额外的摊销分析，这属于后续验证问题而非本文已证明结论。[论文 §III–IV](https://arxiv.org/html/2610.33876v1)

### 6.6 综合判断

逐项对照主张与证据，论文支持 NSP 的一致性与单次运行成本优势，泛化、维护和总成本主张受实验范围与未报告数据限制。

| 主张 | 实验／表图与对照 | 观察结果 | 支持的结论 | 未排除的解释或边界 |
| --- | --- | --- | --- | --- |
| NSP 比 Skill 引导执行更一致 | Table I；Fig. 2(b)(c)(d) | 三次全对 100% vs 96%；工具调用一致 100% vs 97%；10 子任务时 10% vs 100% 首次结果一致 | 在 120 个 Analytics 任务和同模板组合任务上，固定控制流把变化限制在少数模型调用中，一致性明显更好 | 只有三次重复、单一模型、单一基准；组合任务子任务独立；没有证明 NSP 不会在新模式上出错 |
| NSP 能复用到同模板新实例 | 108 unseen instances；Table II | NSP 100%；Skill 96%；R-only 仅 0.89、组合任务 0.53 | 模板加规划指令的 NSP 可泛化到同模板新实例；只从单次运行编译容易过拟合 | 未见实例仍是同 12 个模板；没有跨模板/跨任务族/跨领域测试；T-only 与 R+T 准确率相同说明参考运行不是正确性主因 |
| NSP 每次运行更便宜 | Table I；Fig. 2(e)(f)；成本分解段落 | 输入 Token 321 vs 21,986/23,138；时间 1.5s vs 4.3/4.4s；10 子任务 6.0s vs 26–30s；37/49 cache 命中 | 缓存、规则化和合并调用显著降低重复执行成本 | 未计入编写、人工修订、调试和规则维护成本；无摊销/回本次数；没有 API 账单费用 |
| 局部化非确定性使程序可测试、可维护 | §III、§V 讨论 | 提出固定模型调用、分层与分开测试的方法论 | 给出可借鉴的 NSP 设计原则 | 没有用户研究、部署或长期维护数据；接口和参数化 UI 只是未来计划 |
| 相对最接近的轨迹编译方法有增量 | §I 相关工作定位 | 只与 vanilla 和 Skill Agent 比较，未直接对比 SKILL-DISCO、TraceCompiler 等 | 与 Skill 引导执行相比的实证优势成立；方法学定位具有合理性 | 相对已有轨迹编译方法的优劣未经直接实验验证；不能把论文结论外推成“优于所有轨迹编译方法” |

## 7. 局限、复现条件与未验证部分

### 7.1 局限

主要局限集中在编译成本未入账、数据与模型覆盖窄、泛化边界有限和实现资料缺口。

1. **编译和人工成本未入账**：见 §6.5；没有一次性编写成本、人工修订成本、回本次数或总成本分析。
2. **数据与模型覆盖窄**：仅 WorkBench 12 个 Analytics 模板共 120 任务、Claude Haiku 4.5、temperature 1、三次重复；没有多模型、多随机种子或独立复现，Table I 标准差样本量小。
3. **泛化边界有限**：108 个未见实例是同模板新实例；没有跨模板、未见过的新请求模板、其他任务类别或跨领域实验；组合任务子任务独立，作者承认可能低估依赖任务上的错误传播。
4. **论文定位为初步结果**：只有 Section IV 的一轮实验；Discussion 中的用户参数、测试框架、fallback Agent、NSP 覆盖率等都是未来计划，没有实现或评估。
5. **实现与资料缺口**：没有公开代码仓库或 artifact；补充材料 figshare 链接本次被 WAF 拦截，未能读取 FlashScript 生成指令、prompt 模板、工具描述；无法核对 69 个神经调用等代码级统计，也无法检查 NSP 生成脚本或运行日志。论文没有给出 NSP（R+T）失败案例。
6. **原文表述差异**：组合任务数量在正文（“ten composition tasks of varying lengths”）与 Fig. 2 图注（“ten tasks per length”）之间不一致；本文以图注作为读图口径并保留该差异，不据此推断具体任务总数。

### 7.2 复现条件与本次实际验证

论文提供的复现材料只覆盖基准、执行模型和运行形态，生成指令原文、prompt、工具与判分配置、程序代码和原始结果均未提供；本次据此只做了论文与资料核对。

论文公开的可复现条件：WorkBench 公开基准（论文引用 arXiv:2405.00823）及 12 个 Analytics 模板；Claude Haiku 4.5（temperature 1）作为执行模型；Claude Code Opus 5.5 生成 Skill/NSP；FlashScript 生成指令在 figshare 补充材料；NSP 为 Python 脚本加 `llm<T>` 调用。缺失条件：生成指令原文、prompt/tool/grader 配置、NSP 完整代码、原始运行结果与随机种子、代码仓库和固定版本。

本次实际验证范围：阅读 arXiv v1 PDF 全文（6 页）、LaTeX 源文件、arXiv 元数据；检查源文件目录确认无实验代码；提取并查看论文 Figure 1、Figure 2 两张原图；核对 Table I、Table II 与正文数字；尝试访问 figshare 补充材料（被 WAF 拒绝）与 GitHub 关键词搜索（0 条结果）。本次**没有**调用模型、运行 WorkBench、生成 NSP 或复现任何实验结果；`verify` 的文件与一致性检查不等于语义复现。

## 8. 对 Harness / PTC 主题的价值与后续验证

### 8.1 对主题的价值

FlashScript 从“跨任务程序复用”方向补充了 PTC（programmatic tool calling，程序化工具调用）研究：I-PTC 等状态化调用关注单次任务内保存变量、按需查看接口和文档修正，FlashScript 则把一次成功运行固化成可参数化、可重复执行的程序资产。对 Harness / PTC 可借鉴的设计点：

- **把模型判断显式化为固定接口**：`llm<T>` 在每个调用点声明返回类型，控制流决定调用时机与用途，便于把确定性代码与神经调用分别审查、测试和回归；
- **按层次放置模型调用**：input 层处理非结构化输入到类型值的转换，computation 层处理语义判断，output 层只做语言渲染，这为判断“哪些步骤应该代码化、哪些留给模型”提供了一套可操作的分类；
- 缓存与 guard 影响复用收益：R+T 与 T-only 的神经调用次数为 1.5 vs 1.8，说明参考运行主要帮助设置更包容的 guard；对 Harness 而言，任务级缓存与程序版本化可能比单纯减少调用更直接地带来重复执行收益；
- **相同流程换数据的复用需要模板与规划**：只从单次轨迹编译会把实例细节写死（R-only 未见实例 0.89、组合任务 0.53），模板化和规划指令是正确性来源，这提醒 PTC 复用设计不能只保存轨迹。

### 8.2 尚未回答、值得后续验证的问题

以下问题在现有证据下尚未回答，列为后续验证方向。

1. 换到未见过的新模板、新任务类别或跨领域流程时，NSP 是否仍保持正确与一致？
2. 把 Claude Code Opus 5.5 编写 NSP 的 Token/时间、人工修订和规则维护成本计入后，重复运行多少次才回本？
3. 在多个执行模型、不同 temperature 和更多重复次数下，NSP 的准确率、一致性、Token 与时间优势是否稳定？
4. 子任务相互依赖时错误如何传播，NSP 相比 Skill 引导 Agent 的相对优势是扩大还是缩小？
5. caching 的 guard 何时过宽/过窄，codifying 的规则如何避免像 Skill 一样继承参考运行的坏捷径，clubbing 对判断质量有何影响？
6. 在没有公开代码和补充材料的情况下，如何独立复现 69 个神经调用、37/49 缓存命中等代码级统计？取得 figshare 补充材料与作者实现是本主题后续复核的前提。

## 9. 来源与核对记录

- 主来源：[FlashScript, arXiv:2610.33876v1](https://arxiv.org/abs/2610.33876)，[HTML 全文](https://arxiv.org/html/2610.33876v1)；本次访问日期 2026-12-21。
- 补充来源：[arXiv e-print LaTeX 源文件](https://arxiv.org/e-print/2610.33876)（`main.tex`、`figures/composite.pdf`、`figures/teaserv2.tex`）；本次访问日期 2026-12-21。
- 补充材料：正文脚注 figshare 短链 `https://figshare.com/s/c812d719d2d43bae034c`，2026-12-21 访问被 AWS WAF challenge 拦截（HTTP 202），未取得内容。
- 图片：图 1 取自论文 Figure 1（arXiv:2610.33876v1 PDF 第 1 页，已裁去原图注区域）；图 3 取自论文 Figure 2（由 arXiv:2610.33876v1 源文件 `figures/composite.pdf` 渲染）；两张原图均已打开查看并核对文字、图例与结构。图 2 为自绘 Mermaid 流程图，依据论文 §III–IV 整理，用于补充编译与运行流程的整体关系。
- 本次没有独立运行实验或复现；报告中的数值均来自 arXiv:2610.33876v1 正文、表格与图注，未使用第三方复现结果。
