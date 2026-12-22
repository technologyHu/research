---
kind: research
report_id: report-d6f971b43f14443cb4247d8f8d2c38e6
title: I-PTC：有状态程序化工具调用、实现链路与 PTC-Bench
theme: harness-ptc
target: i-ptc
related_themes: []
perspectives:
- paper
- open-source
- benchmark
categories:
- PTC 方法优化
- Benchmark
items:
- id: i-ptc
  name: I-PTC
status: partial
created_at: '2026-12-18T11:52:46+08:00'
updated_at: '2026-12-18T16:59:46+08:00'
created_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
updated_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
core_gaps:
- item_id: i-ptc
  question: 论文v1.0与当前答案、验证器和Token统计的完整修订关系是什么？
  reason: 官方README承认论文v1.0之后修订答案/验证器及计量，但远端只有单上传commit、无tag和release；未取得原快照、逐任务diff及原始轨迹，不能完整还原历史变化。需作者提供归档。
conflicts:
- id: qwen-full-vs-raw
  issue: Qwen397的71.8与77.8是否同条件矛盾
  positions:
  - source_id: main-results
    claim: 71.8%
    version: arXiv v1
    conditions: 完整I-PTC
    locator: 表2 Qwen397
    url: https://arxiv.org/html/2611.01446#S5.T2
  - source_id: scale-results
    claim: 77.8%
    version: arXiv v1
    conditions: Raw I-PTC，无查看/文档更新
    locator: 表10 caption及Qwen397
    url: https://arxiv.org/html/2611.01446#S10.T10
  resolution: condition_difference
  selected_source_ids: []
  rationale: 表10明确Raw定义，仅持久；主表采用完整配置，不能跨配置视为同一实验分数。纠正旧报告的误读并保留双方数值。
  item_id: i-ptc
  field_id: score-conflict
run_id: 20261218t071603z-debabc01
workflow: full
research_digest: 11b5de78dcfc6dcda4cd88895afcaddf64e2eb80d7f23272940bae95f8ac824b
---
# I-PTC：有状态程序化工具调用、实现链路与 PTC-Bench

I-PTC 把程序化工具调用组织成可连续运行的 Python cell：中间数据留在任务内的命名空间，接口说明按需查看，执行错误还可用于修正文档并帮助后续任务。它适合需要批量取数、局部修正和追问复用的工作流。论文支持的较稳结论是：按需查看接口显著缩小上下文；持久状态使程序和结果可以复用；文档学习能减少重复错误，但通过率收益并不稳定。完整 I-PTC 也并非对所有模型都优于普通 PTC。

本报告覆盖论文方法、固定版本源码、三个实际运行案例，以及主实验、消融、外部基准和成本分析。研究完整度为**部分完成**：当前代码与论文使用的历史 v1.0 之间，答案、验证器和 Token 统计的完整逐项修订仍无法还原。这影响严格重现原论文数字，不影响下面对当前实现和已核对实验条件的解释。

## 1. 研究对象与版本

| 项目 | 核对结果 |
| --- | --- |
| 论文 | I-PTC: Interactive Programmatic Tool Calling for Stateful Tool-Augmented Agents |
| 作者 | Huanzhi Mao、Chengkun Cao、Shuo Yuan、Joseph E. Gonzalez，UC Berkeley |
| 论文版本 | arXiv:2611.01446，v1，2026-11-01 提交 |
| 官方代码 | HuanzhiMao/I-PTC；本次固定到 fa4462e5ad1ea3cde2011aaf6396de5d76da4489 |
| 研究视角 | paper、open-source、benchmark |
| 许可与发表状态 | 仓库采用 Apache-2.0；README 自述 NeurIPS 2026 接收，本文未另行核验正式会议录 |
| 本次验证 | 官方模拟 API、执行器和验证器的离线探针；上游 4 项计量测试；未调用模型重跑整套基准 |

论文是方法和作者实验的主要依据，源码用于解释当前运行语义。当前仓库快照不能直接视作原论文实验版本。[论文原文](https://arxiv.org/html/2611.01446)、[官方 README 本地归档](references/article-08bb12b3ecfed41d.md)。

## 2. I-PTC 要解决什么问题

传统工具调用需要模型为每次调用生成参数，再接收完整返回。任务如果需要扫描几十个员工、汇总多个月的交易，模型会反复参与本可由循环和聚合完成的过程。PTC 让模型写程序，在执行环境里调用 API 并处理数据，只把必要结果打印回来，从而减少模型往返和无关数据进入上下文。

无状态 PTC 仍有两个具体困难。第一，下一次执行无法继续使用上一次的变量。模型若发现自己误解了一个字段，或者用户修改了条件，常需重新查询、重新构建数据。第二，把全部接口说明预置给模型会消耗上下文；说明不完整时，模型又需要试错。I-PTC 分别用任务内状态、按需接口查看和跨任务文档补充处理这些问题。[论文 §1–3](https://arxiv.org/html/2611.01446#S3)。

### 2.1 与已有工作的关系

| 方向 | 已有能力 | I-PTC 的研究重点 |
| --- | --- | --- |
| CodeAct、工具调用式代码执行 | 用可执行代码组合工具和计算 | 把无状态 PTC 与可连续执行的 cell 在同一任务环境中比较 |
| TaskWeaver、CaveAgent，以及提示和程序共享状态的工作 | 程序环境、状态复用或结构化执行已有先例 | 持久状态与按需接口查看、文档更新的组合及分项分析 |
| Jupyter/IPython | 交互执行、保留变量、查看对象 | 将交互执行方式接到模型工具协议和自动评测 |
| 工业 PTC 接口 | 批量调用、筛选返回、降低模型往返 | 衡量长流程、追问和失败后的复用收益，而非仅证明能写循环 |

这组关系依据论文相关工作及其引用整理，未逐篇复现前作。不能据此宣称 I-PTC 首创“有状态代码 Agent”。它将三个机制接入同一 harness，并用消融实验和 PTC-Bench 检验状态复用。[论文 §2](https://arxiv.org/html/2611.01446#S2)。

### 2.2 三种调用方式的区别

![图 1：传统工具调用、无状态 PTC 与 I-PTC](assets/paper-fig2.png)

**图 1：传统工具调用、无状态 PTC 与 I-PTC。** 图中的字段误解展示了状态复用的意义：发现返回结构与预期不同后，I-PTC 可以检查已经取得的数据，再补执行后续代码；无状态调用通常需要重建前面的计算。（图源：论文 Figure 2，arXiv:2611.01446，PDF 第 4 页原图区域，已核对。）

| 机制 | 传统工具调用 | 无状态 PTC | I-PTC |
| --- | --- | --- | --- |
| 一次模型输出 | 一个或多个工具参数 | 一段 Python 程序 | 一个 Python cell |
| 批量与聚合 | 模型安排多次调用 | 程序内完成 | 程序内完成 |
| 下一次执行复用变量 | 依赖对话中的序列化结果 | 默认丢弃 | 同一任务内保留 |
| 接口说明 | 通常整体提供 | 可整体提供 | 默认按需查看 |
| 错误经验 | 保留在当前对话 | 保留在当前对话 | 还可转成后续批次的文档补充 |

“状态”至少有四类，生命周期不同：Python 变量属于当前任务；业务 API 对象保存模拟业务状态；对话消息属于模型交互历史；学到的文档可跨任务、跨批次保存。把这四类统称为长期记忆，会误读实现。

## 3. 方法详解

### 3.1 持久 cell：输入、执行、状态和输出

模型通过 cell 工具提交 Python 代码。执行器首次调用时构造命名空间，把 API 代理、常用模块和内建对象绑定进去。执行结束后保留该字典，下一次调用继续使用。当前实现使用 Python 的 `exec`，并非启动真实 Jupyter kernel。

可把一次调用概括为：

```text
(code_t, namespace_t, api_state_t)
  -> 预处理接口查看语法
  -> 在同一 namespace 中执行
  -> (stdout/stderr、错误、API 调用记录、调用数量)
  -> 保留 namespace 与 API 状态，等待下一 cell
```

变量本身不必完整序列化给模型。例如第一步保存几百条交易记录，只打印字段结构和记录数；第二步可直接过滤原来的记录，打印几个聚合值。不过工具返回仍包含调用和错误元信息，因此不能说中间过程完全没有上下文开销。[执行器源码](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/ptc_tool.py#L994)。

运行时失败可用下面的例子说明：

```python
start = "2025-07-01"
transactions = venmo_api.get_transaction_history()
summary = summarize(transactions)
```

如果第二句发生运行时异常，先前的 `start` 仍在；`transactions` 没有成功赋值，第三句没有执行。模型可以重试查询，再接着汇总。已经发生的 API 写操作也不会自动撤销。若整段存在语法错误，Python 在执行前编译失败，不能推断前几句仍已执行。论文中“错误前保留状态”的解释，应限于实际发生的运行时执行。[execute_cell](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/ptc_tool.py#L1328)。

无状态 `execute` 每次重建命名空间；持久 `execute_cell` 首次创建后复用。它们共享实际执行和输出捕获逻辑，所以状态收益不是换了一种 Python 运算语义，而是保留了前一次运行的对象。

### 3.2 按需查看接口：先发现，再读需要的说明

完整 I-PTC 默认只向模型暴露 cell 工具，把方法文档放在隐藏目录。模型可提交：

```python
org_chart_api??
org_chart_api.get_reporting_history??
```

前者列出 API 方法，后者展开目标方法的说明与参数结构。程序运行后，如果返回内容仍有疑问，可以继续打印变量、键名或样本；接口查看不会替模型自动理解实际数据。

源码通过正则识别独立一行的 `api??` 或 `api.method??`，改写为内部 `__ptc_inspect__` 调用，再从 ToolDef 目录取说明。这是 harness 预处理协议；它只识别约定形式，不能对任意表达式使用 IPython magic。[预处理和查看函数](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/ptc_tool.py#L621)。

接口查看与持久状态可独立开关。无状态 PTC 也能按需取文档；消融中大量 Token 节省发生在这一步，不能全部归因于变量复用。代价是多一次或几次查看交互，也可能漏看关键方法说明。对接口很少、文档很短的任务，收益未必相同。

### 3.3 文档学习：把错误经验应用到后续任务

![图 2：跨批次文档更新](assets/paper-fig3.png)

**图 2：跨批次文档更新。** 展示跨批次文档更新机制：更新对象是接口说明，不是模型权重，也不是 API 实现。（图源：论文 Figure 3，arXiv:2611.01446，PDF 第 5 页原图区域。）

当前代码的更新过程是：

1. 一批任务运行完毕，收集工具返回中的 API 错误和 cell traceback。
2. 已知 API 错误按方法名归因；普通 Python 异常可能只有 traceback，需要额外判断责任方法。
3. 按“方法或未归因标记 + 错误消息前 100 个字符”去重，累计出现次数。
4. 更新模型结合错误、代码和原说明，生成简短补充；无法确定有效目标时可以不改。
5. 在原说明后附加学习记录，同时更新显式工具目录和接口查看使用的隐藏目录。
6. 后续批次采用新说明；`learned_docs` 可保存，并在后续运行中显式预载。

[文档学习器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/doc_learner.py#L260)、[说明应用和保存](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/doc_learner.py#L634)。

批内任务并行执行时，不能即时获得同批其他任务刚发现的错误；更新发生在批次边界。因此 batch size 同时影响反馈速度、更新模型调用次数和评测任务之间的信息流。论文默认每 10 个任务一批，属于顺序自适应评测；它不等价于所有测试任务都使用一份事先冻结的文档。

文档学习也有失败路径：错误可能来自模型算法，却被归因为接口说明；补充可能过时或误导后续任务；当前实现未内置对每次补充的独立验证和自动回滚。本次用固定返回替代更新模型，只验证了“错误记录到补充说明再到工具目录”的管线，没有验证生成说明的质量。更新模型调用也不在普通任务 Trace 的 Token 汇总里，不能忽略其额外成本。

## 4. 从论文概念到当前源码

### 4.1 一次任务如何运行

固定快照的主要调用链是：

```text
experiments/run_eval.py
  -> 为任务加载 initial_config，实例化 API／故障变体
  -> _make_executor_and_tools 构建 PTCExecutor、工具定义与隐藏目录
  -> 应用此前批次学到的说明
  -> Agent.run 进入模型循环
       -> 模型提出 cell 工具调用
       -> executor.execute_cell
            -> 预处理 ?? -> exec -> API 代理 -> 具体模拟 API
            -> 返回输出、错误与调用统计
       -> 将工具结果加入消息，再请求模型
       -> 有追问时追加下一条用户消息，继续使用同一执行器
  -> 保存 Trace 和适用的 API 最终状态
  -> evaluate_traces -> 对应任务 verifier -> 汇总
  -> 批次边界更新文档
```

| 论文概念或工程责任 | 当前实现位置 | 对理解结果的影响 |
| --- | --- | --- |
| 每任务环境和工具暴露 | run_eval.py 的 _instantiate_api、_make_executor_and_tools | 默认可暴露全部 10 类 API，不应只按 involved_classes 理解模型可见工具 |
| 模型与工具往返 | agent.py 的 Agent.run、_run_openai | 负责参数解析、名称映射、工具消息、停止条件和追问 |
| Python 状态 | ptc_tool.py 的 _cell_namespace、execute_cell | 任务内持续；不同任务重新创建 |
| 调用和异常 | _APICallProxy、_run_in | 底层调用次数与外层 cell 次数不同；软错误和 Python 异常都需处理 |
| 文档记忆 | doc_learner.py 的 collect_from_traces、improve_docs、apply_improvements | 跨批次共享，需记录顺序、批大小和预载状态 |
| 轨迹数据 | agent.py 的 Trace、TurnRecord、ToolCallRecord | 保存角色、调用、结果、耗时和模型用量，支持后续评估 |
| 判分和计量 | ptc_bench/evaluate_traces.py、trajectory_tokens.py | 成功率、模型返回用量、轨迹长度分别统计 |

固定原始源码：[任务 runner](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/experiments/run_eval.py)、[模型循环](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/agent.py#L376)、[执行器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/ptc_tool.py#L869)。

本次沿 OpenAI 兼容路径追踪完整往返；其他后端仅核对涉及计量的实现与回归测试，没有逐一运行模型。代表循环会把点号工具名转换为服务端可接受的名字，再还原执行；解析 JSON 参数后同步调用 executor；没有工具调用且存在后续用户消息时，把当前答复记入 turn_answers 并继续，而不是重建任务。

### 4.2 预设、预算和停止

当前 CLI 的完整 I-PTC 预设组合为持久 cell、按需接口查看、文档学习，默认批大小 10，更新模型沿用被测模型。内部模式名称和论文表格名称并非总是一一相同，比较时应检查实际布尔开关，而非只看输出目录名。

当前 runner 默认模型循环上限为 30 次；全任务 Token 预算和任务超时默认未启用。执行 cell 另有默认 180 秒 watchdog。模型 API 错误、长度限制、预算耗尽、达到循环上限，以及正常最终回答，都可能结束任务。这些是当前代码默认值，不用于反推历史论文每项实验的完整运行配置。[CLI 与批次执行](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/experiments/run_eval.py#L710)。

### 4.3 状态和隔离的工程边界

执行器捕获 stdout/stderr，限制显示输出和调用日志长度，并保留总调用数。输出截断可减少消息体积，但排查时应读取总计数字段，不能只数显示出来的日志条目。

API 代理记录方法调用名、数量和已知错误，不会自动把全部 API 返回数据完整送回模型。代理对非可调用属性直接透传；执行环境含内建对象，且与 harness 同进程执行。watchdog 通过 CPython 线程异常中断运行，不能把它当作进程级沙箱、权限隔离或可靠事务回滚。若移植到真实业务，权限、凭据、网络、写操作重试和资源隔离需要另行设计。

## 5. 三个完整案例：从任务到结果与判分

以下均使用官方任务、API、执行器和 verifier，在本次离线环境实际执行。求解代码由研究者手写；它们验证状态与判分机制，**不是模型自动解题的成功率复现**。接口查看不产生业务 API 调用，计数与模型 cell 次数分开。

### 5.1 单轮：找出历史上管理过最多不同员工的经理

任务：`ptc_org_chart_largest_manager_0`。目标不是只数当前下属，而是遍历员工的历史汇报关系，对每位经理统计不同员工数量。

| 阶段 | 实际操作 | 中间状态或结果 |
| --- | --- | --- |
| 查看接口 | 列出组织 API，再查看历史查询说明 | 确认需要逐员工读取 reporting history |
| 取员工 | 一次 list 查询 | 35 名员工保存在变量中 |
| 批量取历史 | 遍历 35 人查询历史 | 每位经理对应一个员工 ID 集合 |
| 聚合 | 按集合大小选最大者 | m3，George，13 人 |
| 作答 | 输出 manager_id、manager_name、unique_employee_count | 官方 verifier 的 3 项检查均通过，score=1 |

一共 36 次业务 API 调用。这里程序化调用的价值是把“35 次查询加集合聚合”放在代码里；若所有步骤一次写对，无状态 PTC 同样能够完成。持久状态的额外价值出现在字段理解有误、需要再检查历史记录或追加分析时：已经取到的 35 份结果可继续使用。

核心计算可概括为以下示意，具体返回字段以接口说明为准：

```python
# 示意：历史中同一员工可能多次向同一经理汇报，必须去重
employees_by_manager[manager_id].add(employee_id)
winner = max(employees_by_manager, key=lambda m: len(employees_by_manager[m]))
```

实际最终答案：

```json
{"manager_id":"m3","manager_name":"George","unique_employee_count":13}
```

验证器核对的是三个答案字段，不能据此推断任意查询路径都最优。[对应验证器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/verifiers/ptc_org_chart_largest_manager_0.py)。

### 5.2 多轮：四人找不到共同时间，移除一人后继续查

任务：`ptc_mt_calendar_slot_expansion_0`。第一轮寻找四人的共同空闲会议时间；追问放宽参与者范围，改查其中三人。窗口需要按时区转换，在工作日的工作时间内，以 15 分钟为网格寻找 45 分钟区间。

第一轮读取日历上下文和 Sam、Alice、Jordan、Alex 四个人的日程，日志共 5 次 API 调用。代码把各人的本地事件规范化为 UTC，并保存日程字典、窗口函数和四人查询结果。四人的共同窗口为 0 个。

第二轮直接复用已有日程与函数，移除 Alex 后重算，**没有新增 API 调用**。得到 16 个开始时间：

| 日期 | UTC 开始时间 | 数量 |
| --- | --- | ---: |
| 2025-04-14 | 18:00 至 20:15，每隔 15 分钟 | 10 |
| 2025-04-16 | 19:00 至 20:15，每隔 15 分钟 | 6 |

每个区间结束时间为开始后 45 分钟。官方 verifier 的数量、时间集合和排序检查均通过，score=1。这里的“0 次第二轮调用”来自手写代码的完整缓存，不能直接拿来替代论文模型实验中平均 4.1 或 8.0 次的第二轮调用量。

当前日历验证器未检查全部输出字段：本次把结果中的 `end_utc` 全部删除，当前 verifier 仍通过，因为它主要核对开始时间、数量和排序。任务通过率因此不等于对输出格式所有要求的完全验证。真正部署日历功能时仍需检查结束时间、时区、日程变化和权限。[当前日历验证器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/verifiers/ptc_mt_calendar_slot_expansion_0.py)。

### 5.3 错误恢复：第一次交易查询故障，保留条件后重试

任务：`ptc_intermediate_venmo_subscription_hunt_0`。目标是在指定时间段的交易中识别重复订阅。任务使用 VenmoAPIAlt，故障配置将第一次 `get_transaction_history` 调用设为失败。

首个 cell 先设定 2025-07-01 至 2026-03-31 的日期边界，然后查询交易。查询抛出错误后，本次确认日期变量仍在，交易变量尚未建立。第二个 cell 只需重试查询，再按收款人和金额分组，查找至少 3 笔、相邻间隔 25–35 天的连续序列，汇总并按总额降序排序。手写程序通过 API 对象的 current_user 属性取得当前用户；这也说明当前执行环境不只允许目录里列出的公开方法。

| 收款人 | 单笔金额 | 次数 | 合计 |
| --- | ---: | ---: | ---: |
| gym_local | 45.00 | 6 | 270.00 |
| netflix_billing | 15.99 | 9 | 143.91 |
| music_app | 9.99 | 8 | 79.92 |
| nyt_digital | 12.50 | 3 | 37.50 |
| streaming_plus | 6.99 | 5 | 34.95 |

交易查询第一次失败，第二次成功。最终返回还包含各组首末日期，当前 verifier 的三项检查均通过，score=1。该故障是按调用序号确定触发的模拟瞬时错误，不是随机网络中断。[订阅验证器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/eval_checker/verifiers/ptc_venmo_subscription_hunt.py)。

本次执行确认了错误前变量保留和局部重试。它没有证明持久状态能自动识别重复付款风险：若失败发生在写入已经生效但响应丢失之后，直接重试可能重复操作，需要幂等键或业务状态核对。

### 5.4 对照探针与案例能支持的结论

无状态执行器第一段保存变量，第二段读取时得到 NameError；持久执行器可跨 cell 读取。文档管线探针从错误记录生成并应用补充后，学习版本增加到 1，目标说明包含补充内容；生成端使用固定返回，未请求模型。

三个官方案例验证了“API 数据 → Python 状态 → 后续处理 → 最终答案 → verifier”的链路。它们不能估计模型选错工具、写错算法或提前停止的概率，也没有覆盖 240 个任务和所有验证器。

## 6. PTC-Bench：任务、执行协议和指标

### 6.1 数据构造与覆盖

PTC-Bench 数据集可直接下载为 JSONL，以下链接固定到本报告采用的官方代码版本：

- [下载 Main（100 项，main.jsonl）](https://raw.githubusercontent.com/HuanzhiMao/I-PTC/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/data/main.jsonl)
- [下载 Multi-turn（70 项，multi_turn.jsonl）](https://raw.githubusercontent.com/HuanzhiMao/I-PTC/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/data/multi_turn.jsonl)
- [下载 Error recovery（70 项，error_recovery.jsonl）](https://raw.githubusercontent.com/HuanzhiMao/I-PTC/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/data/error_recovery.jsonl)

浏览器若直接显示文本，可另存为对应文件名。运行评测还需要官方仓库中的模拟 API、参考答案和验证器，三个任务文件本身不是完整评测环境。

| 子集 | 数量 | 主要测什么 | 应避免的误读 |
| --- | ---: | --- | --- |
| Main | 100 | 较多实体上的查询、组合与聚合 | 不代表所有短工具任务 |
| Multi-turn | 70 | 两轮需求下的结果复用 | 不是任意长度会话或长期用户记忆 |
| Error recovery | 70 | 确定注入故障后的继续执行 | 不等于真实网络与服务故障分布 |
| 合计 | 240 | 在共同任务上比较调用结构 | 环境是 10 类模拟 API，不是真实生产服务 |

作者称任务由人工编写、两名作者审查，并通过强基线试跑修订。主集平均涉及 244 个实体，初始状态中位数约 42 KB；平均 API 调用 87.7 次，中位数 51，90 分位数 202。51% 的任务至少需要 50 次调用，38% 至少 100 次。它刻意增加多步程序处理和复用需求，适合检验该方法，也限制对简单工具选择任务的外推。[论文 §4 和附录任务统计](https://arxiv.org/html/2611.01446#S4)。

当前任务配置保存 ID、问题或分轮消息、涉及的 API 类、初始状态和可选故障配置。原始数据：[Main](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/data/main.jsonl)、[Multi-turn](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/data/multi_turn.jsonl)、[Error recovery](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/data/error_recovery.jsonl)。runner 为每个任务新建环境；同一任务追问沿用环境；文档补充则可以来自前面任务。

### 6.2 从轨迹到得分

评测读取轨迹文件，提取最终回答、分轮回答和可用的业务最终状态，再按任务 ID 调用对应 verifier。检查结果包含 passed、score、checks、details 和 errors。答案解析允许从文本中提取 JSON，部分任务还比较 API 最终状态。

最终答案和业务结果是主要判据，通常不要求复现某条固定调用轨迹。这便于比较不同接口，但也意味着通过不能证明程序中间过程正确、调用最少，或结果满足未编码的要求。[评测汇总](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/evaluate_traces.py)。

汇总还需要单独检查输入文件的完整性：当前评测器遍历已有轨迹文件，以这些结果为分母；如果任务根本没有生成轨迹文件，它不会凭空补入预期任务数。runner 对部分超时路径会写失败占位，但复现实验仍应逐一核对预期 240 个 ID 和实际文件，不能只信一个汇总通过率。

本次代表验证器审查发现日历结束时间未完整检查；已有检查还显示部分推荐任务使用启发式参考答案。未全面审计 240 个 verifier，不能把局部问题推断成整套基准失效，也不能把确定性判分当作完备正确性的证明。

### 6.3 指标口径

| 指标 | 含义 | 解释限制 |
| --- | --- | --- |
| Pass rate | 通过当前任务 verifier 的比例 | 受答案、验证器版本及缺失轨迹处理影响 |
| Raw tokens | 各模型请求所报告的输入和输出用量累计 | 重复上下文会重复计入，后端推理量和缓存需核对 |
| Trajectory tokens | 对系统、工具定义、用户／助手消息和结果各计一次的轨迹长度 | 是统一长度代理，不是所有供应商实际计费 Token |
| Tool calls | 模型发起的工具调用或 cell 调用 | 一次 cell 可以执行很多业务 API |
| API calls | 程序或直接调用触发的底层 API 次数 | 含失败重试；日志截断后应读取完整总数 |
| Q2 calls | 多轮任务第二轮的底层 API 调用量 | 用来衡量追问复用，不能与全任务调用量混用 |
| Latency | 任务墙钟时间或分解耗时 | 包含模型、执行和工具延迟，不由 Token 长度单独决定 |

当前轨迹计数已包含后续用户消息；Gemini 输出还考虑 thoughts token，Claude 对上报用量和上限有专门回归测试。通用分词估计不能替代供应商账单。文档学习请求、缓存命中、输入输出不同价格及失败重跑均会影响真实成本。[轨迹计量](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench/trajectory_tokens.py)、[计量测试](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/tests/test_token_accounting.py)。

## 7. 实验结果与综合分析

本节数值来自作者论文，不是本次重跑所得。主实验报告三次独立运行的均值；标准差来自附录表 7，不能据此自行作显著性宣称。K 表示千 Token；通过率差值用百分点。

### 7.1 主结果：整体收益与例外

| 模型 | Tool-only 通过率 | PTC 通过率 | 完整 I-PTC 通过率 | I-PTC 相对 PTC | Raw K：PTC / I | 轨迹 K：PTC / I |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 | 18.6% | 71.5% | 80.0% | +8.5 | 60 / 48 | 24 / 10 |
| GPT-5.4-mini | 10.1% | 59.1% | 68.0% | +8.9 | 72 / 45 | 24 / 8 |
| GPT-5.4-nano | 6.9% | 37.3% | 46.4% | +9.1 | 57 / 53 | 22 / 7 |
| Gemini-3.1-Pro | 67.9% | 82.8% | 82.9% | +0.1 | 95 / 65 | 24 / 8 |
| Gemini-3.1-Flash-Lite | 10.8% | 71.3% | 72.8% | +1.5 | 122 / 85 | 24 / 10 |
| Gemini-2.5-Pro | 31.5% | 56.6% | 60.0% | +3.4 | 88 / 67 | 23 / 9 |
| Claude-Opus-4.7 | 61.8% | 84.2% | 82.9% | −1.3 | 184 / 85 | 24 / 8 |
| Claude-Sonnet-4.6 | 54.0% | 83.9% | 80.6% | −3.3 | 218 / 112 | 30 / 11 |
| Qwen-3.5-397B-A17B | 43.5% | 75.3% | 71.8% | −3.5 | 180 / 118 | 32 / 13 |
| Kimi-K2.6 | 28.1% | 75.5% | 78.9% | +3.4 | 169 / 110 | 30 / 12 |

来源：[论文表 2](https://arxiv.org/html/2611.01446#S5.T2)。模型名称按论文保留。

从 tool-only 到 PTC 的提升通常很大，反映基准中的批量处理需求。进一步从 PTC 到完整 I-PTC，10 个模型中 7 个均值上升，3 个下降；Gemini-3.1-Pro 近乎持平。轨迹长度在全部模型上下降，成功率却不一定提高，说明上下文压缩与解题正确率是不同结果。

GPT-5.4 的 PTC/I-PTC 通过率标准差为 1.8/2.5，mini 为 1.7/1.8，nano 为 2.2/1.0；Sonnet 为 0.6/0.5，Qwen 为 0.9/0.6。不能把小幅均值差异视为已证明的稳定提升，也不能用整体平均掩盖特定模型的退步。

### 7.2 子集结果：复用最直接体现在追问调用量

| 模型与子集 | 通过率：PTC → I | API 调用：PTC → I | Raw K：PTC → I |
| --- | --- | --- | --- |
| GPT-5.4-mini，多轮 | 69.0% → 77.1% | 180.9 → 90.6；Q2 26.9 → 4.1 | 83 → 51 |
| GPT-5.4-mini，错误恢复 | 61.3% → 72.9% | 92.6 → 74.6 | 70 → 38 |
| GPT-5.4-mini，主集 | 50.0% → 59.7% | 69.4 → 81.1 | 66 → 43 |
| GPT-5.4，多轮 | 78.1% → 87.1% | 103.1 → 63.4；Q2 30.6 → 8.0 | 75 → 57 |
| GPT-5.4，错误恢复 | 78.0% → 85.7% | 74.6 → 66.6 | 58 → 42 |
| GPT-5.4，主集 | 62.3% → 71.0% | 71.8 → 57.1 | 51 → 47 |
| Flash-Lite，多轮 | 77.1% → 78.6% | 250.7 → 102.3；Q2 29.8 → 8.1 | 141 → 93 |
| Flash-Lite，错误恢复 | 75.6% → 82.4% | 134.3 → 107.7 | 110 → 69 |
| Flash-Lite，主集 | 64.1% → 62.0% | 83.9 → 119.8 | 116 → 90 |

来源：[论文表 3](https://arxiv.org/html/2611.01446#S5.T3)。

多轮第二轮调用大幅减少，是状态复用最接近机制预期的证据。错误恢复也同时出现通过率提高和调用减少。但 mini 主集在通过率上升时 API 次数增加，Flash-Lite 主集甚至通过率下降而调用增加：持久环境可能使模型继续尝试更多方案，也可能保留不正确假设。不能笼统说 I-PTC 总能减少底层调用。

### 7.3 三项机制的消融

每格为“通过率 / Raw K / 轨迹 K”。持久表示保留命名空间，查看表示按需接口说明，文档表示跨批次文档更新。

| 配置 | GPT-5.4-mini | Flash-Lite |
| --- | --- | --- |
| 无状态 PTC | 59.1% / 72 / 24.0 | 71.3% / 122 / 24.5 |
| 无状态 + 查看 | 65.8% / 40 / 8.8 | 70.1% / 86 / 10.2 |
| 无状态 + 文档 | 57.2% / 63 / 23.0 | 66.8% / 126 / 24.2 |
| 无状态 + 查看 + 文档 | 64.7% / 44 / 9.4 | 70.7% / 115 / 12.2 |
| Raw I-PTC：仅持久 | 61.3% / 129 / 25.7 | 71.9% / 130 / 24.1 |
| 持久 + 查看 | 68.1% / 44 / 6.8 | 72.8% / 84 / 9.3 |
| 持久 + 文档 | 62.9% / 124 / 24.8 | 70.1% / 128 / 23.9 |
| 完整 I-PTC | 68.0% / 45 / 7.9 | 72.8% / 85 / 9.8 |

来源：[论文表 5](https://arxiv.org/html/2611.01446#S5.T5)。

第一，接口查看承担了主要上下文缩减。mini 仅持久时 Raw 从无状态的 72K 升至 129K；加查看后降到 44K，轨迹也从 25.7K 降到 6.8K。单靠保留变量不能解释最终 Token 节省。

第二，在匹配查看和文档开关后，持久状态的通过率均值有改善，但幅度依赖模型和配置。mini 的无状态加查看为 65.8%，持久加查看为 68.1%；Flash-Lite 对应为 70.1% 和 72.8%。这些均值不能替代配对显著性检验。

第三，文档更新不是可靠的成功率增益。mini 持久加查看为 68.1±1.7%，完整配置为 68.0±1.8%；Flash-Lite 两者均值均为 72.8%。无状态加文档甚至低于原始 PTC。它可能减少特定重复错误，却增加说明长度或引入误导。

### 7.4 状态到底有没有被使用

作者将持久执行中的 cell 放到新命名空间重跑，用失败识别状态依赖。表 6 中，GPT-5.4 每次运行平均 712.7 个 cell，其中 435 个依赖先前状态，占 61.0%；主集、多轮、恢复子集比例分别约 56.8%、59.7%、67.1%。[论文表 6](https://arxiv.org/html/2611.01446#S5.T6)。

这说明模型确实使用前面生成的变量，不只是接口名字叫 cell。这个比例衡量执行依赖：依赖旧变量不自动等于少调用 API、算法更正确或更节省 Token，需要结合子集调用量和消融结果判断。

### 7.5 文档更新频率：错误减少未必转成通过率提升

![图 3：批大小与文档学习效果](assets/paper-fig6.png)

**图 3：批大小与文档学习效果。** 展示不同批大小下文档学习的错误数与通过率变化，具体数值见下段。（图源：论文 Figure 6，arXiv:2611.01446，PDF 第 12 页原图区域。）

作者在 100 个主集任务上改变批大小。B=1 时错误数 82.3、通过率 80.6%；B=10 时错误数 94.3、通过率 80.3%；B=100 时错误数 181.3、通过率 81.8%。Raw 用量约 47–49K。[论文图 6](https://arxiv.org/html/2611.01446#S5.F6)。

更频繁更新减少重复错误，但最终通过率没有同步单调上升。许多错误可被模型自行恢复，或最终失败来自其他环节。部署时应同时观察错误、最终正确率、更新调用成本和说明质量，不能只用错误数证明方法更有效。

### 7.6 外部基准：有迁移迹象，条件仍有限

![图 4：两个外部基准的得分与轨迹长度](assets/paper-fig5.png)

**图 4：两个外部基准的得分与轨迹长度。** 对比不同模型在两个外部基准上的任务得分与轨迹长度，下列数值从原图及其说明核对。（图源：论文 Figure 5，arXiv:2611.01446，PDF 第 10 页原图区域。）

| 基准与模型 | Tool-only / PTC / I-PTC 得分 | 轨迹 K：Tool-only / PTC / I |
| --- | --- | --- |
| MCP-Universe，mini | 0.278 / 0.304 / 0.422 | 15.7 / 16.4 / 13.4 |
| MCP-Universe，Flash-Lite | 0.378 / 0.489 / 0.484 | 18.4 / 23.2 / 22.4 |
| MCPBench，mini | 0.420 / 0.427 / 0.439 | 110.9 / 68.6 / 22.1 |
| MCPBench，Flash-Lite | 0.354 / 0.385 / 0.403 | 84.9 / 37.5 / 28.0 |

MCP-Universe 使用金融分析和网页搜索方向的 90 个免凭据任务；MCPBench 使用 23 个免凭据服务器上的 70 个任务，OverallScore 是六项模型裁判维度的均值。两者分数含义不同，不应合并为同一个“通过率”。

mini 的收益扩展到了外部任务；Flash-Lite 在 MCP-Universe 相对 PTC 小幅下降 0.005，轨迹也只略减。外部结果支持组合设计有一定迁移性，不能证明在所有 MCP 服务、凭据环境和长会话中通用有效。[论文附加实验](https://arxiv.org/html/2611.01446#S5.F5)。

### 7.7 延迟、原生 harness 与小模型

论文表 4 的任务时间并非统一下降：mini 的 PTC/I 为 19.1/15.5 秒，Gemini-3.1-Pro 为 44.6/53.7 秒，Sonnet 为 96.5/65.6 秒，Kimi 为 179.9/147.4 秒。Token 更少不保证更快；接口查看、模型往返、生成策略和外部工具延迟都可能改变墙钟时间。

mini 主集的累计程序执行时间（表中 Total exec.）从 PTC 的 747.3 秒降至 I-PTC 的 1.9 秒，作者解释少数暴力搜索拉高了均值。它不能解释为 Python 持久命名空间天然有数百倍执行性能；程序算法与极端任务分布也是因素。表 4 的 Kimi 标签为 K2.5，与主表的 K2.6 不同，因此这里保留表 4 自身口径，不把两表拼成同一模型配置。[论文表 4 与执行时间分析](https://arxiv.org/html/2611.01446#S5.T4)。

附录原生 harness 对照还涉及不同模型端点和推理预算。例如 mini 的 Codex 为 74.2%，主表完整 I-PTC 为 68.0%；进一步控制设置、关闭文档学习后 I-PTC 为 73.6%，作者报告与 Codex 的 McNemar p=1。该部分是单次运行，不能和三次主实验直接认作同预算因果比较。作者另外报告较低轨迹与延迟，但没有供应商账单意义上的完整成本核算。[附录 10.2](https://arxiv.org/html/2611.01446#S10.SS2)。

附录 Qwen 尺度实验也表明代码能力构成门槛：0.8B 的 tool-only/PTC/Raw I-PTC 为 5.3/4.6/4.4%；4B 为 26.9/32.2/32.8%；9B 为 32.1/43.5/46.8%；27B 为 62.6/79.4/78.6%。程序接口无法自动补足小模型的代码和规划能力，模型较强后收益也并非严格随参数量单调变化。[附录表 10](https://arxiv.org/html/2611.01446#S10.T10)。

### 7.8 Qwen 分数差异的更正

旧报告把主表 71.8% 与附录 77.8% 记作未解释冲突，这是把配置不同的结果混在一起了。重新核对后：

| 位置 | 模型 | 配置 | 通过率 |
| --- | --- | --- | ---: |
| 表 2 | Qwen-3.5-397B-A17B | 完整 I-PTC：持久、查看、文档学习 | 71.8% |
| 表 10 | 同一模型 | Raw I-PTC：持久，未加查看和文档学习 | 77.8% |

两者应记录为**实验条件差异，已解释**，不再列作核心未知。PTC 对照均为 75.3%，也与这种区分一致。这个结果反而提醒：在该模型上，最终组合不如仅保留状态的配置，不能把三个机制视为收益必然相加。[表 2](https://arxiv.org/html/2611.01446#S5.T2)、[表 10](https://arxiv.org/html/2611.01446#S10.T10)。

## 8. 对 harness 设计的判断

| 判断 | 支持证据 | 条件与替代解释 | 工程含义 |
| --- | --- | --- | --- |
| 持久执行有实际复用价值 | 状态依赖 cell 比例、Q2 调用下降、本次多轮 0 新调用 | 本地例子是手写解法；论文只有两轮追问 | 为任务保留对象和计算函数，并明确会话结束与重置 |
| 接口查看是上下文节省的主要来源 | 表 5 开关对照 | 文档规模和模型查看策略影响收益 | 大工具目录可优先试按需加载，单独测召回遗漏 |
| 文档学习可降低重复错误 | 图 3（论文 Figure 6）错误数变化、代码错误收集链路 | 成功率不单调改善，可能引入错误说明 | 保留版本、来源错误和回退能力，并计入更新成本 |
| PTC 对密集数据处理有效 | 主表 tool-only 到 PTC 的差距 | 基准特意包含多实体和多调用任务 | 不把结果直接推广到一次查询或纯工具选择任务 |
| 完整组合不是普遍最优 | 三模型主表退步、Qwen Raw 优于完整、消融差异 | 尚缺同预算配对实验和独立重复 | 分别开关机制，按模型和任务验证，而非默认全开 |
| 节省轨迹不能等同真实成本更低 | 原生端点预算差异、计量代码、延迟反例 | 缓存、价格和更新请求未完整统一 | 同时记录账单用量、成功任务成本与墙钟时间 |

对本仓 harness/PTC 方向，最值得复用的是“把任务内数据留在执行环境，再通过受控输出与模型交互”的组织方式。迁移前应先定义状态边界、工具权限、输出大小和失败后的继续语义。跨任务文档更新应作为可单独验证的适应机制，不应默认与任务内变量共享同样的可靠性。

## 9. 可复现性、验证范围与剩余缺口

### 9.1 已经实际验证的内容

本次在 Python 3.13.12 环境读取并固定官方仓库身份与 commit；沿代表模型循环追到执行器、API、任务状态和判分；运行三个任务案例，三者均通过当前官方 verifier；运行状态保留／丢失、故障重试、日历结束字段遗漏和文档应用管线探针；上游 4 项 Token 计量回归测试通过。

没有执行模型端到端评测，没有复现三次 240 任务主表，没有检验真实服务权限和网络故障，也没有全面审计验证器。案例运行不产生可与论文比较的新模型得分。

严格复现至少应固定：代码和任务数据版本、240 个预期任务 ID、模型完整标识和端点、推理预算、采样设置、工具暴露方式、循环和时间限制、三个机制开关、任务顺序、批大小、初始文档与预载补充、所有轨迹和失败占位、计量实现。若启用跨任务学习，任务顺序及前序错误也是实验条件。

### 9.2 论文历史版本仍未完整还原

官方 README 明确区分论文使用的 v1.0 与后来修订，涉及答案／验证器与提示一致性、Token 统计等。但本次检查的官方远端只有单次代码上传 commit，没有可用 tag；releases 页面也未发现发布包。无法据此逐项证明哪些任务和得分变化由哪一条修订造成。

因此，本报告可以解释论文数字与当前实现，却不能宣称“当前代码原样复现原论文”。剩余核心缺口是取得原论文快照、逐任务修订清单和原始轨迹／配置，进而对齐答案、verifier 与计量。Qwen Raw/完整配置差异已解决，不属于这一历史缺口。[README 归档](references/article-08bb12b3ecfed41d.md)、[固定代码历史](https://github.com/HuanzhiMao/I-PTC/commits/fa4462e5ad1ea3cde2011aaf6396de5d76da4489)、[releases](https://github.com/HuanzhiMao/I-PTC/releases)。

### 9.3 来源与材料处理

论文正文、方法、主表、附录和采用的原图均已阅读核对；README 已核对并归档。论文全文未归档，原因是：**未确认允许在本仓库全文再分发**；保留[原文入口](https://arxiv.org/html/2611.01446)，仅引用解释必要的图和实验事实。报告中的四张图为原论文图区域，已逐张查看，不是本次自绘流程图。

源码引用均固定到同一 commit，临时克隆、案例代码和原始结果留在任务工作目录，未当作正式报告附件。来源审阅和文件校验只证明相应资料与交付规则已核对，不能代替独立模型复现。

## 10. 主要来源

- [I-PTC 论文 HTML](https://arxiv.org/html/2611.01446)与[PDF](https://arxiv.org/pdf/2611.01446)：方法、基准、作者实验和原图。
- [官方 README 归档](references/article-08bb12b3ecfed41d.md)：公开项目说明、许可与历史修订提示。
- [固定源码根目录](https://github.com/HuanzhiMao/I-PTC/tree/fa4462e5ad1ea3cde2011aaf6396de5d76da4489)：当前实现、任务和验证器。
- [执行器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/ptc_tool.py)、[模型循环](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/agent.py)、[文档学习器](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/iptc/doc_learner.py)、[runner](https://github.com/HuanzhiMao/I-PTC/blob/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/experiments/run_eval.py)：方法到实现的直接依据。
- [评测和计量代码](https://github.com/HuanzhiMao/I-PTC/tree/fa4462e5ad1ea3cde2011aaf6396de5d76da4489/ptc_bench)：当前判分、调用计数与轨迹长度依据。
