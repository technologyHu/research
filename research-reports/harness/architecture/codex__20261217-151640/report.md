---
kind: research
report_id: report-b46e17ec52294942a10546ef7600a9a0
title: Codex 整体架构：客户端、Agent 核心与执行环境
theme: harness-architecture
target: codex
related_themes: []
perspectives:
- product
categories:
- 系统分层与接入
- 事件与轮次调度
- 工具与执行环境
items:
- id: codex
  name: Codex
status: complete
created_at: '2026-11-19T09:44:24+08:00'
updated_at: '2026-12-17T15:16:40+08:00'
created_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
updated_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
non_core_gaps:
- item_id: codex
  question: 补充问题
  reason: 静态源码核对，未运行模型、工具、审批或并发释放实验；其他模块沿用原证据。
update:
  baseline_sha256: 5c147d4f8cdf96aacc893a982cb632ef25760cc26f53fa1e1a3a80d75a5caa05
  sections:
  - '## 1. 整体架构：从官方视图到源码实现'
  - '## 2. 图中各模块负责什么'
  - '## 3. 模块之间怎样协作'
  - '## 4. 沿图追踪一次任务的执行调用链'
  - '## 5. 模型通信与上下文管理'
  - '## 6. 工具、执行环境与安全控制'
  - '## 8. 扩展机制与集成选择'
  - '## 11. 证据覆盖与实际验证'
  - '## 12. 来源与版本索引'
  added_sections: []
  allow_files: []
  baseline_version: 3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）；更早未复核记录：3dbc6f86570ec10aaf1df2b1011912d47274622b；更早未复核记录：Codex（3dbc6f86570ec10aaf1df2b1011912d47274622b）
  baseline_date: '2026-11-24'
  baseline_gaps: 无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：无；更早记录：核心问题：两份既有SVG文件删除操作被工具策略拒绝（blocked
    by policy），文件暂保留；图注格式与正文下载链接整理已完成。
  files_sha256: 1e5c4e9940f1c3fecd15efe464036bccdf6ab4a1db8dcf755be60a34e6432a96
run_id: 20261217t070805z-5afb4c30
workflow: light
research_digest: 2a35447b01fcc80fdc2cb73dfe010dd372190c368a3b42b910df5b9098dccc4b
delivery:
  report: report.md
  extra_files:
  - path: assets/codex-02-overall.fireworks.svg
    reason: 历史删除受策略拒绝，原样保留
  - path: assets/codex-03-access-and-processes.fireworks.svg
    reason: 历史删除受策略拒绝，原样保留
---
# Codex 整体架构：客户端、Agent 核心与执行环境


## 1. 整体架构：从官方视图到源码实现

本节先说明官方集成视图中的职责分工，再按固定提交源码展开整体模块架构、各模块的输入输出数据模型和典型场景调用链。

### 1.1 官方架构视图

![图 1：官方集成架构](assets/codex-platform-agent-stack.webp)

**图 1：官方集成架构。** 复用 OpenAI 官方原图，展示应用通过 Codex App Server 集成 Agent 能力的职责分工。（图源：OpenAI 官方原图，[原文与原图来源][platform]。）

从左向右看，图中分为三个部分：

| 图中部分 | 负责什么 | 与相邻部分交换什么 |
| --- | --- | --- |
| 应用（Your application） | 提供产品界面、当前业务上下文，以及允许的动作和用户决定 | 将上下文交给 Codex，消费返回事件，让用户查看进度和作出决定 |
| Codex App Server | 为应用提供 Agent 循环、线程／轮次及流式事件，并承接受控执行能力 | 一侧连接应用，另一侧调用业务工具、接收工具结果 |
| 应用自有 MCP（Application-owned MCP） | 暴露可读取的业务记录和可执行的业务动作 | 向 Codex 返回业务数据及操作结果；经批准的变更再刷新产品状态 |

两条水平双向连线分别表示“上下文进入、事件返回”和“工具调用、可信结果返回”。底部回到应用的连线表示经批准的业务变更会刷新产品。工作开始时，应用提供上下文；Codex 推进 Agent 循环，按需通过 MCP 读取数据或执行动作，结果再回到执行过程与产品界面。[官方集成视图][platform]。

官方图按产品集成职责，把 Agent 循环和受控执行放在 Codex App Server 这一侧。源码中的 App Server 入口层负责请求、通知与交互，实际轮次循环由 Rust Core 推进，工具再经执行环境或 MCP 完成操作。自绘图进一步展开这一侧的具体模块和调用关系。[请求转换][turn-start]、[轮次循环][turn-loop]、[环境接口][environment]。

### 1.2 源码整体架构

![图 2：整体模块架构](assets/codex-02-overall.fireworks.png)

**图 2：整体模块架构。** 按职责展示任务接入、模型与工具执行、审批及结果回传；Core 外框标明 `codex-core` 源码范围，框外列出配套 crate 和外部目标，进程边界见图 3。（图源：自绘，依据固定 commit 源码整理。）

图中 M01 至 M10 按职责编号，说明一项工作由哪些代码共同完成；同一职责可以涉及多个 crate（Rust 包）。Core 外框只圈出定义在 `codex-rs/core/src` 的代码实体。框外的配套组件可能被链接进同一个程序进程，外框连线本身不代表跨进程传输。进程与实例的划分继续由图 3 及场景图说明。

#### 1.2.1 各模块的功能与输入输出数据模型

下面按图 2 的模块说明三件事：这个模块负责什么，内部怎样处理输入，以及处理后的数据交给谁。图中的职责组可能包含多个 crate、类型和函数；这些实现通过各自的入口协作完成同一项架构职责。

本节直接展示相关源码定义的关键成员，均标为“源码节选”；未列出的字段、枚举分支、派生宏和序列化属性仍以链接中的完整定义为准。字段名称、类型和枚举载荷保留源码原貌，中文表格解释它们在执行链中的含义。每个模块按交互链路相邻说明输入与输出，并用箭头标明数据来源、接收方及返回方向。同一类型可以是上游的输出、下游的输入；方向均以当前模块为参照。内部上下文、共享状态和可调用接口单独列出，代码中的对象不一定会序列化为 JSON。

| 常见写法 | 本节中怎样理解 |
| --- | --- |
| `Vec<T>` | 按顺序保存的一组数据，例如多条用户输入或多条历史记录 |
| `Option<T>` | 该值可能存在，也可能缺省；缺省的具体含义由对应接口决定 |
| `Arc<T>` | 多个异步任务共享同一个对象的引用，不是把对象复制或发到网络上 |
| `enum` | 用不同分支表达不同种类的输入、结果或状态；处理时要先判断属于哪个分支 |
| `trait` | 一组可调用能力的接口；具体实现决定怎样完成操作，返回值再承载结果 |

##### 1.2.1.1 M01 任务接入与客户端

M01 包含两种不同层次的工作：CLI 任务处理或应用业务逻辑组织输入、处理交互和结果；App Server 通信客户端负责请求收发、响应关联与消息交付。图 2 将它们概括为“任务接入”和“客户端通信”，图 3 按具体实现与进程展开。

![图 3：接入方式与进程边界](assets/codex-03-access-and-processes.fireworks.png)

**图 3：接入方式与进程边界。** CLI 任务处理调用进程内或远程 Rust 客户端，再接入 App Server；调用接口与消息回传分别标明。应用业务逻辑可选择 SDK 或直接协议接入，SDK 创建自己的 exec 子进程。各执行实例与进程边界独立。（图源：自绘，依据固定 commit 源码整理。）

###### 1.2.1.1.1 模块职责与协作关系

M01 将接收任务、提交请求和返回结果的相关职责归在一起。下面结合图 3，先说明 CLI 和应用各自负责什么，再介绍它们调用的组件，最后说明请求和结果怎样传递、组件运行在哪个进程。图中的职责分组可能涉及不同来源的代码和多个进程。

**（1）任务发起与结果处理：CLI 和应用程序／脚本**

**CLI 任务处理（TUI／exec）**由 Codex 的 `codex-exec`、`codex-tui` 实现。它负责整理输入，通过通信客户端提交任务，再处理返回的进度和结果。TUI 将这些内容显示在终端中，并处理支持的用户交互；exec 处理非交互任务的输入和输出，返回文字／JSONL 及退出状态。用户、程序或脚本直接启动 CLI 时，可以选择 TUI 或 exec；通过 SDK 使用时，SDK 会新建一个运行 exec 的 CLI 子进程。

**应用程序／脚本**由接入 Codex 的开发者编写，内部包含程序入口和业务逻辑。入口先接收输入，再把任务交给业务逻辑处理。图 3 将它们放在同一个应用程序／脚本进程中：

| 应用内子模块 | 负责的工作 | 与下一步的关系 |
| --- | --- | --- |
| 程序入口 | 读取参数或接收外部输入 | 将任务交给本程序的业务逻辑 |
| 业务逻辑 | 组织任务与上下文，处理返回结果并更新业务状态 | 选择 SDK 或通信客户端来接入 Codex |

应用内的调用顺序是“程序入口 → 业务逻辑 → 接入组件”。入口和业务逻辑由应用自行实现，因此没有统一的 Codex 代码名称。SDK 和可复用的 Rust 通信组件由 Codex 提供，自实现协议客户端则由应用开发者编写。

**（2）可调用的接入组件：SDK 与通信客户端**

CLI 任务处理通过 App Server 通信客户端提交请求。应用业务逻辑则有两种选择：调用 SDK，或直接调用协议客户端。

**TypeScript SDK**位于 `sdk/typescript`，为应用提供线程和任务调用接口。应用调用 SDK 后，SDK 会启动 exec 子进程、传入任务，再读取并解析 exec 输出的 JSONL。在这条路径上，由子进程中的 exec 调用通信客户端，向 App Server 提交请求。

**App Server 通信客户端**把请求发给 App Server，将收到的响应对应到原请求，再把执行通知、交互请求和连接状态交给任务处理或业务逻辑。CLI 任务处理使用进程内或远程 Rust 客户端；应用业务逻辑可以复用远程 Rust 客户端，也可以使用自己实现的协议客户端。

| 通信组件 | 代码实体或归属 | 负责的工作 |
| --- | --- | --- |
| 进程内 Rust 客户端 | `InProcessAppServerClient` | 启动并连接本进程内的 App Server，通过类型化通道收发请求、响应与事件 |
| 远程 Rust 客户端 | `RemoteAppServerClient` | 通过 WebSocket 连接 App Server，收发协议消息、关联响应并交付事件 |
| 自实现协议客户端 | 集成方定义，无统一仓内类型 | 按 App Server 协议收发和关联消息，将通知及需答复的请求交给业务逻辑 |

使用 SDK 时，任务先进入 exec，再由 exec 通过通信客户端访问 App Server；使用协议客户端时，应用业务逻辑直接调用该客户端连接服务。通信客户端负责传递消息，展示结果、更新业务状态和处理各自支持的交互，仍由任务处理或业务逻辑完成。

**（3）启动与执行调用：从命令分派到结果返回**

CLI 启动时，`codex-cli` 中的 `dispatch_cli` 读取参数，决定当前进程运行哪一部分：选择 TUI 或 exec，就进入相应的任务处理逻辑；选择 app-server，就启动服务。开始处理任务后，再由任务处理逻辑调用通信客户端提交请求。

在 CLI 代码中，`AppServerClient` 为不同的通信实现提供一套共同接口，并提供请求句柄。任务处理通过这些接口发出请求、读取事件或答复服务端请求；TUI 会话会保存相应客户端和请求句柄，供后续调用使用。图 3 画出的是具体的通信实现，这套共同接口本身是在当前进程内调用的 Rust 代码。[统一请求与事件接口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/lib.rs#L828-L901)、[TUI 持有客户端与请求句柄](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app_server_session.rs#L632-L660)。

请求到达 M02 App Server 后，由它接收并处理，再整理需要返回的消息。Core 负责推进模型调用和工具执行的循环。一轮 CLI 任务的主要往返关系如下：

- 请求下发：CLI 任务处理 → 通信客户端 → App Server → Core。
- 响应与事件回传：Core → App Server → 通信客户端 → CLI 任务处理，由任务处理逻辑展示或输出。

配置查询等管理请求可以由 App Server 直接处理，无需进入模型与工具循环。需要审批时，通信客户端会把服务端请求交给任务处理或应用业务逻辑。TUI 处理它支持的用户交互，exec 按非交互模式的能力和策略返回答复；应用直接接入时，由业务逻辑决定如何处理。答复再通过通信客户端送回 App Server，交给对应的执行流程。[共享客户端][client-facade]、[请求转换][turn-start]、[线程监听][listener]、[终态转换][terminal]。

**（4）进程归属与通信边界**

图 3 中的组件可能运行在不同进程中，同名框也不代表同一个实例。采用进程内方式时，直接启动的 CLI 和 SDK 创建的 CLI 子进程分别在各自进程中运行内嵌 App Server／Core。A、B 则是两个独立服务实例：A 已运行并允许客户端连接，B 还展示了通过 app-server 分支启动服务的过程。CLI 的远程客户端和两类应用协议客户端都按目标地址选择服务，并各自维护连接与状态。

连接到同一个 App Server 后，调用方仍需用 thread ID 选择对话。某个 CLI 进程中的内嵌 App Server 如果没有对外监听，其他进程就不能把它当作独立服务来连接。[远程连接](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/remote.rs#L186-L225)、[服务监听与连接标识](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-transport/src/transport/websocket.rs#L169-L225)。

App Server 协议规定消息包含哪些内容，以及怎样把答复对应到请求。具体的消息收发由客户端和传输实现负责。程序内的调用与跨进程的消息传输，可以按下表区分：

| 交互边界 | 调用或传输方式 |
| --- | --- |
| CLI 任务处理 ↔ Rust 通信客户端 | 使用进程内接口和请求句柄，提交请求、读取响应与事件 |
| 进程内客户端 ↔ 同进程 App Server | 使用 Rust 对象和内存通道传递类型化消息；响应仍保留共同的 JSON-RPC result／error 封装 |
| 远程 Rust 客户端 ↔ 独立 App Server | 将消息序列化后以 WebSocket 帧传输，底层可使用 TCP 或本地 socket；“远程”也包括同机的进程外连接 |
| TypeScript SDK ↔ exec 子进程 | 通过 stdin 传入任务、stdout 返回 JSONL，属于 SDK 与 exec 的输入输出接口 |

SDK 与 exec 之间通过 stdin 传入任务、通过 stdout 返回 JSONL。这套输入输出接口与 App Server 的双向协议不同，具体 SDK 调用步骤见下文。[通道与协议说明][client-facade]、[远程传输说明](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/remote.rs#L1-L10)、[lib.rs:114](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/lib.rs#L114-L145)、[in_process.rs:179](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/in_process.rs#L179-L215)。

图中的蓝色箭头表示调用或请求向下传递，绿色箭头表示响应和事件返回。蓝色虚线用于标出复用已有服务的双向通信路径；灰色虚线表示启动或命令分派，跨线桥表示两条线交叉但不连通。

“官方／第三方”说明客户端由谁提供，“进程内／外部协议”说明怎样连接，两者需要分开理解。官方产品的具体实现范围见第 2.1 节。

###### 1.2.1.1.2 CLI 的三种启动方式

启动命令决定当前 CLI 进程承担的角色：

| 启动命令 | 进程角色 | 主要工作 |
| --- | --- | --- |
| `codex` | CLI 任务处理（TUI） | 接收终端输入，提交任务、展示进度，处理支持的审批等交互 |
| `codex exec` | CLI 任务处理（exec） | 按非交互方式读取任务，输出文字或 JSONL，以退出码供脚本或 CI 判断运行结果 |
| `codex app-server` | 独立服务端 | 装配 App Server、Core 和传输，等待客户端连接并提交任务 |

1. `dispatch_cli` 根据启动参数进入对应分支。图 3 中直接 CLI、SDK 子进程和服务 B 各自执行这份入口代码，分别处理自己的启动参数。
2. 进入 TUI 或 exec 后，任务处理逻辑按自身支持的选项与目标，调用进程内或远程通信客户端；进入 app-server 分支时，当前进程直接运行服务。[命令分派][cli-main]、[TUI 入口][tui-start]、[exec 启动][exec-start]。

这三项是本节关注的主要启动方式，CLI 还提供其他管理命令。一个进程按选定分支运行，不同角色可通过多个进程同时使用。远程 exec 的参数与非交互审批限制见第 1.7 节。

###### 1.2.1.1.3 三类使用方式及四条调用链

启动方式确定 CLI 进程运行什么，使用方式则确定调用方通过哪种接口接入。用户可直接使用 CLI；程序或脚本可以直接调用 CLI，也可以选择 SDK 或协议客户端，根据语言与集成需求选择或组合这些接口。

**使用方式一：直接使用 CLI**

1. 用户、程序或脚本运行 `codex` 或 `codex exec`，分别进入交互式 TUI 或非交互 exec 处理流程。
2. CLI 任务处理逻辑按支持的选项创建通信客户端：进程内实现启动自己的内嵌 App Server，远程实现连接已运行的独立服务。
3. 任务处理逻辑组织请求参数，通过通信接口创建或恢复线程并提交轮次输入。通信客户端将响应和后续事件交回任务处理逻辑；需要答复时，TUI 处理支持的交互，exec 按非交互能力和策略处理。
4. 执行结束后，TUI 更新界面，exec 输出结果并返回退出码。[exec 启动][exec-start]、[TUI 入口][tui-start]。

**使用方式二：通过 TypeScript SDK 使用**

1. 程序或脚本在自身进程内调用 SDK 的线程和任务接口。
2. SDK 使用 Node.js 的 `spawn()` 启动 Codex 可执行文件，传入 `exec --experimental-json`。新子进程经自己的 `dispatch_cli` 进入 exec，SDK 再通过 stdin 写入任务。
3. exec 调用子进程内的通信客户端，将请求交给 App Server 和 Core 执行；收到执行消息后，再输出为 stdout JSONL 事件。
4. SDK 逐行解析 JSONL，将事件交给调用方，或汇总任务结果与线程 ID。[SDK 实现][sdk-exec]、[SDK 说明][sdk-readme]、[CLI 分派][cli-main]。

SDK 自动创建 CLI 子进程，调用方无需预先启动，也不会接管已运行的 CLI。当前 SDK 固定走 exec 路径，未提供切换 TUI、app-server 或 `--remote` 的接口。[SDK 选项定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/codexOptions.ts#L1-L64)。图中灰线表示启动，SDK 与 exec 之间另有蓝绿数据线；这段 JSONL 接口与 App Server 的双向 JSON-RPC 接口处于不同边界。

**使用方式三：通过协议客户端直接接入 App Server**

1. 确定目标服务。可复用已有且允许接入的服务，也可先用 `codex app-server` 启动；服务启动者与调用者可以不同。
2. 复用 `RemoteAppServerClient`，或自行实现协议客户端。前者提供 Rust 通信能力，使用 WebSocket；后者按服务配置处理 stdio、WebSocket 等传输。
3. 业务逻辑调用所选通信客户端建立连接、完成初始化，创建或恢复线程并提交轮次输入。这两类客户端都直接访问 App Server，无需经过 SDK 或 exec。
4. 通信客户端将通知和交互请求交给业务逻辑，后者处理展示、决定答复，并通过通信接口返回。应用还负责业务组织及断线后的状态查询和恢复；复用 Rust 客户端不会自动获得完整产品逻辑。[远程通信组件](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/remote.rs#L163-L225)、[客户端协议][app-doc]。

上述流程对应四条任务调用链：

| 调用链 | 发起方到执行后端的路径 | 适用的使用方式 |
| --- | --- | --- |
| L1 进程内任务 | CLI 任务处理（TUI／本地 exec）→ `InProcessAppServerClient` → 同进程 App Server → Core | 直接 CLI 的本地路径；当前 SDK 启动 exec 后也进入这条链 |
| L2 CLI 远程任务 | CLI 任务处理（TUI／远程 exec）→ `RemoteAppServerClient` → WebSocket → 独立 App Server → Core | 直接 CLI 的远程路径 |
| L3 应用复用 Rust 通信组件 | 程序／脚本业务逻辑 → `RemoteAppServerClient` → WebSocket → 独立 App Server → Core | 外部应用直接接入 |
| L4 应用自实现协议客户端 | 程序／脚本业务逻辑 → 自实现协议客户端 → 服务支持的外部传输 → App Server → Core | 外部应用直接接入 |

结果和事件均先经 App Server 返回原客户端。SDK 位于 L1 外层，负责启动 exec 和接收 JSONL；`codex app-server` 为 L2–L4 准备服务端。图 5 至图 9 再展开具体场景，Cloud 分支、直接组合 Core 等其他接口见第 8.3 节。[共享客户端][client-facade]、[SDK 实现][sdk-exec]。

###### 1.2.1.1.4 任务提交的数据：通信客户端 → App Server

*输入：用户／应用 → M01（提交内容，源码节选）*

CLI 任务处理或应用业务逻辑先把文字、图片等任务内容整理为 v2 协议的 `UserInput`。SDK 路径由 exec 子进程完成整理，再通过它持有的通信客户端提交。

```rust
pub enum UserInput {
    Text {
        text: String,
        text_elements: Vec<TextElement>,
    },
    LocalImage {
        detail: Option<ImageDetail>,
        path: PathBuf,
    },
}
```

[UserInput 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L481-L516)。

| 字段或分支 | 含义及处理方式 |
| --- | --- |
| `UserInput::Text` | `text` 保存文字正文；`text_elements` 记录特殊元素在文本中的区段，供显示或保存时使用 |
| `UserInput::LocalImage` | 用本地文件路径指定图片。这里传递的是图片位置，接收方还需要解析该路径；它不表示图片已经上传 |

*输出：M01 → M02（轮次请求，源码节选）*

任务处理或业务逻辑将任务内容、目标线程和可选设置装入 `TurnStartParams`，调用通信客户端的请求接口。通信客户端负责将请求交给 M02；图 3 中“调用请求接口”与“类型化通道／WebSocket”分别表示这两段关系。

```rust
pub struct TurnStartParams {
    pub thread_id: String,
    pub input: Vec<UserInput>,
    pub cwd: Option<PathBuf>,
    pub approval_policy: Option<AskForApproval>,
}
```

[TurnStartParams 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L181-L314)。

| 字段或分支 | 含义及处理方式 |
| --- | --- |
| `TurnStartParams.thread_id` | 指定在哪段对话中处理本次输入。线程标识对应对话，轮次标识对应其中的一轮执行，二者用途不同 |
| `input: Vec<UserInput>` | 保存本次提交的内容列表，一次请求可以同时包含文字、图片等多种内容 |
| `cwd`、`approval_policy` | 可选地指定本次使用的工作目录和审批策略；这些设置仍需遵守服务端的配置及权限限制 |

###### 1.2.1.1.5 执行回传的数据：App Server → 通信客户端

*输入：M02 → M01（执行消息，源码节选）*

Rust 通信客户端通过 `AppServerEvent` 向任务处理或业务逻辑交付执行消息和连接状态；自实现协议客户端负责自己的消息分发。消息到达上层后，再决定怎样展示、答复或处理连接问题。

```rust
pub enum AppServerEvent {
    Lagged {
        skipped: usize,
    },
    ServerNotification(Box<ServerNotification>),
    ServerRequest(Box<ServerRequest>),
    Disconnected {
        message: String,
    },
}
```

[AppServerEvent 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/lib.rs#L122-L135)。

| 字段或分支 | 含义及处理方式 |
| --- | --- |
| `ServerNotification` | 报告新增文字、条目变化或轮次状态。通信客户端交付通知，由任务处理或业务逻辑更新显示，无需逐条答复 |
| `ServerRequest` | 表示审批等需要答复的请求。任务处理或业务逻辑按支持的能力形成答复，经通信客户端返回，并与原请求关联 |
| `Lagged`、`Disconnected` | 分别提示读取落后或连接断开，属于通信侧运行状态，供上层处理消息接收与连接问题 |

*输出：M01 → 用户／应用（执行结果）*

执行消息回到 CLI 任务处理或应用业务逻辑后，再转换为调用方需要的形式：TUI 更新终端界面，exec 输出文字或 JSONL 并返回退出码；SDK 读取 exec 的 JSONL，转换为任务事件或汇总结果。应用据此更新界面或业务流程。收到请求回执不等于任务完成，结束状态仍需按各自接口判断。

##### 1.2.1.2 M02 App Server

M02 是客户端与 Core 运行时之间的接口层。客户端通过它创建或恢复对话、提交一轮任务、查看消息和工具条目。需要执行任务的请求由它整理后交给 Core；执行进度和结果再被转换成客户端消息。配置查询等管理请求可以由对应处理器直接响应。图 3 中进入执行后端的通信连线都接入 App Server，Core 的结果和事件也先返回这里，再交给原客户端。用户与 CLI、SDK 与 exec 之间的连线属于外层输入输出接口。

**子模块怎样分工**

| 子模块与代码名称 | 负责的工作 | 请求与结果怎样传递 |
| --- | --- | --- |
| 协议定义 `codex-app-server-protocol` | 规定请求、响应、通知和服务端请求的数据结构 | 客户端与服务端按同一套类型交换消息，处理器再读取其中的参数 |
| 进程内通道 `in_process` | 在同一进程内传递请求、通知和交互答复 | 直接传递有明确类型的消息，调用方异步等待结果，无需先建立外部连接 |
| 外部传输 `transport` | 维护外部连接，收发消息 | 将收到的消息交给共同的请求处理逻辑，再通过连接返回响应和事件 |
| 请求分派 `MessageProcessor` | 判断请求方法，选择处理器，并维护所需服务状态 | 决定每条协议请求应交给哪段业务代码处理 |
| 线程处理 `ThreadRequestProcessor` | 创建、恢复和管理对话线程 | 准备配置与历史，取得 Core 线程，再整理客户端需要的线程信息 |
| 轮次处理 `TurnRequestProcessor` | 整理一轮任务的内容、设置和来源 | 将客户端参数转换成 `TurnInputRequest`，提交给对应的 `CodexThread` |
| 线程监听 `thread_lifecycle` | 跟踪线程状态，并监听活动线程的事件 | 把 Core 发出的执行事件交回 App Server，供后续转换和发送 |
| 事件转换 `bespoke_event_handling` | 更新客户端看到的条目和轮次信息，生成通知或审批请求 | 将 Core 事件转换成客户端协议消息，并把审批答复转交回 Core |

**内部处理逻辑**

1. 收到请求后，App Server 先按方法选择处理器。线程处理器确定使用哪段对话，并按需创建或加载运行时；轮次处理器负责将本次输入交给目标线程。
2. 处理 `turn/start` 时，先将 v2 协议中的用户内容转换成 Core 输入，再合并设置调整、开始选项和附加上下文，调用 `CodexThread::start_or_steer_turn`。
3. Core 先说明本次输入是否被接收、如何被接收，App Server 据此返回即时响应。执行过程中，监听器继续接收 Core 事件，更新客户端的条目和轮次信息，并发送进度通知。
4. 需要审批时，App Server 将 Core 的待审动作整理成带请求 ID 的服务端请求。客户端返回决定后，再根据关联信息找到对应的 Core 审批操作。
5. 一轮任务结束后，App Server 发送包含实际状态的完成通知，也可能报告失败或中断。客户端据此判断这一轮最终如何结束[turn_processor.rs:690](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L690-L749)、[bespoke_event_handling.rs:1415](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L1415-L1441)、[bespoke_event_handling.rs:811](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L811-L855)、[bespoke_event_handling.rs:2194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)。

**链路 1：轮次任务下发**

数据方向：M01 → M02 → M03。

*输入：M01 → M02（轮次请求）*

M01 使用前述 `TurnStartParams` 提交一轮任务，其中的 `input` 保存本次需要处理的内容。

*输出：M02 → M03（轮次输入）*

`TurnRequestProcessor` 将客户端参数整理为 `TurnInputRequest`，再调用 `CodexThread::start_or_steer_turn` 提交。内部请求的字段定义见 M03；Core 返回的接收结果用于生成客户端即时响应。

**链路 2：准入响应与执行事件回传**

数据方向：M03 → M02 → M01。

*输入：M03 → M02（准入结果与执行事件）*

M03 先返回本次输入的接收结果，执行过程中再通过 `Event` 持续报告进展。相关类型定义见 M03。

*输出：M02 → M01（即时响应和终态通知，源码节选）*

`TurnStartResponse` 返回提交请求时的轮次信息；`TurnCompletedNotification` 在这一轮结束时发送。两者都使用 `Turn` 描述轮次内容和状态。

```rust
pub struct TurnStartResponse {
    pub turn: Turn,
}

pub struct TurnCompletedNotification {
    pub thread_id: String,
    pub turn: Turn,
}

pub struct Turn {
    pub id: String,
    pub root_turn_id: Option<String>,
    pub items: Vec<ThreadItem>,
    pub items_view: TurnItemsView,
    pub status: TurnStatus,
    pub error: Option<TurnError>,
}
```

[TurnStartResponse 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L319-L321)、[TurnCompletedNotification 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L618-L621)、[Turn 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/thread_data.rs#L392-L416)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `TurnStartResponse.turn` | 提交请求时返回的轮次信息。收到它之后，模型和工具可能仍在执行，最终结果需要继续等待后续消息 |
| `TurnCompletedNotification.thread_id` | 指明结束的这一轮任务属于哪段对话 |
| `Turn.id`、`root_turn_id` | 前者标识当前轮次，后者标识这条工作链最初的轮次；它们与标识整段对话的线程 ID 用途不同 |
| `items`、`items_view` | 前者列出本条消息携带的条目，后者说明条目是否已完整加载；当前列表可能只包含这一轮的部分内容 |
| `status`、`error` | 分别说明轮次当前的状态和失败原因。“完成通知”表示执行已经结束，是否成功还要看这些字段 |

**链路 3：条件审批**

数据方向：审批请求为 M03 → M02 → M01；审批决定为 M01 → M02 → M03。

*输入：M03 → M02（待审动作信息）*

App Server 从 Core 的审批事件中读取待审动作及其关联信息，用来生成发给客户端的审批请求。

*输出：M02 → M01（审批请求，源码节选）*

需要用户确认时，M02 向 M01 发送审批请求，并保留将答复对应回原动作所需的信息。

```rust
pub struct CommandExecutionRequestApprovalParams {
    pub kind: CommandExecutionApprovalKind,
    pub thread_id: String,
    pub turn_id: String,
    pub item_id: String,
    pub approval_id: Option<String>,
    pub command: Option<String>,
    pub cwd: Option<LegacyAppPathString>,
}
```

[CommandExecutionRequestApprovalParams 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/item.rs#L1691-L1753)。

`thread_id`、`turn_id` 和 `item_id` 分别说明动作属于哪条线程、哪一轮任务和哪个条目；`kind` 说明动作类别；需要进一步区分审批回调时使用 `approval_id`。协议中的命令和目录是可选的展示信息，Core 审批事件则有自己的命令参数结构，两层字段的类型需要分别理解。

*输入：M01 → M02（审批决定，源码节选）*

客户端按原请求返回决定，响应结构如下。

```rust
pub struct CommandExecutionRequestApprovalResponse {
    pub decision: CommandExecutionApprovalDecision,
}
```

[CommandExecutionRequestApprovalResponse 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/item.rs#L1767-L1769)。

`decision` 是客户端选择。审批请求经 A2／A3 发出，决定沿反向路径返回。[mod.rs:3443](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L3443-L3465)、[handlers.rs:834](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/handlers.rs#L834-L841)。

*输出：M02 → M03（Core 审批操作）*

App Server 将客户端决定转换成 Core 的审批操作，再根据关联信息找到并唤醒正在等待答复的动作。

##### 1.2.1.3 M03 会话管理

M03 管理正在运行的对话线程。它保存当前执行状态，判断新输入应启动一轮任务、交给正在执行的任务，还是暂不提交；任务获准后，再交给 M04 执行，并把执行消息返回给上层。线程管理、会话状态和共享服务由不同对象分别负责。

**子模块怎样分工**

| 子模块与代码名称 | 负责的工作 | 怎样与其他组件配合 |
| --- | --- | --- |
| `ThreadManager` | 创建、加载、查找和管理活动线程 | 统一管理多条对话，每条线程分别保存自己的执行状态 |
| `CodexThread` | 提供提交输入、控制轮次和读取事件的接口 | App Server 和扩展通过这些接口操作线程，无需直接修改会话内部状态 |
| `Session` | 保存会话历史、活动任务和输入处理状态，组织执行事件 | 判断新输入是启动任务、加入当前任务，还是被拒绝 |
| `SessionServices` | 保存模型客户端、执行管理、MCP、指令、技能、插件、存储和扩展等服务的引用 | 轮次与工具通过这些引用使用服务；服务依赖与当前任务状态分别管理 |
| `LocalAgentControl` | 创建、管理和协调本地代理树中的子线程 | 子线程分别维护自己的对话与执行状态，并通过线程和通信接口协作 |

`LocalAgentControl` 定义在 Core 的 `agent/control.rs`，负责本地代理树的子线程控制，因此图 2 将它放在 M03。它可供工具等执行逻辑使用；子线程仍维护自己的对话状态，不能把一个子代理直接理解成独立进程。[子代理控制实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agent/control.rs#L94-L140)。

**内部处理逻辑**

1. 上层先通过线程管理器取得 `CodexThread`。提交用户内容时，线程入口先解析本地附件等输入，得到 `ResolvedUserInput`，再将其交给按顺序处理输入的会话队列。
2. 解析后的任务请求以 `SubmissionOp::TurnInput` 进入会话；中断、审批决定等控制操作以 `SubmissionOp::Protocol` 进入。它们共用提交入口，进入会话后再分别处理。
3. 会话根据提交模式和当前任务状态判断是否接收输入，这一步称为准入。空闲时可以开始新一轮任务；正在执行时，符合条件的输入可以通过 steer 交给当前任务。要求“只在空闲时启动”的请求，也可能得到未提交的原因。
4. 普通任务获准后，会话将输入和本轮上下文交给 `RegularTask`。执行期间的轮次和工具事件经会话返回上层；会话持有的服务也负责参与历史写入和扩展调用。
5. 需要审批时，会话保存等待中的动作及其关联信息，收到决定后再继续相应处理。答复一次审批会继续处理原动作，不会因此创建新的用户轮次[codex_thread.rs:235](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L235-L260)、[submission.rs:14](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/submission.rs#L14-L72)、[codex_thread.rs:619](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L619-L643)、[service.rs:52](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/state/service.rs#L52-L108)、[mod.rs:3347](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L3347-L3395)。

**链路 1：输入提交与准入**

数据方向：M02／M10 → M03 → 原提交方。

*输入：M02／M10 → M03（轮次内容与设置，源码节选）*

M02 可以提交用户任务，M10 也可以通过线程接口提交后续工作。`TurnInput` 表示输入内容的种类，`TurnInputRequest` 则把内容、设置和附加上下文放在同一次提交中。

```rust
pub enum TurnInput<I = UserInput> {
    UserInput {
        content: Vec<I>,
        client_id: Option<String>,
    },
    ResponseItem(ResponseItem),
    AnnotatedResponseItem(AnnotatedResponseItem),
    InterAgentCommunication(InterAgentCommunication),
}

pub struct TurnInputRequest<I = UserInput> {
    pub input: TurnInput<I>,
    pub user_item_uuid: Option<uuid::Uuid>,
    pub thread_settings: ThreadSettingsOverrides,
    pub start: TurnStartOptions,
    pub additional_context: BTreeMap<String, AdditionalContextEntry>,
}
```

[TurnInput 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/turn_input.rs#L30-L38)、[TurnInputRequest 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/turn_input.rs#L110-L123)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `TurnInput` | 区分用户内容、模型响应条目、带标注条目和代理间通信；输入除了用户文字，还可能来自其他执行环节 |
| `TurnInputRequest.input` | 保存本次提交的内容。入口可以先接收普通用户输入，附件解析后再使用 `ResolvedUserInput` |
| `user_item_uuid` | 在适用的用户输入路径中，保存宿主分配给消息的可选 UUID；线程和轮次仍使用各自的标识 |
| `thread_settings`、`start` | 前者保存需要调整的线程设置，后者保存新轮次的开始选项；准入逻辑再决定这些设置怎样影响当前或后续工作 |
| `additional_context` | 按来源名称保存附加上下文，与用户正文分别传递，供后续构造模型上下文时使用 |

*输出：M03 → 原提交方（准入结果，源码节选）*

这条返回先告诉提交方输入是否被接收，以及将如何处理；模型和工具的执行结果会在后续消息中返回。

```rust
pub enum TurnInputSubmission {
    Accepted,
    Started {
        turn_id: String,
        root_turn_id: String,
    },
    Steered {
        turn_id: String,
        root_turn_id: String,
    },
    NotSubmitted { reason: NotSubmittedReason },
}
```

[TurnInputSubmission 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/turn_input.rs#L322-L341)。

`Started` 表示已开始新一轮任务；`Steered` 表示输入已交给正在执行的轮次；`NotSubmitted` 表示这次没有按请求提交。`Accepted` 用于相应的代理后续输入路径，表示输入已被接收，但不保证创建新的轮次 ID。这些状态描述输入的接收方式，最终回答要继续等待执行事件。

**链路 2：普通任务执行与事件上报**

数据方向：执行材料为 M03 → M04；执行事件为 M04 → M03 → M02。

*输出：M03 → M04（执行材料）*

普通任务通过准入后，会话将输入集合和 `TurnContext` 交给 `RegularTask` 执行。轮次和步骤上下文的定义见 M04。

*输入：M04 → M03（执行过程与终态）*

M04 执行过程中产生的事件经会话返回，再通过线程事件通道交给 App Server。

*输出：M03 → M02（执行事件，源码节选）*

```rust
pub struct Event {
    pub id: String,
    pub msg: EventMsg,
}
```

[Event 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/protocol.rs#L1549-L1554)。

执行期间，`Event.msg` 使用不同的 `EventMsg` 分支报告文字、工具状态、审批请求和轮次结束状态，M02 再将它们转换成客户端协议消息。准入回执回答“输入是否被接收”，执行事件继续回答“任务进展如何、最后怎样结束”[turn_input.rs:315](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/turn_input.rs#L315-L340)、[protocol.rs:1547](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/protocol.rs#L1547-L1567)。

**内部状态与接口**

*会话状态与内部提交队列（源码节选）*

`Session` 保存正在执行的会话状态，`SessionServices` 保存它使用的共享服务；两者都是进程内对象。

用户附件解析完成后，内部队列使用 `ResolvedUserInput` 保存解析后的输入；中断和审批决定等操作则通过 `Op` 进入会话。下面的对象负责在进程内排队提交，并将处理结果对应回提交方。

```rust
pub(crate) struct Submission {
    pub id: String,
    pub op: SubmissionOp,
}

pub(crate) enum SubmissionOp {
    Protocol(Box<Op>),
    TurnInput {
        request: Box<TurnInputRequest<ResolvedUserInput>>,
        mode: TurnInputMode,
        reply: oneshot::Sender<CodexResult<TurnInputSubmission>>,
    },
}
```

[Submission 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/submission.rs#L59-L72)、[SubmissionOp 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/submission.rs#L15-L22)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `Submission.id`、`op` | 前者关联这次提交，后者保存实际操作；完整结构还包含跟踪、来源和运行控制信息 |
| `SubmissionOp::TurnInput.reply` | 一次性返回接收结果的通道，说明是否启动、steer 或未提交；它返回时，整轮任务可能仍未结束 |
| `SubmissionOp::Protocol` | 保存 `Op` 控制命令，例如中断或审批决定，由会话分派给相应的控制逻辑 |

##### 1.2.1.4 M04 轮次执行

M04 负责把一轮任务执行下去：调用模型读取响应，需要使用工具时交给工具模块，再将工具结果加入上下文，继续调用模型。这里把一次模型请求及其响应处理称为一次采样；是否继续采样，取决于当前轮次状态和剩余工作。

**子模块怎样分工**

| 子模块与代码名称 | 负责的工作 | 持有或使用的数据 |
| --- | --- | --- |
| `RegularTask` | 接收普通任务，完成执行前准备，再进入轮次循环 | 使用会话、轮次上下文、输入集合和取消令牌 |
| `run_turn` | 发起采样、读取模型响应、安排工具反馈，并判断继续执行还是结束 | 使用当前输入、历史、采样结果和待处理工作 |
| `TurnContext` | 保存本轮标识、配置、后续步骤设置和结束时需要报告的错误 | 在整个 turn 期间使用，让后续 step 读取更新后的设置 |
| `StepContext` | 保存一次采样及相关工具执行使用的设置、环境、MCP 绑定和工具路由 | 工具沿用发出调用时的这组引用，使实际执行能力与当时向模型声明的能力一致 |

**内部处理逻辑**

1. `RegularTask` 接收输入，完成普通任务开始时的准备，再进入 `run_turn`。轮次先按条件准备指令，或压缩需要携带的历史。
2. 每次调用模型前，Core 根据当前设置和环境构造 `StepContext`，再将指令、历史和工具声明整理为 `Prompt`。
3. 轮次调用 M05 请求模型，读取返回的文字增量和已完成条目。普通消息进入历史记录和事件上报流程；工具调用条目则交给 M06 执行。
4. 工具可以异步运行。执行完成后，结果与相关标注一起写入会话历史，供后续模型请求使用。
5. 一次采样结束后，轮次检查模型是否要求后续工作、是否还有待处理输入，再决定继续采样还是结束。停止 Hooks、取消和错误也会影响这一决定[regular.rs:30](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tasks/regular.rs#L30-L86)、[turn.rs:215](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L215-L254)、[turn.rs:3018](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3018-L3055)、[stream_events_utils.rs:350](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L350-L420)、[turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)、[turn.rs:704](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L704-L728)。

**链路 1：承接任务与回报执行状态**

数据方向：M03 → M04 → M03。

*输入：M03 → M04（本轮输入与上下文）*

M03 交入本轮需要处理的输入和上下文。输入定义见 M03，轮次上下文定义见本模块的内部状态说明。

*输出：M04 → M03（过程和终态事件）*

执行进度和轮次结束状态通过 M03 的事件通道返回给上层。

**链路 2：模型采样**

数据方向：M04 → M05 → M04。

*输出：M04 → M05（采样材料，源码节选）*

M04 将本次调用模型需要的材料放入 `Prompt`，交给 M05 生成模型服务请求。

```rust
pub struct Prompt {
    pub input: Vec<ResponseItem>,
    pub(crate) tools: Arc<[ToolSpec]>,
    pub(crate) parallel_tool_calls: bool,
    pub base_instructions: BaseInstructions,
    pub output_schema: Option<Value>,
    pub output_schema_strict: bool,
}
```

[Prompt 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client_common.rs#L25-L47)。

`Prompt.input` 保存本次要发送的历史和上下文条目；`base_instructions` 保存基础指令；`tools` 列出模型当前可以调用的工具及其声明，并不代表这些工具已经开始执行。`parallel_tool_calls` 控制是否允许并行调用工具，`output_schema` 与 `output_schema_strict` 说明结构化输出要求。M05 据此生成实际请求，整个 `StepContext` 对象不会被直接发送给模型。

*输入：M05 → M04（模型响应事件）*

M05 通过 `ResponseEvent` 返回模型内容，类型定义见 M05。M04 逐步读取文字和响应条目，更新历史，并判断接下来需要执行什么。

**链路 3：工具调用与结果反馈**

数据方向：M04 → M06 → M04。

*输出：M04 → M06（工具调用）*

模型返回的工具调用条目被整理为 `ToolCall` 后交给 M06，调用定义见 M06。

*输入：M06 → M04（工具反馈）*

M06 返回工具反馈，后续可将其保存为 `ResponseItemEnvelope`。工具结果和这一封装的定义见 M06、M09；M04 将结果加入历史，再判断是否需要继续调用模型。

**内部状态与接口**

*轮次状态与步骤快照（源码节选）*

`TurnContext` 在整轮任务中保存运行信息；`StepContext` 则保存一次采样及相关工具执行使用的设置和能力引用。它们是进程内对象，用于让同一次采样与后续工具执行使用相对应的配置。

```rust
pub struct TurnContext {
    pub(crate) sub_id: String,
    pub config: Arc<Config>,
    pub(crate) initial_settings: Arc<ResolvedStepSettings>,
    pub(super) next_step_settings: ArcSwap<ResolvedStepSettings>,
    pub(crate) terminal_error: Arc<Mutex<Option<ErrorEvent>>>,
}

pub(crate) struct StepContext {
    pub(crate) turn: Arc<TurnContext>,
    pub(crate) turn_cancellation: CancellationToken,
    pub(crate) settings: Arc<ResolvedStepSettings>,
    pub(crate) environments: TurnEnvironmentSnapshot,
    pub(crate) mcp: Arc<McpBinding>,
    pub(crate) tool_router: Arc<ToolRouter>,
    pub(crate) loaded_agents_md: Option<Arc<LoadedAgentsMd>>,
}
```

[TurnContext 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn_context.rs#L346-L410)、[StepContext 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/step_context.rs#L28-L59)。

| 字段 | 解决的问题 |
| --- | --- |
| `TurnContext.sub_id` | 将本轮任务与它产生的事件、工具调用和结束状态对应起来 |
| `config`、`initial_settings`、`next_step_settings` | 分别保存轮次配置、创建轮次时的设置，以及后续步骤可以读取的设置；模型请求使用对应 step 保存下来的值 |
| `terminal_error` | 保存本轮结束时需要报告的错误；可以恢复的错误不必立即导致整轮任务结束 |
| `StepContext.turn`、`turn_cancellation` | 前者指向所属轮次，后者向这一轮相关工作传递取消信号 |
| `settings`、`environments` | 保存本次请求采用的设置和环境选择，供本次采样及相关工具执行使用 |
| `mcp`、`tool_router` | 保存本次声明和执行工具时使用的 MCP 绑定及工具路由 |
| `loaded_agents_md` | 保存与本次环境对应的指令加载结果；没有适用结果时，该值可以为空 |

*轮次函数的返回接口*

`run_turn` 的函数返回值是 `CodexResult<Option<String>>`。任务的进度和结束状态则主要通过事件返回：任务结束前后还会更新状态，并发送完成或中断事件。客户端读取这些事件，而不是直接取得该 Rust 返回值[client_common.rs:22](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client_common.rs#L22-L46)、[mod.rs:1040](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tasks/mod.rs#L1040-L1085)。

##### 1.2.1.5 M05 模型通信

M05 是模型通信职责，包含 Core 内的客户端实现，以及框外的 API 与传输组件。`ModelClient` 和 `ModelClientSession` 定义在 Core 的 `client.rs`；`codex-api`、`codex-client` 是配套 crate。它们共同将采样材料转换成请求，并将响应整理为轮次能够处理的事件。模型推理由外部服务完成。

**子模块怎样分工**

Core 内部实现：

| 子模块与代码名称 | 负责的工作 | 请求与响应怎样传递 |
| --- | --- | --- |
| `ModelClient` | 保存会话使用的服务配置、认证信息和连接状态 | 供轮次创建和使用模型通信会话 |
| `ModelClientSession` | 在一轮任务中组织多次模型请求，维护连接和路由状态 | 供轮次发起请求，并逐步读取响应流 |

框外配套组件：

| 子模块与代码名称 | 负责的工作 | 请求与响应怎样传递 |
| --- | --- | --- |
| `codex-api` | 按模型 API 生成请求，解析响应条目、用量和完成信息 | 将 API 数据转换成有明确类型的事件，交给 Core |
| `codex-client` | 收发网络数据，处理数据帧、重试及重试前的等待 | 为上层提供通用传输能力；具体调用应交给哪个工具实现，仍由工具模块处理 |

配套组件是程序调用的库代码。图中跨出 Core 外框的连线表示跨 crate 协作，访问外部模型服务的传输才由所选 HTTP／WebSocket 路径决定。[Core 使用 API 组件](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client.rs#L46-L76)、[API 使用通用传输](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-api/src/endpoint/responses.rs#L13-L44)。

**内部处理逻辑**

1. 接收 M04 提供的 `Prompt`、模型信息和采样设置，补齐模型选择、工具控制和请求元数据。
2. `open_model_response` 选择传输方式。当前 Responses 路径支持 WebSocket 和 HTTP，在满足回退条件时改用 HTTP。
3. 网络层读取数据，API 层从中解析文字增量、响应条目、用量和完成信息，再交给轮次。通信或 API 错误通过结果类型返回，由后续逻辑决定恢复还是报告失败。
4. 模型也可能返回工具调用条目。M05 先把条目交回 M04，再由 M04 转交 M06 执行；这一层本身不执行命令或 MCP 动作[client.rs:2719](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client.rs#L2719-L2767)、[API 适配][api-readme]、[通用传输][transport-readme]。

**链路 1：构造并发送模型请求**

数据方向：M04 → M05 的 Core 客户端 → M05 的 API／传输组件 → 外部模型服务。

*输入：M04 → M05（采样材料）*

M04 提供的 `Prompt`（定义见 M04）、模型信息和采样设置构成本次请求的输入。通信层补齐认证、路由和 API 所需信息后，再发送请求。

*输出：M05 → 外部模型服务（模型请求，源码节选）*

`ResponsesApiRequest` 展示 Responses 路径的一种请求结构，下面节选了理解请求内容所需的字段。

```rust
pub struct ResponsesApiRequest {
    pub model: String,
    pub stream: bool,
    pub input: Vec<ResponseItem>,
    pub tools: Option<ResponsesApiTools>,
    pub tool_choice: String,
    pub parallel_tool_calls: bool,
    pub reasoning: Option<Reasoning>,
}
```

[ResponsesApiRequest 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-api/src/common.rs#L325-L354)。

| 字段或分支 | 含义及与上下游的关系 |
| --- | --- |
| `model`、`reasoning` | 指定模型和推理设置，与 M04 提供的材料一起组成实际请求 |
| `input` | 保存实际发送给模型的条目，由本次提示输入转换而来 |
| `tools`、`tool_choice`、`parallel_tool_calls` | 分别说明模型可见的工具、选择工具的方式，以及是否允许并行调用；Core 负责把工具声明与实际可执行能力对应起来 |
| `stream` | 控制请求采用的响应方式；轮次通过返回的事件流逐步读取模型内容 |

WebSocket 还有自己的请求结构和连接状态，以上 `ResponsesApiRequest` 用于说明请求中的主要内容。通信层会从 Core 对象中整理所需数据，而不会原样发送服务对象和共享状态。

**链路 2：解析并回传模型响应**

数据方向：外部模型服务 → M05 的 API／传输组件 → Core 的模型客户端 → M04。

*输入：外部模型服务 → M05（线上响应）*

外部服务返回文字增量、响应条目、用量和完成信息等数据。网络层负责读取，API 层再判断每段数据表达什么。

*输出：M05 → M04（模型事件流，源码节选）*

M05 将解析后的结果作为 `ResponseEvent` 交给 M04。下面定义的是 Core 读取的事件；网络上传输的原始数据帧另有格式。

```rust
pub enum ResponseEvent {
    OutputItemDone(ResponseItem),
    Completed {
        response_id: String,
        token_usage: Option<TokenUsage>,
        end_turn: Option<bool>,
        // 其余字段省略。
    },
    OutputTextDelta(String),
}
```

[ResponseEvent 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-api/src/common.rs#L117-L173)。

| 字段或分支 | 含义及与上下游的关系 |
| --- | --- |
| `OutputTextDelta` | 本次新增的一段文字，可用于逐步显示或处理；它通常只是完整消息的一部分 |
| `OutputItemDone(ResponseItem)` | 表示一条模型响应条目已经完整返回，Core 可以根据类型记录消息或识别工具调用 |
| `Completed.response_id`、`token_usage`、`end_turn` | 分别提供响应标识、可选用量，以及模型服务是否明确结束这一响应轮的信号；Core 还需判断工具和其他任务是否已经处理完毕 |

*输出条目：M05 → M04（事件流中的工具调用条目，源码节选）*

`ResponseItem::FunctionCall` 是已完成响应条目可能携带的一种内容，M04 识别后将其交给 M06。

```rust
pub enum ResponseItem {
    FunctionCall {
        name: String,
        namespace: Option<String>,
        arguments: String,
        call_id: String,
        // 其余字段省略。
    },
}
```

[ResponseItem 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/models.rs#L1128-L1415)。

`name` 与可选的 `namespace` 指定调用哪个工具，`call_id` 用来对应本次调用及其反馈。`arguments` 此时仍是保存 JSON 的字符串，需要由 M06 路由到具体处理器后继续解析和验证。模型返回一次 `Completed` 后，Core 仍可能执行工具并再次请求模型，因此还要等待整轮任务的最终状态[stream_events_utils.rs:350](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L350-L420)、[turn.rs:704](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L704-L728)。


##### 1.2.1.6 M06 工具调用与控制

M06 将模型提出的工具调用交给具体实现，再把结果送回 M04，供后续采样使用。运行时先准备模型使用的工具信息，模型提出调用后再执行具体操作：工具定义告诉模型“有哪些工具、工具做什么、参数怎样填写”；执行器负责解析参数并执行动作；一次调用的数据则用工具名、调用 ID 和参数标明本次要做什么。

![图 4：工具信息与执行对象关系](assets/codex-tool-assembly.fireworks.png)

**图 4：工具信息与执行对象关系。** 四类来源汇入当前 Step 的工具计划，由步骤上下文持有；工具调用经协调、路由和注册表到达执行器，结果沿调用链返回。图中分别标注读取、持有、执行及返回关系，以及对象的生命周期。（图源：自绘，依据固定 commit 源码整理。）

图 4 上方解释工具信息从哪里来，中间解释如何构建并保存本步骤的工具计划，下方解释怎样执行模型提出的调用。紫色表示读取和构建，蓝色表示执行调用，绿色表示数据或结果返回，灰色虚线表示对象持有。图中的卡片表示代码职责和对象关系，不表示进程边界；Core 与配套 crate 的源码归属仍以图 2 为准。

###### 1.2.1.6.1 核心对象分别负责什么

| 代码对象 | 负责的工作 | 与相邻对象的关系 |
| --- | --- | --- |
| `ToolCallRuntime` | 协调本次采样产生的工具调用，包括并行或独占准入、取消、计时和结果反馈 | 持有 `Session` 和 `Arc<StepContext>`，使用该步骤保存的路由；自身不维护一份全局工具目录 |
| `ToolRouter` | 组织本步骤可供模型选择的工具定义，并把实际调用交给注册表 | 保存 `model_visible_specs: Arc<[ToolSpec]>`，直接持有 `registry: ToolRegistry` |
| `ToolRegistry` | 按工具名保存注册条目，分派时找到对应执行器并调用 | 保存 `IndexMap<ToolName, RegisteredTool>`；条目通过 `Arc<dyn CoreToolRuntime>` 引用执行器，还记录可见性、审查方式和可选的本步骤定义覆盖 |
| 具体工具执行器 | 将通用调用转成工具自己的操作，并返回结果 | 内置 Handler 执行本地能力；`McpHandler` 请求 MCP 服务；扩展通过 `ExtensionToolAdapter` 适配；`DynamicToolHandler` 将请求转交调用方 |
| `ToolOrchestrator` | 在适用的命令等路径中协调审批、沙箱选择、执行尝试与重试 | 由相应工具路径使用，不是所有工具调用都必须经过的统一层 |

持有关系为 `ToolCallRuntime → StepContext → ToolRouter → ToolRegistry → 执行器引用`。其中，`StepContext` 通过 `Arc<ToolRouter>` 共享路由；路由内部直接保存注册表；注册表再引用具体执行器。缓存可以让不同计划复用某个执行器或不可变定义，但每份工具计划仍有自己的注册表。[调用协调对象][parallel]、[路由对象][router]、[注册条目与注册表][registered-tool]、[步骤持有的路由][step]、[条件执行编排][orchestrator]。

M06 的路由、注册和调用协调代码定义在 Core。MCP 的连接、配置与绑定由框外的 `codex-mcp::McpRuntime` 等对象提供；Core 的处理器使用这些服务，并不意味着它们定义在 `codex-core` 内。[会话服务][services]、[MCP runtime][mcp]。

###### 1.2.1.6.2 工具信息的来源、保存位置与读取过程

下面以工具计划构建过程为参照，分别说明“输入”从哪里来、“输出”交给谁。输入可能是声明、目录快照或执行器接口；程序内传递的 `Arc` 是共享引用，不表示把执行器代码传给模型。

| 来源 | 输入：来源 → 工具计划构建 | 保存位置 | 读取、适配与输出 |
| --- | --- | --- | --- |
| 内置工具 | Codex 实现代码 → 创建相应 Handler，并取得名称和工具定义 | `tools/handlers/...` 等源码随程序编译发布；运行时保存创建出的对象 | 调用 `tool_name()`、`spec()` 等接口取得信息，将执行器登记到当前 `ToolRegistry`；输出是注册条目及可用于模型请求的定义 |
| MCP 服务 | MCP 服务 → 发现得到的 `ToolInfo`；当前步骤再捕获相应 `McpBinding` | `McpBinding.tools` 保存目录快照；`SessionServices.mcp_handler_cache` 保存 Handler 缓存；`SharedMcpDefinitions` 保存可共享定义的弱引用索引 | 构建时读取 `binding.tools()`，将元数据与缓存匹配；匹配则复用 `Arc<McpHandler>`，不匹配则取得或创建定义及 Handler，再登记到当前注册表 |
| Rust 扩展 | 扩展注册的 `ToolContributor` → 当前状态下提供的工具执行器 | `ExtensionRegistry.tool_contributors` 保存工具提供者；相关数据保存在 Session、线程和 Step 的 `ExtensionData` 中 | 调用 `tools_for_step(...)`，传入这三层状态；返回的 `Arc<dyn ToolExecutor<...>>` 经 `ExtensionToolAdapter` 包装后登记 |
| 调用方声明的动态工具 | 调用方 → `DynamicToolSpec`；当前步骤读取已接受的线程声明 | 当前声明保存在 `SessionConfiguration.dynamic_tools`；需要持久保存时写入 `ThreadStore` 后端的线程历史 | `session.dynamic_tools()` 读取当前声明；构建代码创建 `DynamicToolHandler` 并登记。执行时 Handler 把请求转交调用方，等待返回结果 |

**内置工具：运行已编译的实现。** 以 `ExecCommandHandler` 为例，`tool_name()` 返回 `exec_command`，`spec()` 调用 `create_exec_command_tool(self.options)` 生成定义，并按执行方式和 TTY 等选项调整参数。因此工具定义能反映当前配置；这个过程不需要在每个 Step 重新读取 `.rs` 文件。[内置工具名称与定义][builtin-tool-definition]。

**MCP 工具：发现目录与读取快照是两个阶段。** MCP 客户端可通过 `list_tools` 获取名称、说明和输入 Schema，并形成 `ToolInfo`。它还携带服务身份、模型侧名称或命名空间、并行能力等信息。准备当前步骤时捕获的 `McpBinding` 保存对应目录和执行所需绑定；构建注册表时读取这份快照，并不要求每次都重新查询 MCP 服务。[MCP 工具发现][mcp-tools-discovery]、[ToolInfo 数据定义][mcp-tool-info]、[绑定与目录读取][mcp-tools-binding]。

`McpHandlerCache` 保存可复用的 Handler。匹配条件包含工具元数据和适用选项，元数据发生变化时会重建相应对象。`SharedMcpDefinitions` 使用 `Weak` 索引不可变定义，便于已有定义被其他使用方复用，又不靠这个索引永久保活对象。Handler 保存的是不可变工具定义，不会把连接或授权永久保存在定义里。真正执行时，Session 的 prepare_mcp_call 会按需刷新 MCP 状态，为这次调用取得 PreparedMcpCall；随后还会结合当前 Step 的绑定检查适用的调用上下文。这与构建计划时读取目录快照是两个阶段。[缓存与弱引用索引][mcp-tools-cache]、[单次 MCP 调用准备][mcp-call-preparation]、[调用上下文校验][mcp-call-context]。

**扩展工具：保存的是工具提供者，工具集合按当前状态取得。** `ExtensionRegistry` 保存已注册的 `ToolContributor`。构建当前计划时，Core 调用每个提供者的 `tools_for_step(...)`，传入 Session、线程和 Step 的扩展状态。提供者可以返回已有执行器，也可以根据本次状态生成执行器；适配层负责把这些实现接入 Core 的注册和调用接口。[扩展注册表][extension-tool-registry]、[提供者接口][extension-tool-contributor]、[按步骤获取][extension-tools-for-step]、[执行器适配与注册][extension-tool-adapter]。

**动态工具：保存声明，执行由调用方承接。** `DynamicToolSpec` 分为函数和命名空间两类。函数声明的 `name`、`description`、`input_schema` 分别给出名称、用途和输入格式，`defer_loading` 表示是否延迟加载；命名空间声明再包含其下的工具。声明中没有执行器代码，Core 根据声明创建转发用的 `DynamicToolHandler`。[动态工具声明与调用模型][dynamic-tool-model]、[Handler 构建与注册][dynamic-tool-registration]、[动态调用转发][dynamic-tool-handler]。

当前声明由 `session.dynamic_tools()` 从内存状态中读取。对有持久化句柄且允许更新的线程，`replace_dynamic_tools(...)` 先追加 `RolloutItem::DynamicToolsUpdated` 并刷新存储，成功后再替换当前内存声明。采用本地后端时，历史写入 Codex 数据目录 `sessions/` 下的 rollout JSONL，归档后可位于 `archived_sessions/`；其他后端不必使用本地文件。恢复线程时可以从历史取得声明，在当前配置未提供声明时恢复到运行状态，后续步骤继续读取内存。恢复的是工具声明，不是调用方程序或它的连接。[内存读取][dynamic-tool-state]、[历史恢复][dynamic-tool-restore]、[先保存后更新内存][dynamic-tool-update]、[存储接口][thread-store-interface]、[初始动态声明写入历史][dynamic-tool-rollout]、[本地目录布局][local-rollout-path]。

###### 1.2.1.6.3 当前步骤怎样构建并持有工具计划

运行时在模型使用这组工具之前构建当前工具计划。图 4 中的 `build_tool_router(...)` 是一次构建调用；它返回的 `ToolRouter` 才是后续保留的对象。

1. M04 准备当前 `StepContext` 时，取得本步骤的设置、模型信息、环境快照、MCP 绑定、扩展状态和动态工具声明，并进入工具构建流程。
2. `build_tool_router(...)` 创建新的 `ToolRegistry`，接入当前工具策略，然后依次登记适用的内置、MCP、扩展和动态工具。各来源在登记和后续整理时按配置、模型能力、功能开关及可见性等规则处理。
3. 完成注册和冲突检查后，构建代码从注册条目生成本次模型可见的工具定义，并应用相应的名称、命名空间和工具模式处理。由模型服务执行的 `hosted_specs` 还可以在这里单独合并，因此模型看到的工具定义不一定与本地注册条目逐项对应。
4. 构建过程将注册表和模型可见定义装入 `ToolRouter`，调用方再把路由保存在 `StepContext.tool_router: Arc<ToolRouter>` 中。本步骤的模型请求和关联工具调用据此使用同一份已准备的计划。

[构建入口与四类来源][tool-plan]、[路由整理与构造][tool-plan-finalize]、[模型可见定义的生成][tool-model-specs]、[准备并保存 StepContext][step-tool-plan]。

这条准备链路的数据方向是：**来源 → 构建代码 → 当前注册表与模型可见定义 → `ToolRouter` → `StepContext`**。模型得到的是工具定义；注册表和执行器留在运行时中，等待实际调用。

###### 1.2.1.6.4 工具执行与结果返回的数据链路

模型返回一条完整调用后，Core 才开始处理这一次具体操作。图 4 下方的执行顺序为：

1. M04 使用 `ToolRouter` 将响应条目中的工具名称、命名空间、调用 ID 和参数整理为 `ToolCall`，再交给 `ToolCallRuntime` 协调执行。
2. `ToolCallRuntime` 保留原 `StepContext`，检查当前调用的并行能力，按共享锁或排他锁等待执行资格，并传递取消信号。这里的并发控制作用于共享该运行时状态的调用，不是全进程唯一的工具锁。
3. 获准执行后，运行时调用该步骤的 `ToolRouter`；路由代码组合会话、步骤、调用和取消信息，形成 `ToolInvocation`，再交给它持有的 `ToolRegistry` 分派。
4. `ToolRegistry` 按工具名查找注册条目，经过适用的调用检查和 Hook，把调用交给具体执行器。处理器解析工具自己的参数，再执行本地操作、请求 MCP 服务，或等待扩展／调用方返回。命令等路径还会按条件使用 `ToolOrchestrator`。
5. 结果或错误沿执行器 → 注册表 → 路由 → 调用运行时返回。成功得到的工具结果通过 `ToolOutput` 转成相应模型输入条目，再整理为可记录的反馈，交回 M04；后续是否再次采样，由轮次执行逻辑决定。

[调用识别][stream-tool]、[并行准入与分派][parallel]、[路由与注册表调用][router]、[注册表分派][registry]、[结果转回轮次][tool-feedback]。

下面沿这条链路分别定义输入和输出。

数据方向：M04 → M06 的 Core 工具实现 → M07 或框外 `McpRuntime` → 执行目标／MCP 服务；结果沿相应路径返回 M06，再交给 M04。

*输入：M04 → M06（工具调用，源码节选）*

`ToolCall` 保存要调用的工具及这次调用的数据，`ToolPayload` 进一步说明参数采用哪种形式。

```rust
pub struct ToolCall {
    pub tool_name: ToolName,
    pub call_id: String,
    pub payload: ToolPayload,
    pub encrypted_function_args: Option<Vec<String>>,
    pub native_call: Option<Arc<ResponseItem>>,
}

pub enum ToolPayload {
    Function { arguments: String },
    ToolSearch { arguments: SearchToolCallParams },
    Custom { input: String },
}
```

[ToolCall 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/router.rs#L49-L56)、[ToolPayload 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tools/src/tool_payload.rs#L7-L11)。

| 字段或结构 | 含义及使用方式 |
| --- | --- |
| `tool_name`、`call_id` | 前者指定调用哪个工具，后者标识这一次调用；同一工具被多次调用时，每次仍有独立 ID |
| `ToolPayload` | 区分普通函数参数、工具搜索参数和自定义工具输入，处理器按自己支持的形式读取内容 |
| `native_call`、`encrypted_function_args` | 保存原始调用或加密参数，供相应的原生审查和执行流程使用；普通调用主要使用工具名称、调用 ID 和参数内容 |

*输出：M06 → M07／外部 MCP 服务（执行操作）*

命令和文件操作交给 M07 的相应接口；MCP 调用由 Core 中的处理器准备上下文并调用 `McpRuntime`，再经相应 MCP 连接向外部服务发送工具名、JSON 参数和适用元数据。进程参数的定义见 M07，MCP 结果的定义见本节末尾。

*输入：M07／外部 MCP 服务 → M06（操作结果）*

M07 返回进程输出、状态或文件操作结果；外部 MCP 服务返回它的工具结果。具体工具先处理这些结果，M06 再将其整理成 M04 能够使用的反馈。相关模型见 M07 和本节末尾。

*输出：M06 → M04（工具反馈，源码节选）*

M06 将执行结果整理成模型可以读取的输入条目，再交回 M04，供后续采样使用。

```rust
pub struct FunctionToolOutput {
    pub body: Vec<FunctionCallOutputContentItem>,
    pub success: Option<bool>,
    pub post_tool_use_response: Option<JsonValue>,
}
```

[FunctionToolOutput 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/context.rs#L308-L312)。

`FunctionToolOutput` 是一种具体工具结果：`body` 保存模型可以看到的内容，`success` 可选地说明是否成功，`post_tool_use_response` 供相应的后置 Hook 使用。

###### 1.2.1.6.5 条件审批与执行放行

数据方向：审批需求为 M06 → M03 → M02 → M01；决定为 M01 → M02 → M03 → M06。

*输出：M06 → M03（适用动作的审批需求）*

如果某项工具操作需要审批，执行会先暂停等待。会话和 App Server 将待审动作交给客户端，由用户作出决定。是否进入这一步，取决于具体工具和策略。

*输入：M03 → M06（Core 审批决定，源码节选）*

客户端答复后，会话根据关联信息把审批决定送回原先等待中的动作。

```rust
pub enum ReviewDecision {
    Approved,
    ApprovedForSession,
    Denied { rejection: String },
    TimedOut,
    Abort,
}
```

[ReviewDecision 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/protocol.rs#L4590-L4625)。

`ReviewDecision` 表示 Core 收到的审批决定。批准后，工具还需要继续执行；会话内批准也可能影响后续适用请求。`Denied { rejection }` 表示拒绝当前动作，并给出原因；超时和 `Abort` 分别按对应逻辑处理。App Server 的协议答复要先转换为这种决定，再找到并唤醒等待中的动作[mod.rs:3347](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L3347-L3395)、[bespoke_event_handling.rs:811](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L811-L855)、[bespoke_event_handling.rs:2194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)、[handlers.rs:834](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/handlers.rs#L834-L841)。

###### 1.2.1.6.6 对象生命周期与内部接口

工具信息、当前步骤的计划和单次调用数据分别由不同对象持有，存活范围也不同：

| 对象或数据 | 何时产生或取得 | 生命周期与复用范围 |
| --- | --- | --- |
| 内置实现、扩展提供者与共享定义 | 程序发布或运行时装配时建立；共享定义也可按需创建 | 可跨多个 Step 使用；是否共享取决于其实际持有者，不据此推断全进程只有一份 |
| `McpBinding`、`McpHandlerCache` | 当前步骤捕获绑定；Session 服务保存 Handler 缓存 | 绑定可被兼容步骤共享，缓存可在同一 Session 的多个 Step 间复用；弱引用索引本身不延长定义的强引用寿命 |
| `ToolRouter` 与 `ToolRegistry` | 准备当前 Step 的工具计划时构建 | `StepContext` 用 `Arc` 持有路由，路由直接持有注册表；注册表不是全局单例。注册条目可继续引用缓存或共享的执行器 |
| `ToolCallRuntime` | `run_sampling_request` 中、重试循环之前创建 | 用于这次采样请求的工具协调，重试期间复用；克隆共享其并发控制状态，并继续保留相应 Session 和 StepContext |
| `ToolCall`、`ToolInvocation`、参数与结果 | 为每一次具体工具调用生成或组装 | 按调用 ID 关联；同一工具被再次调用仍有新的调用数据。执行器对象可以复用这些调用各自独立的数据 |
| 持久化的动态工具声明 | 接受线程声明或持久更新时写入历史 | 在采用持久后端时可跨 Session 或进程重启恢复；内存后端和未持久化状态不具备这一保证 |

[步骤持有关系][step]、[注册表持有的执行器][registered-tool]、[采样请求中创建调用运行时][tool-execution-lifetime]、[MCP 缓存][mcp-tools-cache]、[动态工具持久更新][dynamic-tool-update]。

表中的生命周期说明对象在哪段工作中使用；实际释放时间还取决于是否仍有引用。尚未完成的异步调用可能继续持有 `Arc<StepContext>` 或路由引用；注册表释放时也只是释放它持有的引用，其他缓存仍可保留同一个执行器。MCP 连接、环境服务等依赖按各自持有关系管理。

*调用与会话、步骤的绑定（源码节选）*

工具分派代码组装 `ToolInvocation`，将调用连同会话、步骤信息和取消控制一起交给具体执行器。

```rust
pub struct ToolInvocation {
    pub session: Arc<Session>,
    pub(crate) step_context: Arc<StepContext>,
    pub cancellation_token: CancellationToken,
    pub call_id: String,
    pub tool_name: ToolName,
    pub payload: ToolPayload,
}
```

[ToolInvocation 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/context.rs#L112-L127)。

| 字段或结构 | 含义及使用方式 |
| --- | --- |
| `ToolInvocation.session`、`step_context` | 分别指向所属会话和本次步骤，执行器由此取得对应的环境、工具和策略 |
| `cancellation_token` | 向本次调用启动的异步工作传递取消信号；取消会进入相应处理流程，不能当作成功返回空结果 |

*工具结果转换接口（源码节选）*

```rust
pub trait ToolOutput: Send {
    fn to_response_item(&self, call_id: &str, payload: &ToolPayload) -> ResponseInputItem;
}
```

[ToolOutput 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tools/src/tool_output.rs#L13-L86)。

`ToolOutput` 规定工具结果需要提供的接口，各种工具可以使用自己的具体结果结构。

`to_response_item` 根据调用 ID 和参数形式，将工具结果转换为 `ResponseInputItem`；调用运行时再将其整理为 `ResponseItemEnvelope` 等可记录到历史中的结果。

##### 1.2.1.7 M07 执行环境

M07 为工具提供进程、文件等执行能力，并确定这些操作在哪个环境中完成。Core 和工具处理器决定要做什么，M07 使用所选环境的接口执行操作，再将结果返回工具层。

图中五个代码实体都定义在 `exec-server` 目录，对应 `codex-exec-server` crate，因此位于 Core 源码边界之外。Core 中还有环境选择、快照和命令执行协调代码；它们调用这里的接口，不会使这些接口类型变成 Core 自身定义的模块。crate 名称中的“server”也不能用来推断每次调用都跨进程。[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/Cargo.toml#L1-L16)、[环境实现][environment]。

**子模块怎样分工**

| 子模块与代码名称 | 负责的工作 | 上层怎样使用 |
| --- | --- | --- |
| `EnvironmentManager` | 管理可用环境、默认选择及环境状态 | 上层按需选择环境，而不必把所有操作都固定在当前机器上执行 |
| `Environment` | 汇集一个环境的进程、文件系统、网络接口及相关信息 | 选择环境后，上层使用该环境提供的一组配套接口 |
| `ExecBackend` | 提供启动进程等能力的共同接口 | 工具处理器通过它取得运行中进程的操作句柄 |
| `LocalProcess` | 在本地启动和管理进程 | 负责本地进程启动、输出读取以及运行和结束时的处理 |
| `RemoteProcess` | 通过远程执行服务操作进程 | 处理远程消息、句柄和连接状态；Core 的轮次循环仍在原来的运行时中执行 |

**内部处理逻辑**

1. 工具根据当前步骤选择环境，并准备实际操作。以 Unified Exec 使用环境后端的调用为例，命令、工作目录和适用限制会转换成后端能够接收的参数。
2. 环境中的 `ExecBackend::start` 接收参数，再由本地或远程实现启动目标进程，返回可继续读取、写入或控制的进程对象。
3. 进程运行时，工具通过对应接口读取输出和状态。进程退出后，输出流仍可能尚未完全结束，工具需要分别处理这两个信号，再整理结果。
4. 文件操作使用环境的文件系统接口。本地实现可以直接读写文件，远程实现再通过相应连接传输操作。因此，图 2 中跨越执行目标边界的操作，既可能是本地调用，也可能涉及 IPC[environment.rs:700](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/environment.rs#L700-L717)、[process_manager.rs:218](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/unified_exec/process_manager.rs#L218-L251)、[process_manager.rs:1375](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/unified_exec/process_manager.rs#L1375-L1402)、[process.rs:43](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L43-L61)。

**链路 1：进程启动与运行反馈**

数据方向：M06 → M07 → 实际执行目标 → M07 → M06。

*输入：M06 → M07（进程启动参数，源码节选）*

下面的 `ExecParams` 定义在 exec-server 协议中，供环境后端启动进程使用。Core 中还有一个同名结构，阅读时需要根据所在模块区分。

```rust
pub struct ExecParams {
    pub process_id: ProcessId,
    pub argv: Vec<String>,
    pub cwd: PathUri,
    pub env_policy: Option<ExecEnvPolicy>,
    pub env: HashMap<String, String>,
    pub tty: bool,
    pub sandbox: Option<FileSystemSandboxContext>,
}
```

[ExecParams 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server-protocol/src/protocol.rs#L380-L418)。

| 字段或结果 | 含义及使用方式 |
| --- | --- |
| `process_id` | 用于在当前连接或会话中找到进程的逻辑标识，与操作系统 PID 不同 |
| `argv` | 按顺序保存程序及其参数，由工具调用流程准备好后交给后端 |
| `cwd: PathUri` | 指定执行端的工作目录，需要按执行端的路径规则解释 |
| `env_policy`、`env` | 前者规定环境变量策略，后者提供显式变量设置，共同决定进程使用的环境变量 |
| `tty`、`sandbox` | 分别指定终端模式和期望使用的文件系统沙箱设置；具体限制由选定的后端实现落实 |

*输出：M07 → M06（启动句柄、远程回执与运行事件，源码节选）*

启动成功后，后端先返回可操作的进程对象或启动回执；进程继续运行时，再提供输出和状态。结果先返回 M06，由工具整理成后续反馈。

```rust
pub struct StartedExecProcess {
    pub process: Arc<dyn ExecProcess>,
    pub sandbox_type: Option<SandboxType>,
}

pub struct ExecResponse {
    pub process_id: ProcessId,
    pub sandbox_type: Option<ProcessSandboxType>,
}

pub enum ExecProcessEvent {
    Output(ProcessOutputChunk),
    Exited {
        seq: u64,
        exit_code: i32,
        sandbox_denied: Option<bool>,
    },
    Closed {
        seq: u64,
    },
    Failed(String),
}
```

[StartedExecProcess 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L21-L25)、[ExecResponse 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server-protocol/src/protocol.rs#L536-L542)、[ExecProcessEvent 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L51-L62)。

| 字段或结果 | 含义及使用方式 |
| --- | --- |
| `StartedExecProcess.process` | 当前进程内可调用的进程对象句柄；使用远程执行时，这个 Rust 对象本身不会被发送到另一进程 |
| `ExecResponse` | 远程进程启动后的回执，包含逻辑 ID 和沙箱类型；命令的实际输出还需要继续读取 |
| `Output`、`Exited`、`Closed`、`Failed` | 分别报告收到输出、进程退出、输出流关闭和运行会话失败，工具据此整理执行反馈 |

**链路 2：文件读取**

数据方向：文件操作调用方 → M07 → 实际执行目标 → M07 → 原调用方。

*输入：文件操作调用方 → M07（读取参数）*

调用方通过文件系统接口提供要读取的路径、读取选项，以及可选的沙箱上下文。

*输出：M07 → 文件操作调用方（读取结果）*

接口异步返回读取结果：成功时得到字节数组 `Vec<u8>`，失败时返回相应错误。调用方再决定如何将字节解码成文本或显示出来。

**内部状态与接口**

*进程启动接口（源码节选）*

`ExecBackend::start` 接收进程启动参数，异步返回启动结果。本地实现直接启动进程，远程实现向执行服务发送请求。

```rust
pub trait ExecBackend: Send + Sync {
    fn start(&self, params: ExecParams) -> ExecBackendFuture<'_>;
}
```

[ExecBackend 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L223-L249)。

*文件读取接口（源码节选）*

```rust
pub trait ExecutorFileSystem: Send + Sync {
    fn read_file<'a>(
        &'a self,
        path: &'a PathUri,
        options: ReadFileOptions,
        sandbox: Option<&'a FileSystemSandboxContext>,
    ) -> ExecutorFileSystemFuture<'a, Vec<u8>>;
}
```

[ExecutorFileSystem 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/file-system/src/lib.rs#L621-L747)。

这个文件接口没有规定一个涵盖所有操作的统一 JSON 请求对象，远程实现自行处理所需消息。进程启动和文件读取都是工具操作的一部分，结果仍需经 M06 返回 M04[process.rs:220](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L220-L252)、[exec.rs:97](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/exec.rs#L97-L112)。

##### 1.2.1.8 M08 上下文准备

M08 是 Core 内部的上下文准备职责，负责取得适用指令、管理对话历史，并在需要时压缩后续携带的内容。图 2 将这部分放进 Core 框内，与 M04 轮次执行共同完成模型请求的准备。

配置、技能、插件和记忆组件在图中另列为“上下文材料与能力来源”。这些组件分别提供设置、能力快照或记忆材料，部分组件还负责后台维护。这个中文分组用于说明依赖关系，没有对应的统一代码模块，也不代表独立服务或进程。

**子模块怎样分工**

Core 内部的 M08 包含以下代码实体：

| 子模块与代码名称 | 负责的工作 | 怎样影响后续模型请求 |
| --- | --- | --- |
| `AgentsMdManager` | 加载用户、线程和项目指令，并保留当前读取结果 | 为当前环境提供适用的 `LoadedAgentsMd`，同时记录指令来自哪里 |
| `ContextManager` | 管理当前对话的模型历史、保留事实和版本信息 | 供采样准备及其他使用方读取当前历史 |
| `compact` | 在适用的本地压缩流程中缩短后续携带的历史 | 减少后续模型请求的上下文内容，不重新执行历史中的工具 |
| `compact_remote_v2` | 发起远端压缩请求，并接收压缩结果 | 在适用条件下更新后续上下文；所需通信由该内部流程处理 |

材料和能力来源由以下组件提供；它们与 M08 协作，也可被其他运行时逻辑直接使用：

| 子模块与代码名称 | 负责的工作 | 怎样影响后续模型请求 |
| --- | --- | --- |
| `codex_config::loader` | 读取各层配置和管理约束，并保留每项配置的来源 | 据此确定模型、工作目录和能力设置，同时遵守管理限制 |
| `HostSkillsService` | 查找和加载适用技能的信息，记录相应文件来源 | 先提供技能快照，实际采用某项技能时再读取需要的正文 |
| `PluginsManager` | 管理插件配置、发现结果及相关信息 | 为本次可用能力和插件策略提供材料；插件的作用不限于增加提示词 |
| `codex-memories-read` | 读取并注入适用记忆，解析使用到的引用 | 将记忆内容及其引用信息提供给当前任务 |
| `codex-memories-write` | 按条件生成和维护记忆 | 保存之后可以复用的资料，不要求每次模型请求都同步生成记忆 |
| `codex-memories-extension` | 将记忆工具和扩展能力接入运行时 | 根据配置提供相应能力，供任务执行时使用 |

Core 的模块入口直接声明了指令管理、历史管理和压缩模块；请求组装函数位于轮次执行代码中。[Core 模块入口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/lib.rs#L33-L105)、[指令管理声明](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/lib.rs#L224)、[请求组装](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L1897-L1933)。

**内部处理逻辑**

1. 启动或刷新配置时，加载器按优先顺序读取各层设置，并结合管理约束确定最终配置。`Config` 保留配置来源，供后续解释某个值来自哪里，以及它受到哪些限制。
2. 准备模型请求时，Core 的 `AgentsMdManager` 取得适用指令；技能、插件等来源组件按当前目录、环境和配置提供可用信息。已加载的材料可以复用，采样时按需要刷新。
3. Core 的 `ContextManager` 维护模型历史，供 M04 的采样准备读取。M04 内的 `build_prompt` 再将准备好的输入、基础指令与步骤中的工具定义等组织成 `Prompt`；上下文准备和轮次执行属于同一运行时内相互配合的职责。
4. 上下文过长时，Core 按条件执行压缩；记忆服务则按各自条件读取或维护记忆。压缩用来控制当前模型上下文长度，跨会话记忆用于之后复用资料，两者用途不同。
5. 当前请求采用的环境、MCP 绑定、路由和指令最终保存在 `StepContext` 中，相关工具沿用与这次采样相对应的材料[mod.rs:141](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/config/src/loader/mod.rs#L141-L165)、[agents_md_manager.rs:163](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agents_md_manager.rs#L163-L178)、[host_service.rs:117](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/skills/src/host_service.rs#L117-L140)、[history.rs:105](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/context_manager/history.rs#L105-L130)、[history.rs:347](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/context_manager/history.rs#L347-L357)、[step_context.rs:25](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/step_context.rs#L25-L59)、[压缩][compact]、[记忆模块][memories]。

**链路 1：加载配置并取得适用指令**

数据方向：配置来源 → 配置加载与 Core 配置构造 → 会话／轮次；当前环境／指令文件 → M08（Core 内部）→ M04。

*输入：配置来源 → 配置加载器；当前目录、环境及会话信息 → M08 的指令管理*

配置加载器读取各层设置、覆盖值和管理约束，Core 的配置构造逻辑据此形成 `Config`。`AgentsMdManager` 根据当前环境取得用户、线程和项目指令。两条路径分别处理配置和指令，再把结果交给会话和轮次。

*输出：配置构造 → 会话／轮次（`Config`）；M08 指令管理 → M04（`LoadedAgentsMd`，源码节选）*

`Config` 和 `LoadedAgentsMd` 先供会话、轮次及步骤准备使用，M04 再把本次需要的材料组合成 `Prompt`。

```rust
pub struct Config {
    pub config_layer_stack: ConfigLayerStack,
    pub model: Option<String>,
    pub service_tier: Option<String>,
    pub model_context_window: Option<i64>,
    pub cwd: AbsolutePathBuf,
}

pub struct LoadedAgentsMd {
    pub(crate) user_instructions: Option<Instructions>,
    pub(crate) thread_instructions: Option<Instructions>,
    entries: Vec<InstructionEntry>,
}
```

[Config 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/config/mod.rs#L642-L1252)、[LoadedAgentsMd 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agents_md.rs#L308-L317)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `Config.config_layer_stack` | 保留最终配置采用了哪些配置层，以及需要遵守哪些约束 |
| `model`、`service_tier`、`model_context_window`、`cwd` | 保存模型选择、服务级别、上下文窗口和工作目录等设置；本次采样还会使用对应 step 解析后的结果 |
| `LoadedAgentsMd` | 分别保存用户指令、线程指令和按顺序加载的项目指令条目，使后续处理仍能区分指令来源 |

**链路 2：发现和加载技能信息**

数据方向：当前环境与配置 → `HostSkillsService` → Core 中的技能使用方／上下文准备。

*输入：Core 中的调用方 → 技能服务（发现或加载所需的环境与配置）*

调用方按当前目录、环境和配置取得适用技能；技能使用方直接调用相应接口，图中的 M08 表示上下文准备职责。

*输出：`HostSkillsService` → 技能使用方（发现与加载快照，源码节选）*

技能服务先返回当前发现和加载到的技能信息；采用某项技能后，再继续读取它需要的正文。

```rust
pub struct HostSkillsSnapshot {
    outcome: Arc<SkillLoadOutcome>,
}

pub struct SkillLoadOutcome {
    pub skills: Vec<SkillMetadata>,
    pub errors: Vec<SkillError>,
    pub disabled_paths: HashSet<PathUri>,
}
```

[HostSkillsSnapshot 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/skills/src/host_snapshot.rs#L11-L13)、[SkillLoadOutcome 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/skills/src/host_outcome.rs#L24-L35)。

`HostSkillsSnapshot` 共享一份 `SkillLoadOutcome`。其中，`skills` 列出已发现技能的元数据，`errors` 保存发现或加载问题，`disabled_paths` 记录被禁用的位置。发现技能只是得到可用信息，并不表示所有技能正文都已经发送给模型。

**链路 3：读取模型历史**

数据方向：M04 等历史使用方 → M08 的历史管理 → 原使用方；这条往返发生在 Core 内部。

*输入：历史消费者 → M08（历史读取调用）*

使用方取得历史快照后，可以调用方法查询版本，或按顺序读取条目。

*输出：M08 → 历史消费者／M04（历史条目与版本）*

`ConversationHistorySnapshot` 提供只读的历史访问接口。

`items()` 按会话顺序返回条目；`history_version()` 说明这份历史快照对应的版本；`user_message_revision()` 另行记录用户消息及其重置情况。这些信息帮助调用方一致地读取历史。采样准备再从中生成实际发送给模型的内容，管理器对象和全部存储记录不会原样发送。准备好的上下文沿图中的 Core 内部 S1 关系供 M04 使用[client_common.rs:22](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client_common.rs#L22-L46)。

压缩也是 Core 内部的条件分支：M04 的执行流程根据上下文情况触发 `compact` 或 `compact_remote_v2`，将压缩结果用于后续采样。图 2 的 S1 概括上下文供给，没有展开每个内部函数调用。记忆写入则按其自身条件维护可复用资料，不属于每次采样必须等待的串行步骤。

**内部状态与依赖接口**

*配置层与管理约束（源码节选）*

`ConfigLayerStack` 属于配置依赖中的状态，保存配置来源、各层优先顺序和管理约束，供配置构造和来源解释使用；它不是 M08 新增的一份独立配置。

```rust
pub struct ConfigLayerStack {
    layers: Vec<ConfigLayerEntry>,
    requirements: ConfigRequirements,
    startup_warnings: Option<Vec<String>>,
}
```

[ConfigLayerStack 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/config/src/state.rs#L251-L286)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `ConfigLayerStack.layers` | 按优先级从低到高保存配置层，后面的适用值可以覆盖前面的值 |
| `requirements` | 保存最终配置必须满足的约束，合并配置时仍需检查这些限制 |
| `startup_warnings` | 保存加载配置时发现的警告；这个可选值还用于区分相应检查是否已执行 |

*历史快照的只读接口（源码节选）*

```rust
pub trait ConversationHistorySnapshot: Send + Sync {
    fn history_version(&self) -> u64;
    fn user_message_revision(&self) -> u64;
    fn items(&self) -> Box<dyn Iterator<Item = &ResponseItem> + Send + '_>;
}
```

[ConversationHistorySnapshot 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/capabilities/conversation_history.rs#L10-L72)。


##### 1.2.1.9 M09 线程存储与恢复

M09 保存对话资料，并提供之后读取或重建状态所需的数据。活动的 `Session` 管理当前正在运行的会话，存储中的记录则为后续恢复保留，两者的生命周期不同。

图中存储接口和实现分别位于 `thread-store`、`rollout` 与 `state` 等配套 crate，保留在 Core 框外。Core 的会话持有相关句柄并调用它们；图中的存储组不代表一个单独数据库服务进程。[会话持有的存储引用][services]。

**子模块怎样分工**

| 子模块与代码名称 | 负责的工作 | 怎样与其他组件配合 |
| --- | --- | --- |
| `LiveThread` | 组织活动线程的历史追加、存储策略和元数据同步 | Session 通过它更新当前线程需要持久保存的资料 |
| `ThreadStore` | 提供创建线程、读写历史、恢复数据和处理元数据的共同接口 | 上层按同一套接口操作，具体后端决定资料怎样保存 |
| `LocalThreadStore` | 将本地历史记录和索引能力接入存储接口 | 结合本地历史文件和可用的状态数据库完成存储操作 |
| `RolloutRecorder` | 将整理好的 rollout 记录写入历史文件 | 按历史记录的类型和保存策略写入，不逐条照存所有网络数据帧 |
| `StateRuntime` | 管理可用的 SQLite 元数据，并提供查询能力 | 保存线程元数据及相关状态；活动 Core 会话仍由运行时管理 |

**内部处理逻辑**

1. 用户输入、模型条目、工具反馈和适用状态先被整理成历史记录。模型内容与 harness（管理上下文、模型调用、工具反馈和审批的运行系统）自己记录的元信息分别保存。
2. 活动线程追加记录时，`LiveThread` 让后端按持久化策略处理条目，再同步相应线程元数据。因此，有些实时事件可能不会按原样逐条写入文件。
3. 读取资料时，调用方说明是否需要历史、是否允许读取已归档线程。后端按请求返回元数据，也可以附带历史或供恢复使用的模型上下文。
4. 需要从存储重建运行时的冷恢复流程中，M02 可以先读取 M09，准备历史，再创建 M03 中对应线程的运行对象；活动历史写入对象通过 `LiveThread::resume` 恢复。已有活动线程也可能直接复用，具体分支见 1.2.2.4。
5. 恢复完成后，新输入仍按普通轮次流程执行，产生的新记录继续追加。已有历史用于重建上下文，其中的命令不会因为恢复而重新执行[live_thread.rs:241](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/live_thread.rs#L241-L267)、[live_thread.rs:194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/live_thread.rs#L194-L222)、[thread_processor.rs:4134](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L4134-L4178)、[thread_processor.rs:5126](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L5126-L5164)、[thread_processor.rs:4484](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L4484-L4505)。

**链路 1：追加活动线程历史**

数据方向：M03 活动会话 → M09 → 追加调用方。

*输入：M03 活动会话 → M09（历史追加请求，源码节选）*

```rust
pub struct AppendThreadItemsParams {
    pub thread_id: ThreadId,
    pub items: Vec<RolloutItem>,
}
```

[AppendThreadItemsParams 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/types.rs#L160-L168)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `AppendThreadItemsParams.thread_id`、`items` | 将这组按顺序排列的 rollout 记录追加到指定线程，后端再按实际持久化策略处理 |

*输出：M09 → 追加调用方（成功或错误）*

后端按保存策略处理追加请求，再返回成功或错误。返回结果具体意味着什么，见下方的存储接口说明。

**链路 2：读取线程与恢复上下文**

数据方向：M02／其他读取调用方 → M09 → 原调用方。

*输入：M02／其他读取调用方 → M09（线程读取请求，源码节选）*

```rust
pub struct ReadThreadParams {
    pub thread_id: ThreadId,
    pub include_archived: bool,
    pub include_history: bool,
}
```

[ReadThreadParams 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/types.rs#L294-L301)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `ReadThreadParams.include_archived`、`include_history` | 前者决定是否允许读取已归档线程，后者决定是否需要返回历史；只取得线程元数据，并不表示已读到完整历史 |

*输出：M09 → 读取或恢复调用方（线程视图与模型上下文，源码节选）*

读取接口按请求返回线程元数据及相应历史；恢复流程还可以取得 `StoredModelContext`，用于重建模型上下文。

```rust
pub struct StoredThread {
    pub thread_id: ThreadId,
    pub rollout_path: Option<PathBuf>,
    pub preview: String,
    pub history_mode: ThreadHistoryMode,
    pub history: Option<StoredThreadHistory>,
}

pub struct StoredModelContext {
    pub thread_id: ThreadId,
    pub items: Vec<RolloutItem>,
    pub revision: Option<String>,
}
```

[StoredThread 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/types.rs#L708-L791)、[StoredModelContext 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/types.rs#L197-L205)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `StoredThread` | 存储接口返回的线程信息，其中 `preview` 是预览，`history` 可以为空，`history_mode` 会影响读取和恢复方式 |
| `rollout_path` | 本地文件后端可提供的历史文件路径；该字段可以为空，其他后端不必提供本地文件 |
| `StoredModelContext.items` | 按顺序保存重建模型上下文所需的记录；它可能只是可恢复的一段历史后缀，而非全部历史 |
| `revision` | 当前进程复用数据时可参考的可选值，序列化时会跳过；它不是所有客户端共用的持久化版本协议 |

**内部状态与接口**

*写入与读取共用的存储内容模型（源码节选）*

下面的模型说明历史记录保存什么：追加记录时写入存储，读取或恢复时再交给调用方。

```rust
pub enum RolloutItem {
    SessionMeta(Box<SessionMetaLine>),
    ResponseItem(ResponseItemEnvelope),
    Compacted(Box<CompactedItem>),
    TurnContext(TurnContextItem),
    EventMsg(EventMsg),
}

pub struct ResponseItemEnvelope {
    pub item: ResponseItem,
    pub metadata: Option<CodexHarnessMetadata>,
}
```

[RolloutItem 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/history/src/lib.rs#L311-L332)、[ResponseItemEnvelope 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/history/src/lib.rs#L62-L65)。

`RolloutItem` 区分会话元数据、模型响应条目、压缩记录、轮次上下文和事件等记录类型。`ResponseItemEnvelope.item` 保存响应条目，`metadata` 保存 harness 元信息。模型输入、存储记录和客户端显示消息各有自己的组织方式，因此读取历史还需要整理和重建，不能只把客户端通知重新播放一遍。

*存储接口的结果与保证范围*

读写接口会返回成功或错误，但返回时数据是否已写入、是否已同步，以及能提供怎样的持久保存保证，由具体实现决定。某个函数返回 `Ok`，并不表示所有部署都具有相同的刷新、同步和恢复保证。图中的 S2 表示会话与存储之间的协作；启动时额外读取存储的调用，已在场景说明中标出[store.rs:225](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/store.rs#L225-L242)、[store.rs:80](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/store.rs#L80-L108)。

##### 1.2.1.10 M10 扩展接口与调度组件

M10 让扩展在准备上下文、处理线程状态或执行工具等时机参与任务，也可以在满足条件时安排后续工作。有些扩展只返回当前任务需要的材料；需要启动新任务的服务，则要向 M03 另外提交输入。

图中列出的扩展接口、Hooks、Goals 和 Queue 分别定义在 `ext/extension-api`、`hooks`、`ext/goal` 与 `ext/queue` 等独立 crate 中。Core 的装配和调用代码保留在 Core 内；共享服务保存扩展引用，扩展类型仍由原来的 crate 定义。

**子模块怎样分工**

| 子模块与代码名称 | 负责的工作 | 返回什么或怎样影响执行 |
| --- | --- | --- |
| `ExtensionRegistry` | 保存已加载的扩展，以及可以调用它们的位置 | Core 在准备上下文或处理线程状态时，通过注册表找到相应扩展 |
| `ContextContributor` | 为线程、轮次或世界状态提供对应的上下文 | 返回片段或相应数据，再由宿主程序组合到需要的位置 |
| `ThreadLifecycleContributor` | 在线程启动、恢复、空闲和停止时执行相应回调 | 回调完成后返回；如果还要安排任务，需要另外使用宿主接口提交输入 |
| `Hooks` | 运行配置中的生命周期动作，并读取执行结果 | 按具体 Hook 的规则提供上下文、修改输入，或阻止某项操作 |
| `GoalRuntimeHandle` | 保存目标执行状态，并按条件安排继续处理目标 | 先构造后续任务请求，再由线程判断是否接收；普通回调返回本身不会强制启动任务 |
| `QueuedItemService` | 保存待处理的用户输入，在线程条件允许时提交 | 尝试在线程空闲时启动任务，再根据提交结果处理对应队列项 |

**内部处理逻辑**

1. 运行时按配置加载扩展，并把注册表和扩展存储放入会话服务。扩展可以在上下文准备、线程状态变化、轮次或工具执行时被调用，各调用位置分别负责触发，而不是统一由 `ThreadManager` 发起。
2. 准备上下文时，Core 调用对应的扩展接口，传入当前线程、轮次和扩展存储。扩展返回提示片段，宿主程序再按规则将其放入上下文。
3. 到达生命周期或工具调用位置时，Core 按具体接口传入请求，再处理结果。例如，PreToolUse Hook 可以阻止动作、增加上下文或更新输入；其他 Hook 有各自的请求与结果类型。
4. 线程空闲时，Queue 或 Goals 检查待办、目标、预算和当前状态，决定是否安排后续工作，再调用 `start_turn_if_idle`。用户中断等状态也会影响是否自动提交。
5. 后续输入仍需由 M03 判断是否接收。启动成功后才进入 M04 的普通执行流程，未提交时继续处理原因。返回上下文片段、完成一次回调和启动新轮次，是三个不同的结果[service.rs:52](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/state/service.rs#L52-L108)、[contributors.rs:119](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L153)、[contributors.rs:167](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L167-L209)、[service.rs:588](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L588-L605)、[service.rs:446](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L446-L497)、[runtime.rs:434](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/goal/src/runtime.rs#L434-L510)。

**链路 1：上下文贡献**

数据方向：Core 宿主 → M10 → Core 宿主。

*输入：Core 宿主 → M10（贡献请求，源码节选）*

宿主程序将当前线程、轮次、扩展存储和已知的模型窗口信息交给上下文扩展，供其准备需要返回的材料。

```rust
pub struct TurnContextContributionInput<'a> {
    pub thread_id: ThreadId,
    pub turn_id: &'a str,
    pub session_store: &'a ExtensionData,
    pub thread_store: &'a ExtensionData,
    pub turn_store: &'a ExtensionData,
    pub model_context_window: Option<i64>,
}
```

[TurnContextContributionInput 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors/context.rs#L7-L20)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `thread_id`、`turn_id` | 指明本次准备的上下文将用于哪条线程、哪一轮任务 |
| `session_store`、`thread_store`、`turn_store` | 分别保存不同生命周期范围内的扩展状态；这些是扩展自己的类型化状态容器，与 M09 的历史存储不同 |
| `model_context_window` | 已知时提供本次模型可用的上下文窗口大小，扩展可据此准备内容 |

*输出：M10 → Core 宿主（上下文片段，源码节选）*

`PromptFragment` 保存一段上下文内容和它应放入的位置，宿主程序再将片段组合到当前上下文中。

```rust
pub enum PromptSlot {
    DeveloperPolicy,
    DeveloperCapabilities,
    ContextWindow,
}

pub struct PromptFragment {
    slot: PromptSlot,
    content: AnnotatedContent,
}
```

[PromptSlot 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors/prompt.rs#L11-L16)、[PromptFragment 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors/prompt.rs#L19-L22)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `PromptFragment.slot` | 指定片段应放入哪类位置，例如策略、能力或上下文窗口槽位 |
| `content: AnnotatedContent` | 保存内容及来源标注，使宿主程序组合片段后仍能知道内容来自哪里 |

`ContextContributor` 的线程和轮次上下文方法返回 `Vec<PromptFragment>`，即一组片段，供宿主程序继续组合。

**链路 2：线程空闲回调**

数据方向：Core → M10 → Core。

*输入：Core → M10（线程空闲回调，源码节选）*

Core 在线程进入空闲时，将 `ThreadIdleInput` 交给扩展；其中的 `cause` 说明为什么进入空闲。

```rust
pub struct ThreadIdleInput<'a> {
    pub cause: ThreadIdleCause,
    pub session_store: &'a ExtensionData,
    pub thread_store: &'a ExtensionData,
}

pub enum ThreadIdleCause {
    Completed,
    Interrupted,
    Failed,
}
```

[ThreadIdleInput 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors/thread_lifecycle.rs#L75-L82)、[ThreadIdleCause 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors/thread_lifecycle.rs#L65-L72)。

| 字段或结构 | 含义及处理方式 |
| --- | --- |
| `ThreadIdleInput.cause` | 区分任务正常完成、用户中断和失败；扩展需要检查原因，再决定是否适合继续安排工作 |

*输出：M10 → Core（生命周期回执）*

线程生命周期回调可以返回 `ExtensionFuture<()>`，表示这次回调动作已经完成。若需要开始后续工作，扩展仍要另外向 M03 提交请求[contributors.rs:119](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L153)、[contributors.rs:167](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L167-L209)。

**链路 3：提交后续工作**

数据方向：M10 → M03 → M10；获准的新工作再由 M03 交给 M04。

*输出：M10 → M03（后续工作请求）*

调度器通过线程入口提交 `TurnInputRequest`，请求内容定义见 M03。这次提交要求运行时处理新的任务输入，与返回上下文片段或结束生命周期回调分别处理。

*输入：M03 → M10（准入结果）*

M03 返回是否接收本次输入的结果。获准启动后，新任务才进入 M04；如果没有提交成功，调度器继续处理相应原因。

**链路 4：工具前置 Hook**

数据方向：Core 工具路径 → M10 → Core 工具路径。

*输入：Core 工具路径 → M10（Hook 请求，源码节选）*

工具执行流程在相应位置调用 Hook，将当前动作和参数交给它处理。

```rust
pub struct PreToolUseRequest {
    pub session_id: ThreadId,
    pub turn_id: String,
    pub cwd: AbsolutePathBuf,
    pub tool_name: String,
    pub tool_use_id: String,
    pub tool_input: Value,
}
```

[PreToolUseRequest 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/hooks/src/events/pre_tool_use.rs#L25-L40)。

`tool_use_id`、`tool_name` 和 `tool_input` 分别提供本次动作的调用标识、工具名称和输入，用来将 Hook 与具体动作对应起来；`cwd` 提供工作目录信息。

*输出：M10 → Core 工具路径（处理意见，源码节选）*

宿主程序按这个 Hook 的规则读取结果，决定继续执行原动作、使用修改后的输入，或补充上下文材料。

```rust
pub struct PreToolUseOutcome {
    pub hook_events: Vec<HookCompletedEvent>,
    pub should_block: bool,
    pub block_reason: Option<String>,
    pub additional_contexts: Vec<crate::HookContext>,
    pub updated_input: Option<Value>,
}
```

[PreToolUseOutcome 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/hooks/src/events/pre_tool_use.rs#L43-L49)。

`should_block`／`block_reason` 说明是否阻止动作及其原因，`updated_input` 可提供修改后的输入，`additional_contexts` 提供附加上下文，`hook_events` 报告 Hook 的执行状态。这些字段属于当前这个 Hook 的约定，其他扩展可以有自己的结果结构。

**内部状态与接口**

*待办项与目标视图（源码节选）*

Queue 从保存的用户输入中选择待办项；Goals 根据目标状态、预算等条件决定后续工作。下面的对象保存这些判断所需的数据。

```rust
pub struct QueuedItem {
    pub id: String,
    pub input: TurnInput,
    pub responsesapi_client_metadata: Option<HashMap<String, String>>,
}

pub struct ThreadGoal {
    pub thread_id: ThreadId,
    pub objective: String,
    pub status: ThreadGoalStatus,
    pub token_budget: Option<i64>,
    pub tokens_used: i64,
    pub time_used_seconds: i64,
}
```

[QueuedItem 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L42-L46)、[ThreadGoal 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/protocol.rs#L4556-L4567)。

`QueuedItem.id` 标识待办项，`input` 保存需要提交的内容，可选元数据随请求传递。Queue 启动对应任务成功后，会删除该项。`ThreadGoal` 提供目标的协议层信息，包括目标内容、状态、可选预算及使用量。Goals 根据内部状态得到这些信息，再组织后续请求，并非把整个目标对象直接发送为模型消息[service.rs:446](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L446-L497)、[runtime.rs:434](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/goal/src/runtime.rs#L434-L510)、[codex_thread.rs:619](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L619-L643)。

图中的 S3 通过 M03 持有的共享会话服务连接扩展。扩展返回的上下文经宿主程序加入当前采样；要安排后续工作，则将新输入提交回 M03。子代理的控制实现归入 M03，扩展仍通过线程接口提交获准后的工作。

##### 1.2.1.11 三个外部目标

图 2 只说明 Codex 怎样与外部服务和执行目标交互。下面按请求与结果分别解释这些公开接口，外部系统内部怎样实现，仍保留在图外。

**链路 1：模型服务交互**

数据方向：M05 → 外部模型服务 → M05。

*输入：M05 → 外部模型服务（模型请求）*

外部模型服务从 M05 接收请求，读取其中的上下文、工具声明和采样设置，再生成响应。

*输出：外部模型服务 → M05（模型响应）*

外部模型服务向 M05 返回文字、消息或工具调用等数据。M05 将其解析为 `ResponseEvent`，再交给 M04 处理。

**链路 2：MCP 工具交互**

数据方向：M06 → 外部 MCP 服务 → M06。

*输入：M06 → 外部 MCP 服务（工具名、参数及元数据）*

外部 MCP 服务从 M06 接收工具名、JSON 参数和适用元数据，再读取业务资料或执行允许的动作。

*输出：外部 MCP 服务 → M06（工具结果，源码节选）*

外部 MCP 服务按协议返回 `CallToolResult`，M06 将它作为本次工具执行的结果继续处理。

```rust
pub struct CallToolResult {
    pub content: Vec<serde_json::Value>,
    pub structured_content: Option<serde_json::Value>,
    pub is_error: Option<bool>,
    pub meta: Option<serde_json::Value>,
}
```

[CallToolResult 定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/mcp.rs#L351-L362)。

`content` 保存内容块，`structured_content` 可选地保存结构化结果，`is_error` 说明工具是否报告了错误。`meta` 序列化时使用 `_meta` 这个键，用于传递元数据，与模型正文分开。协议处理或连接本身也可能失败，因此不能只检查 `is_error`。结果还要经过 M06 的预算处理、呈现和历史转换，之后才供模型继续使用，内容未必与服务原始返回逐字相同[mcp.rs:247](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/handlers/mcp.rs#L247-L333)、[binding.rs:474](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/binding.rs#L474-L509)、[context.rs:234](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/context.rs#L234-L265)。

**链路 3：执行目标交互**

数据方向：M07 → 实际执行目标 → M07。

*输入：M07 → 实际执行目标（进程、文件或终端操作）*

实际执行目标从 M07 接收进程、文件或终端操作，再通过所选后端完成相应工作。

*输出：实际执行目标 → M07（操作结果）*

执行目标先将输出、退出状态或文件操作结果返回 M07，再由工具整理并交给轮次，供后续处理或生成回答使用。

模型服务的代表性请求、响应条目和解析后事件，分别见 `ResponsesApiRequest`、`ResponseItem` 和 `ResponseEvent`。进程及文件操作的定义见 M07，MCP 返回结果的定义见上面的 MCP 工具链路。

#### 1.2.2 典型场景中的调用与执行链路

下面讲任务如何经过图 2 的模块；进程归属仍按图 5–图 9 判断。F1–F9 对应第 3.2 节的主执行／回传关系，A1–A3 对应橙色审批往返，S1–S3 对应紫色支撑关系。表中的箭头指逻辑数据方向；Core 内部的共享对象、异步任务和回调不必跨进程。

##### 1.2.2.1 场景一：用户提交文本，模型直接回答

输入示例是“解释当前项目的结构”。假设线程已创建或恢复，模型本轮没有发出工具调用。

| 步骤与图中关系 | 哪些模块与代码参与 | 输入怎样变成输出 |
| --- | --- | --- |
| ① 接收任务，F1 | M01 客户端 → M02 `MessageProcessor`／`TurnRequestProcessor` | 将用户文字包装为 `UserInput::Text`，携带 `thread_id` 提交 `TurnStartParams` |
| ② 提交给会话，F2 | M02 → M03 `CodexThread::start_or_steer_turn` | 组织 `TurnInputRequest` 和设置；Core 解析输入，形成 `SubmissionOp::TurnInput`。空闲时启动，已有轮次时可能 steer；这里继续讲启动分支 |
| ③ 准备并启动轮次，F3、S1 | M03 `Session` → M04 `RegularTask::run`／`run_turn`；M08 提供材料 | 取得本轮 `TurnContext` 与本次 `StepContext`，将指令、历史和工具声明组织为 `Prompt` |
| ④ 请求模型，F4、F5 | M04 → M05 `ModelClientSession::open_model_response` → 外部模型服务 | Core 采样输入转为适用 API 请求；返回流被解析为 `ResponseEvent` |
| ⑤ 处理文字与条目，F5、F4 反向 | 模型服务 → M05 → M04 | 处理文本增量和 `OutputItemDone(ResponseItem)`，记录消息；本例无工具调用，因此不进入 F6、F7、F8、F9 |
| ⑥ 收尾并向客户端返回，F3、F2、F1 反向 | M04／M03 任务收尾 → M02 事件监听与转换 → M01 | Core 产生 `TurnComplete` 或相应中断／错误信息，App Server 更新条目并发送 `TurnCompletedNotification`，客户端展示结果及状态 |

S2 可在历史与事件记录过程中参与，S3 只在适用的执行接点参与，二者不是必须排在模型调用之后的串行步骤。客户端可先收到请求回执，随后持续收到增量，最后收到终态；不能把三者合成一次同步返回。源码：[turn_processor.rs:690](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L690-L749)、[codex_thread.rs:235](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L235-L260)、[submission.rs:14](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/submission.rs#L14-L72)、[regular.rs:30](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tasks/regular.rs#L30-L86)、[turn.rs:3018](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3018-L3055)、[client.rs:2719](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client.rs#L2719-L2767)、[mod.rs:1040](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tasks/mod.rs#L1040-L1085)、[bespoke_event_handling.rs:1415](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L1415-L1441)。

##### 1.2.2.2 场景二：模型要求运行命令，策略要求客户端审批

输入示例是“运行项目测试并修复失败”。以下选择 Unified Exec 的环境后端路径，展开需要客户端决定的审批分支；其他命令实现及无需询问客户端的策略分支不逐一列出。

| 步骤与图中关系 | 哪些模块与代码参与 | 输入、判断与返回 |
| --- | --- | --- |
| ① 模型提出工具调用，F5／F4 返回、F6 下发 | M05 → M04 `handle_output_item_done` → M06 `ToolRouter::build_tool_call` | 模型条目中的工具名、`call_id` 和参数转为 `ToolCall`；这一步还未执行命令 |
| ② 分派与准备，M06 内部 | `ToolCallRuntime` → `ToolRouter`／`ToolRegistry` → 命令处理器与 `ToolOrchestrator` | 建立带步骤快照、取消令牌等的 `ToolInvocation`；按审批要求和沙箱条件判断准入 |
| ③ 请求审批，A1 | M06 → M03 `Session::request_command_approval` | 会话先以有效审批 ID 登记等待通道，再发送含 `call_id`、可选 `approval_id`、`turn_id`、命令与目录的 `ExecApprovalRequestEvent` |
| ④ 交给客户端决定，A2、A3 | M03 → M02 `bespoke_event_handling` → M01 | App Server 构造 `CommandExecutionRequestApprovalParams`，通过带请求 ID 的服务端请求交给支持交互的客户端 |
| ⑤ 决定返回，A3、A2、A1 反向 | M01 → M02 → M03 → M06 | 客户端回复 `CommandExecutionRequestApprovalResponse`；App Server 转为 `Op::ExecApproval`，Core 处理器调用 `resolve_exec_approval`，等待中的会话路径返回 `ReviewDecision` |
| ⑥ 获准后执行，F7、F8 | M06 命令路径 → M07 所选 `Environment`／`ExecBackend` → 实际执行目标 | 命令请求转为相应 `ExecParams`，后端启动进程；返回启动句柄，再读取输出和退出状态。若拒绝／取消，则走相应失败或中止结果，不执行这一步 |
| ⑦ 工具反馈并续跑，F8、F7、F6 反向，再走 F4／F5 | 实际目标 → M07 → M06 → M04 | 工具将输出封装为模型可见条目，进入会话历史；轮次需要继续时再次采样，模型据测试输出继续分析或修复 |
| ⑧ 返回用户结果，F3、F2、F1 反向 | M04／M03 → M02 → M01 | 当前轮次真正收尾后返回终态；单个命令退出或一次模型响应完成都不等于用户任务已经完成 |

审批关联有不同层次：App Server 请求 ID 用于协议响应匹配；Core 的 `call_id`／`approval_id` 用于找到等待动作。源码通过映射关联它们，不要求数值相同。TUI／产品客户端可展示审批；exec／SDK 的非交互行为见 1.3、1.5 节，不能把它们写成同样会弹出询问。[客户端差异][client-facade]。源码：[stream_events_utils.rs:350](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L350-L420)、[context.rs:111](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/context.rs#L111-L127)、[orchestrator.rs:125](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/orchestrator.rs#L125-L183)、[mod.rs:3347](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L3347-L3395)、[mod.rs:3443](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L3443-L3465)、[bespoke_event_handling.rs:811](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L811-L855)、[bespoke_event_handling.rs:2194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)、[handlers.rs:834](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/handlers.rs#L834-L841)、[process_manager.rs:218](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/unified_exec/process_manager.rs#L218-L251)、[process_manager.rs:1375](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/unified_exec/process_manager.rs#L1375-L1402)、[turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)、[turn.rs:704](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L704-L728)。

##### 1.2.2.3 场景三：模型通过 MCP 读取业务数据或执行业务动作

输入示例是“读取业务系统中的工单并汇总”。假设相应 MCP 服务与工具已配置，且当前步骤可用。

| 步骤与图中关系 | 哪些模块与代码参与 | 输入怎样变成输出 |
| --- | --- | --- |
| ① 组织可调用能力，S1、F4／F5 | M08、M04、M05；M06 的 MCP 运行时提供适用工具能力 | 本次 `StepContext` 固定 MCP 绑定与工具路由，向模型提供可见工具声明，而不是把整个运行时对象发给模型 |
| ② 识别并路由调用，F4 返回、F6 | M04 → M06 `ToolRouter`／`ToolRegistry`／`McpHandler` | `ToolCall` 的参数被解析为 JSON，结合已发布的工具信息取得 `PreparedMcpCall`，保留适用的连接与归属 |
| ③ 调用业务服务，F9 | M06 `handle_mcp_tool_call` 与 MCP 连接／绑定 → 外部 MCP 服务 | 执行适用的准入和元数据处理后调用 `tools/call`，传递工具名、参数和元数据；本路径不要求绕经 M07 |
| ④ 返回工具结果，F9 反向、F6 反向 | MCP 服务 → M06 → M04 | `CallToolResult` 经 `McpToolOutput` 整理为模型可见反馈；图中的“结果”包括内容或错误，不保证业务动作总是成功 |
| ⑤ 继续采样并返回结果，F4／F5，再经 F3／F2／F1 返回 | M04 调用 M05，最后经 M03、M02 到 M01 | 模型根据工具反馈组织回答；服务端工具结果并不会直接跳到客户端成为最终答复 |

需要审批、elicitation 或用户输入的 MCP 工具还会进入各自交互分支；本例没有把这些机制简化成命令审批，也没有绕过准入。模型历史中的工具结果可能经过预算处理，与原始 MCP 内容并非逐字等同。源码：[step_context.rs:25](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/step_context.rs#L25-L59)、[mcp.rs:247](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/handlers/mcp.rs#L247-L333)、[mcp_tool_call.rs:159](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/mcp_tool_call.rs#L159-L207)、[binding.rs:474](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/binding.rs#L474-L509)、[mcp.rs:348](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/mcp.rs#L348-L362)、[context.rs:234](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/context.rs#L234-L265)、[turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)。

##### 1.2.2.4 场景四：恢复历史对话，再继续处理输入

这里区分启动期恢复与活动会话的 S2 读写。图 2 展示逻辑职责，未穷举装配调用：**没有活动 Session 的冷恢复，M02 会直接读取 M09；不应概括为“先经过已有 M03”的步骤。** 恢复后，会话运行中的历史追加才沿图中的 S2 关系解释。

| 步骤与图中关系 | 哪些模块与代码参与 | 输入怎样变成输出 |
| --- | --- | --- |
| ① 请求恢复，F1 | M01 → M02 `ThreadRequestProcessor::thread_resume` | 提交 v2 `ThreadResumeParams`，常见输入为 `thread_id`，另有适用的历史／路径及配置覆盖；本表继续讲从存储恢复的分支 |
| ② 读取恢复材料，图中省略的启动期 M02 → M09 调用 | M02 `thread_resume_inner` → M09 `ThreadStore` | 读取 `StoredThread`；按历史模式读取重放历史或 `StoredModelContext`，构造 `InitialHistory::Resumed`。这是协议层准备会话的实现细节，不是活动 Session 的普通工具调用 |
| ③ 装配 Core 会话，F2 的线程生命周期职责 | M02 → M03 `ThreadManager::start_thread` | 以 `StartThreadOptions { initial_history, ... }` 创建／加载运行时；`LiveThread::resume` 让存储恢复活动写入对象及所需历史 |
| ④ 返回线程视图，F2／F1 返回 | M03 及 M09 的状态 → M02 → M01 | App Server 建立线程监听，组织 `ThreadResumeResponse`；加载历史和回传已有条目不代表又执行了一遍历史命令 |
| ⑤ 提交新输入并继续，F1–F5；按需 F6–F9 | M01 → M02 → M03 → M04 → M05 等 | 随后的 `turn/start` 在恢复后的上下文中执行，复用场景一／二／三的处理链 |
| ⑥ 追加新历史，S2 往返 | M03 通过 `LiveThread` → M09 `ThreadStore`，结果再返回 | 输入、输出及适用事件整理为 `RolloutItem`，按持久化策略追加并同步元数据；返回完成状态或错误 |

活动线程也可能被复用，恢复实现还包含权限、别名、父子线程及并发状态检查；本表只展开冷恢复的代表分支，不把所有 resume 都等同于重新启动一个进程。源码：[thread.rs:368](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/thread.rs#L368-L394)、[thread_processor.rs:653](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L653-L675)、[thread_processor.rs:4134](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L4134-L4178)、[thread_processor.rs:5126](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L5126-L5164)、[thread_processor.rs:4484](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L4484-L4505)、[thread_processor.rs:4568](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L4568-L4606)、[thread.rs:447](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/protocol/v2/thread.rs#L447-L463)、[live_thread.rs:194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/live_thread.rs#L194-L222)、[live_thread.rs:241](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/live_thread.rs#L241-L267)。

##### 1.2.2.5 场景五：扩展贡献上下文，或在线程空闲后提交后续任务

这个场景包含两种不同结果：贡献当前执行需要的数据，以及另外提交一轮工作。它们分别对应图中 S3 的“结果”和“新输入”。

| 步骤与图中关系 | 哪些模块与代码参与 | 输入怎样变成输出 |
| --- | --- | --- |
| ① 注册与持有扩展，S3 的装配前提 | M03 `SessionServices` 持有 M10 `ExtensionRegistry` | 按配置装配上下文、生命周期、Hooks、Goals／Queue 等能力；不是每轮临时创建全部扩展 |
| ② 当前上下文贡献，S3 接点调用及结果返回 | Core 的上下文构造接点 → M10 `ContextContributor` → Core | 传入扩展存储或 `TurnContextContributionInput`，返回 `Vec<PromptFragment>`；片段参与 M08／M04 的当前采样准备，再经 F4 交给模型通信 |
| ③ 生命周期动作，S3 接点调用及回调返回 | Core 生命周期接点 → `ThreadLifecycleContributor`／适用 Hooks | 线程启动、恢复、空闲等状态作为输入；回调可以完成动作并返回 `()`，与返回模型文本是不同接口 |
| ④ 挑选后续工作，M10 内部 | `QueuedItemService` 或 `GoalRuntimeHandle` | Queue 读取待办用户输入；Goals 检查目标是否仍活动等条件，构造后续 `TurnInputRequest` |
| ⑤ 再提交一轮，S3 新输入：M10 → M03 | 扩展调用 `CodexThread::start_turn_if_idle` | Core 返回 `StartIfIdleSubmission::Started` 或未提交原因；Queue 仅在成功启动后删除对应待办，不能将回调完成当成任务已启动 |
| ⑥ 推进及返回结果，F3–F5，必要时 F6–F9，再经 F2／F1 返回 | M03 → M04 → 模型／工具，随后回到客户端 | 获准的新轮次沿普通执行链运行；有客户端订阅时，过程和终态继续经 App Server 返回，不从扩展旁路交给客户端 |

Goals 的续跑使用活动目标及预算／状态条件，Queue 的空闲回调也会跳过特定中断状态；“线程空闲”不是无条件无限续跑的指令。子代理分支由 `LocalAgentControl` 创建或控制自己的线程／轮次，不把子线程当作父轮次中的普通函数返回。源码：[control.rs:94](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agent/control.rs#L94-L119)、[contributors.rs:119](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L153)、[contributors.rs:167](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L167-L209)、[service.rs:588](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L588-L605)、[service.rs:446](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L446-L497)、[runtime.rs:434](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/goal/src/runtime.rs#L434-L510)、[codex_thread.rs:619](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L619-L643)。

上述五个场景共用图 2 的模块职责，但不会每次都遍历所有连线：纯文本回答不要求调用工具，MCP 不要求经过执行环境，审批只按条件发生，恢复中的启动期读存储也不是模型工具调用。阅读时先确认数据类型，再沿箭头定位实际调用；进程内调用与跨进程协议、CLI／SDK／产品的部署差异继续见 1.3–1.7 节。

### 1.3 场景一：本地 exec，用于脚本、CI 与非交互任务

![图 5：本地 exec 执行](assets/codex-03-local-exec.fireworks.png)

**图 5：本地 exec 执行。** 本地 exec 场景中，客户端与 App Server 之间的类型化通道留在 CLI 进程内，Core 的模型／工具闭环也由这个运行时推进。图中外部目标按所选配置连接，不能把目标分组当成一个进程。（图源：自绘，依据 [exec 本地启动][exec-start]、[嵌入运行时](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/in_process.rs#L488-L579)、[会话服务][services]。）

本地 exec 适合给定输入后消费结果、事件与退出状态的工作。CLI 分派进入 exec 的非交互任务处理逻辑，在同一进程启动 InProcess App Server 和 Core；模型推理及实际命令执行仍有各自的服务或子进程边界。

读图：虚线框表示进程，双向实线表示请求与返回，虚线箭头表示支撑输入；每张场景图展示各自的运行实例。M01 至 M10 对应第 2 节，具体执行调用链见图下表格。

审批说明：需要客户端决定时，请求沿 Core → App Server → 当前客户端传递，决定沿原路径返回；exec 与 SDK 按非交互策略处理，具体准入与不支持的交互见下表。

#### 1.3.1 执行调用链

以下沿普通用户轮次与命令工具说明；文件写入、MCP 等分支在相应行注明。审批发生在实际操作前，并非每个工具都必须发起人机询问。

| 阶段 | 具体执行调用链与数据 | 关键源码 |
| --- | --- | --- |
| 输入与启动 | Shell 参数或标准输入 → CLI 的 exec 分支 → codex_exec::run_main → 创建／恢复线程；本地路径用 InProcessAppServerClient 启动同进程 App Server。 | [CLI 分派][cli-main]、[进程内启动][exec-start]；[exec 提交输入：lib.rs:1320](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L1320-L1362) |
| 提交与模型调用 | exec 发送 turn/start → App Server 的 turn 处理器 → CodexThread::start_or_steer_turn → Session 输入分派 → RegularTask::run → run_turn。轮次准备 StepContext 和提示词，再由 ModelClientSession::open_model_response 向模型服务发出采样请求。 | [提交轮次：request_processors/turn_processor.rs:710](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750)；[提交分派][submission]；[模型请求：session/turn.rs:3022](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3022-L3055)；[普通任务入口][regular]、[轮次循环][turn-loop] |
| 识别工具调用 | 模型响应流交给 handle_output_item_done；ToolRouter::build_tool_call 识别工具名与参数，ToolCallRuntime 建立执行 future，再经路由／注册表找到处理器。此时的工具调用条目不等于操作已执行。 | [工具调用识别：stream_events_utils.rs:351](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L351-L422)；[分派与并行][parallel]、[工具路由][router] |
| 审批准入 | 命令等路径进入 ToolOrchestrator，先检查审批要求与沙箱条件。exec 默认 Never，AutoReview 配置另有重建分支；exec 若实际收到命令／文件审批请求，会返回不支持。这里没有终端审批弹窗。 | [默认非交互策略：lib.rs:637](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L637-L646)；[AutoReview 配置分支：lib.rs:856](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L856-L885)；[非交互请求处理：lib.rs:2289](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L2289-L2349)；[工具审批准入][orchestrator] |
| 工具执行与续跑 | 准入后，命令／文件路径经所选 Environment 与执行后端运行；MCP 路径经本线程的 MCP runtime 调用服务。结果封装为响应条目，入当前 Session 历史，run_turn 按 needs_follow_up／待处理输入决定是否再次采样。 | [执行编排][orchestrator]、[环境后端][environment]；[结果入历史：session/turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)；[MCP runtime][mcp]、[续跑判断][turn-loop] |
| 结果返回 | Core 事件 → App Server 线程监听与事件映射 → 增量通知及 turn/completed → finish_turn 的 client.next_event → 对应 EventProcessor。客户端输出文字或 JSONL，并处理失败／中断；turn/start 的即时回执只表示请求已被接收。 | [线程监听][listener]、[终态映射][terminal]；[exec 事件循环：lib.rs:1458](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L1458-L1525)；[终态转任务事件：event_processor_with_jsonl_output.rs:516](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L516-L566) |

Never 控制是否询问用户，动作仍受沙箱、权限和审查结果约束。exec 对 MCP elicitation 等交互还会走专门的自动取消分支。表中是固定提交的静态调用链，未作为真实运行轨迹采集。

### 1.4 场景二：TUI Embedded，用于终端内交互开发

![图 6：TUI 进程内执行](assets/codex-04-embedded-tui.fireworks.png)

**图 6：TUI 进程内执行。** TUI Embedded 场景中，CLI 任务处理（TUI）、进程内 App Server 与 Core 都在同一个虚线进程框中。TUI 还可以按端点与 daemon 条件连接已有服务，该方式见图 9，不能从本图推断所有直接运行 codex 的情况都走嵌入路径。（图源：自绘，依据 [TUI 目标选择](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/lib.rs#L1017-L1055)、[连接与嵌入启动][tui-start]、[通道语义][client-facade]。）

TUI 负责输入、消息与工具进度展示，以及需要用户决定的交互。图 6 只画已经选择 Embedded 的情形：TUI、InProcess App Server 和 Core 同进程运行，审批请求与用户答复经同一套进程内交互路径往返。

读图：虚线框表示进程，双向实线表示请求与返回，虚线箭头表示支撑输入；每张场景图展示各自的运行实例。M01 至 M10 对应第 2 节，具体执行调用链见图下表格。

审批说明：需要用户决定时，请求沿 Core → App Server → TUI 传递，TUI 收集用户决定后沿原路径返回。

#### 1.4.1 执行调用链

| 阶段 | 具体执行调用链与数据 | 关键源码 |
| --- | --- | --- |
| 输入与启动 | 终端用户输入 → TUI 用户消息提交路径组织 UserInput → AppServerSession::turn_start；已选 Embedded 时，其请求句柄经 InProcess 门面进入同进程 App Server。 | [用户消息提交：app_server_session/user_message_submission.rs:333](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app_server_session/user_message_submission.rs#L333-L363)；[TUI turn/start：app_server_session.rs:1911](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app_server_session.rs#L1911-L1962)；[TUI 启动][tui-start] |
| 提交与模型调用 | App Server 将 turn/start 转成 Core 输入 → Session／RegularTask／run_turn；ModelClientSession::open_model_response 在这个 CLI 进程的运行时中发起模型请求，TUI 本身负责交互与展示。 | [提交轮次：request_processors/turn_processor.rs:710](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750)；[提交分派][submission]；[模型请求：session/turn.rs:3022](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3022-L3055)；[普通任务入口][regular]、[轮次循环][turn-loop] |
| 识别工具调用 | 模型返回工具条目 → handle_output_item_done → ToolCallRuntime／ToolRouter → 具体处理器；命令等处理器进入 ToolOrchestrator，准备待审动作和执行上下文。 | [工具调用识别：stream_events_utils.rs:351](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L351-L422)；[分派与并行][parallel]、[工具路由][router]；[执行编排][orchestrator] |
| 审批往返 | 策略需要人机决定时，Core 请求审批 → App Server 生成 CommandExecutionRequestApproval → TUI 接收请求并由 ChatWidget／审批 overlay 展示；用户选择生成审批决定，PendingAppServerRequests 取出对应待答请求，reply.resolve 返回原连接。App Server 再 submit(Op::ExecApproval)，等待中的 Core 路径据此继续或拒绝。 | [发起命令审批：bespoke_event_handling.rs:811](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L811-L854)；[交互提示：chatwidget/tool_requests.rs:1](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/chatwidget/tool_requests.rs#L1-L28)；[用户审批决定：bottom_pane/approval_overlay.rs:390](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/bottom_pane/approval_overlay.rs#L390-L430)；[回复原请求：app/thread_routing.rs:1053](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app/thread_routing.rs#L1053-L1079)；[审批决定回 Core：bespoke_event_handling.rs:2194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224) |
| 工具执行与续跑 | 批准或按策略直接准入后，ToolOrchestrator 与 Environment 选择后端并执行；MCP 按自己的 runtime／binding 调用。工具结果回到 Session 历史，run_turn 再采样或进入收尾；拒绝／取消时沿相应结果或中断分支处理。 | [执行编排][orchestrator]、[环境后端][environment]；[结果入历史：session/turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)；[MCP runtime][mcp]、[轮次闭环][turn-loop] |
| 结果返回 | Core 文字、工具与终态事件 → App Server 通知 → InProcess 客户端 → TUI 的 app_server_events → ChatWidget 通知处理；AgentMessageDelta 更新文字流，TurnCompleted 进入完成通知处理，终端展示结果与轮次状态。 | [服务端终态][terminal]；[TUI 事件接收：app/app_server_events.rs:109](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app/app_server_events.rs#L109-L136)；[终态与文字显示：chatwidget/protocol.rs:125](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/chatwidget/protocol.rs#L125-L155) |

这条人机审批链以命令审批为代表；文件变更和权限请求有各自的请求／响应类型。没有触发审批要求时，工具沿准入后的执行路径继续。

### 1.5 场景三：TypeScript SDK，用于应用自动化与任务编排

![图 7：TypeScript SDK 接入](assets/codex-05-typescript-sdk.fireworks.png)

**图 7：TypeScript SDK 接入。** SDK 本地自动化场景包含两段不同边界：SDK ↔ exec 跨进程交换输入与 JSONL 任务事件；exec ↔ App Server 使用进程内类型化通道。SDK 的任务事件不是 App Server 的双向 JSON-RPC 消息契约。应用持有线程 ID，后续调用可通过 SDK 恢复任务。（图源：自绘，依据 [SDK 子进程实现][sdk-exec]、[SDK 事件解析](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/thread.ts#L99-L111)、[SDK 说明][sdk-readme]。）

固定提交中的 SDK 封装 CLI 子进程。应用调用 SDK，SDK 启动 codex exec --experimental-json，CLI 再分派到 exec。本图采用本地 exec 路径：App Server 和 Core 在 CLI 子进程中，业务应用与 SDK 在另一个进程中。

读图：虚线框表示进程，双向实线表示请求与返回，虚线箭头表示支撑输入；每张场景图展示各自的运行实例。M01 至 M10 对应第 2 节，具体执行调用链见图下表格。

审批说明：本图采用本地 exec 路径，exec 与 SDK 按非交互策略处理；具体准入与不支持的交互见下表。

#### 1.5.1 执行调用链

| 阶段 | 具体执行调用链与数据 | 关键源码 |
| --- | --- | --- |
| 应用输入与子进程 | 应用调用 Thread.run 或流式封装 → runStreamedInternal 规范化输入 → _exec.run → spawn(codex, [exec, --experimental-json, …])。输入进入 CLI 子进程，SDK 保存／传入 threadId 以继续会话。 | [SDK 输入与事件解析：thread.ts:70](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/thread.ts#L70-L111)；[SDK 参数构造][sdk-exec]；[子进程与逐行读取：exec.ts:197](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/exec.ts#L197-L245) |
| 提交与模型调用 | CLI 子进程分派到 exec → InProcessAppServerClient → App Server 的 turn/start 处理器 → Core 的 Session／RegularTask／run_turn → ModelClientSession::open_model_response。采样位于 CLI 子进程运行时，不在 TypeScript 应用内。 | [exec 进程内启动][exec-start]；[提交轮次：request_processors/turn_processor.rs:710](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750)；[提交分派][submission]；[模型请求：session/turn.rs:3022](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3022-L3055)；[普通任务入口][regular]、[轮次循环][turn-loop] |
| 识别与分派工具 | 模型响应在子进程内被识别为工具调用 → ToolCallRuntime／ToolRouter → 处理器。SDK 接收的 item／turn 事件用于观察工作进展，工具执行仍由子进程内的 Core 及所选后端承担。 | [工具调用识别：stream_events_utils.rs:351](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L351-L422)；[分派与并行][parallel]、[工具路由][router]；[SDK 输入与事件解析：thread.ts:70](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/thread.ts#L70-L111) |
| 审批行为 | SDK 将 approvalPolicy 等选项传给 exec 的配置，但此封装没有 TUI 式审批交互界面。审批判断仍在 Core／ToolOrchestrator；当 exec 收到命令／文件审批请求时，按它的非交互处理分支返回不支持，不能把设置审批策略理解为 SDK 会自动弹窗或自动批准。 | [SDK 传递审批配置：exec.ts:163](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/exec.ts#L163-L175)；[非交互请求处理：lib.rs:2289](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L2289-L2349)；[准入判断][orchestrator] |
| 执行与模型续跑 | 获准操作由 CLI 子进程中的工具编排经 Environment／MCP runtime 执行；结果入 Session 历史并触发下一次采样，直到轮次完成、失败或中断。SDK 不通过 JSONL 直接执行这些工具。 | [执行编排][orchestrator]、[环境后端][environment]；[结果入历史：session/turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)；[MCP runtime][mcp]、[轮次闭环][turn-loop] |
| 结果回到应用 | App Server 通知 → exec EventProcessor 转成 ThreadEvent 并逐行输出 JSONL → SDK readline 读取、JSON.parse → runStreamedInternal yield。Thread.run 汇总 items、finalResponse、usage；遇 turn.failed 抛错，子进程退出错误也经 exec 封装处理。 | [终态转任务事件：event_processor_with_jsonl_output.rs:516](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L516-L566)；[输出 JSONL：event_processor_with_jsonl_output.rs:103](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L103-L115)；[子进程与逐行读取：exec.ts:197](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/exec.ts#L197-L245)；[SDK 汇总结果：thread.ts:118](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/thread.ts#L118-L146) |

SDK ↔ exec 的 JSONL 事件流与 exec ↔ App Server 的进程内请求／事件是两层契约；应用消费任务事件不等于自己接管了 App Server 的反向审批请求。

### 1.6 场景四：产品通过外部协议接入独立服务

![图 8：外部应用接入](assets/codex-06-product-integration.fireworks.png)

**图 8：外部应用接入。** 产品集成场景中，codex app-server 分支在自身命令进程启动服务与传输，产品进程通过双向协议提交输入、接收增量，并答复审批等服务端请求。客户端先完成 initialize／initialized，再使用 thread／turn API；工具结果进入服务端的 Core 循环。（图源：自绘，依据 [服务启动分派](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L1289-L1376)、[独立运行时](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/lib.rs#L1028-L1073)、[外部协议][app-doc]。）

持续会话、流式进度、产品内审批或业务工具集成，可由产品客户端直接接入独立 App Server。应用可以拉起服务子进程，或连接已有服务；图 8 展示两者共同的客户端／服务端进程边界。

读图：虚线框表示进程，双向实线表示请求与返回，虚线箭头表示支撑输入；每张场景图展示各自的运行实例。M01 至 M10 对应第 2 节，具体执行调用链见图下表格。

启动与传输：CLI 的 app-server 分支在当前命令进程装配运行时与传输，支持 stdio、WebSocket 与 Unix socket；当前文档将 WebSocket 标为实验性且不受支持。需要客户端决定时，审批沿 Core → App Server → 产品客户端传递，决定沿原连接返回。

“通过外部协议接入的客户端”描述连接方式，官方集成与第三方都可采用。官方 VS Code 扩展被文档明确列为 App Server 客户端；桌面客户端的具体传输仍没有被本次证据充分确定。当前文档将 WebSocket 标为实验性且不受支持。[官方客户端与传输][app-doc]。

#### 1.6.1 执行调用链

| 阶段 | 具体执行调用链与数据 | 关键源码 |
| --- | --- | --- |
| 产品输入与接入 | 产品 UI／业务层组织上下文 → 复用 Rust 远程组件或自实现协议客户端 → 建立支持的连接并完成 initialize／initialized → thread/start 或 thread/resume → turn/start。应用可复用仓内远程通信组件，也可自行实现客户端；产品 UI 和业务处理仍由集成方提供。 | [连接与消息契约][app-doc]；[提交轮次：request_processors/turn_processor.rs:710](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750)；[提交分派][submission] |
| 服务端模型调用 | 独立服务进程中的 App Server 整理输入与设置 → CodexThread::start_or_steer_turn → Session／RegularTask／run_turn → ModelClientSession::open_model_response。模型请求、会话与工具上下文在服务端运行时中维护。 | [提交轮次：request_processors/turn_processor.rs:710](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750)；[提交分派][submission]；[模型请求：session/turn.rs:3022](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3022-L3055)；[普通任务入口][regular]、[轮次循环][turn-loop] |
| 工具识别与分派 | 服务端读取模型响应 → handle_output_item_done → ToolCallRuntime／ToolRouter → 具体处理器。请求使用当前 StepContext 绑定的环境、工具规格和 MCP 能力；产品客户端不因接入会话协议而承担所有工具执行。 | [工具调用识别：stream_events_utils.rs:351](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L351-L422)；[分派与并行][parallel]、[工具路由][router]；[步骤快照][step] |
| 跨进程审批 | 策略需要人机决定时，Core 的审批动作经 App Server 转成服务端请求，携带请求 ID 发给产品客户端；客户端展示请求并返回同 ID 的决定响应。App Server 解码决定并提交 Op::ExecApproval，让等待的 Core 路径继续、拒绝或取消。客户端 UI 代码不在公开仓库的核对范围内。 | [发起命令审批：bespoke_event_handling.rs:811](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L811-L854)；[审批响应解码：bespoke_event_handling.rs:2093](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2093-L2143)；[审批决定回 Core：bespoke_event_handling.rs:2194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)；[双向协议][app-doc] |
| 执行与工具反馈 | 准入后的命令／文件工作在服务端所选 Environment 后端执行，可能是本地子进程或远程 exec-server；MCP 调用进入外部服务。结果回到服务端 Session 历史，run_turn 继续采样或收尾，业务动作发生的地点由工具后端决定。 | [执行编排][orchestrator]、[环境后端][environment]；[结果入历史：session/turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)；[MCP runtime][mcp]、[执行服务][executor-readme] |
| 结果回到产品 | Core 事件 → App Server 的线程监听与条目／终态映射 → 跨进程通知流 → 产品协议客户端按 threadId／turnId／itemId 更新界面。客户端持续读取增量与 turn/completed 的 status，不能以 turn/start 响应当作任务完成。 | [线程监听][listener]、[终态通知][terminal]、[客户端事件契约][app-doc] |

客户端审批界面、业务上下文收集和页面刷新属于集成方实现，其内部函数尚无本次可核对的源码。

### 1.7 场景五：CLI／TUI 连接已有 daemon 或远程服务

![图 9：CLI 连接已有服务](assets/codex-07-existing-server.fireworks.png)

**图 9：CLI 连接已有服务。** CLI／TUI 的外部连接方式中，客户端使用 RemoteAppServerClient，通过 WebSocket 帧跨进程连接服务，底层可以是 TCP 或本地 socket；客户端进程中没有为此路径再画一套嵌入的 App Server／Core。TUI 对本地 daemon 的发现、复用与回退有适用条件；远程 exec 则有参数限制，配置及凭据由所连服务提供。（图源：自绘，依据 [TUI 连接选择][tui-start]、[TUI 目标选择](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/lib.rs#L1017-L1055)、[远程 exec 实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/remote.rs#L1-L78)、[App Server 协议][app-doc]。）

这个场景保留终端或批处理客户端，但运行时放在已有服务端。客户端进程保存连接与交互状态，App Server、活动线程和模型／工具循环在服务端进程内推进；服务端可以位于同一机器，也可以在另一台机器上。

读图：虚线框表示进程，双向实线表示请求与返回，虚线箭头表示支撑输入；每张场景图展示各自的运行实例。M01 至 M10 对应第 2 节，具体执行调用链见图下表格。

连接与审批：服务端由独立入口或已有 daemon 承载，Remote 连接始终传输 WebSocket 帧，底层可以是 TCP 或本地 socket。需要客户端决定时，审批沿服务端 Core → App Server → 当前客户端往返；远程 exec 按非交互策略处理。端点、认证与 exec 参数限制见下表及本节说明。

#### 1.7.1 执行调用链

| 阶段 | 具体执行调用链与数据 | 关键源码 |
| --- | --- | --- |
| CLI 输入与连接 | TUI 走用户消息提交与 turn_start，经 Remote 句柄发送请求；exec 的远程分支创建 RemoteAppServerClient，创建／恢复线程后发 turn/start，并转入共用 finish_turn。两者都把任务交给已有服务，而非在客户端再启动一套嵌入 Core。 | [TUI turn/start：app_server_session.rs:1911](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app_server_session.rs#L1911-L1962)；[远程 exec 连接及线程：remote.rs:66](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/remote.rs#L66-L106)；[远程 exec 提交并复用 finish_turn：remote.rs:119](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/remote.rs#L119-L149) |
| 服务端模型调用 | Remote 客户端的协议消息 → 服务端 App Server → CodexThread／Session → RegularTask／run_turn → ModelClientSession::open_model_response。模型凭据、上下文与采样在所连服务端运行时中处理。 | [提交轮次：request_processors/turn_processor.rs:710](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750)；[提交分派][submission]；[模型请求：session/turn.rs:3022](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L3022-L3055)；[普通任务入口][regular]、[轮次循环][turn-loop] |
| 服务端工具分派 | 模型工具条目在服务端由 handle_output_item_done 识别 → ToolCallRuntime／ToolRouter → 处理器；工具环境也按服务端线程配置和 StepContext 选择，客户端工作目录不能直接替代服务端执行位置。 | [工具调用识别：stream_events_utils.rs:351](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L351-L422)；[分派与并行][parallel]、[工具路由][router]；[环境选择][environment]、[步骤快照][step] |
| 审批按客户端分流 | 连接者是 TUI 时：服务端审批请求跨协议返回 TUI，用户决定经原 reply 句柄跨协议送回，服务端再提交 Core 审批决定。连接者是远程 exec 时：它显式在 turn/start 中设 Never，并复用 exec 的非交互请求处理；收到命令／文件审批请求仍返回不支持。 | [远程 exec 提交并复用 finish_turn：remote.rs:119](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/remote.rs#L119-L149)；[回复原请求：app/thread_routing.rs:1053](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app/thread_routing.rs#L1053-L1079)；[审批决定回 Core：bespoke_event_handling.rs:2194](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)；[非交互请求处理：lib.rs:2289](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L2289-L2349) |
| 工具执行与续跑 | 通过准入的操作由服务端 ToolOrchestrator／Environment 或 MCP runtime 驱动；执行后端可继续跨到命令子进程、远程 exec-server 或 MCP 服务。结果回到服务端 Session，再决定下一次模型采样；客户端进程只沿协议观察进度与参与交互。 | [执行编排][orchestrator]、[环境后端][environment]；[结果入历史：session/turn.rs:2903](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929)；[MCP runtime][mcp]、[续跑条件][turn-loop] |
| 返回终端或批处理调用方 | 服务端 Core 事件 → App Server 通知 → RemoteAppServerClient。TUI 分支通过 app_server_events／ChatWidget 显示文字与终态；exec 分支由 finish_turn／EventProcessor 输出结果与状态，所连服务端与客户端的进程归属保持分离。 | [线程监听][listener]、[终态映射][terminal]；[TUI 事件接收：app/app_server_events.rs:109](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/app/app_server_events.rs#L109-L136)；[终态与文字显示：chatwidget/protocol.rs:125](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/chatwidget/protocol.rs#L125-L155)；[exec 事件循环：lib.rs:1458](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L1458-L1525) |

本地 daemon 与跨主机服务的区别在端点及部署位置；这条任务控制链的共同点是客户端和活动 Core 分进程。远程 exec 的参数限制仍按图 9 原说明适用。

## 2. 图中各模块负责什么

图 2 的 M01 至 M10 是十个架构职责分组，不要求源码存在同名模块。分组内绘制职责卡片，能定位到代码实体的部分标明中文名称、代码名称和功能。例如“会话管理”包含 `ThreadManager`、`CodexThread`、`Session`、`SessionServices` 和 `LocalAgentControl`；“轮次与步骤上下文”拆为 `TurnContext` 与 `StepContext`；工具的生命周期、路由和注册表也分别展示。

下表按架构职责索引代码实现。图 2 的 M01 只展示“任务接入”和“客户端通信”两项概览职责，具体实现见图 3 和第 1.2.1.1 节。CLI 启动入口单独位于 M01、M02 上游；应用程序／脚本入口、业务逻辑和自实现协议客户端属于集成方职责，不强配仓内类型。标为“补充”的行用于定位入口或继续阅读源码，不构成新增服务。

图内灰色行用于文件定位，默认省略 `codex-rs/`，`…` 表示省略的目录；SDK 路径相对仓库根目录。下面既有“关键源码”列直接显示完整文件路径和链接，不增加表列或文件索引。类型与函数指向定义文件，Rust 模块指向模块文件，crate 与 SDK 指向入口文件；入口文件并不表示整个实现都集中在这一处。

Thread（线程）是一段可持续的对话；turn（轮次）是处理一次用户请求的工作过程；step（步骤）是一次模型采样及相关工具工作使用的执行单位。Core 的主要任务是管理这些状态、推进轮次并协调模型与工具。


**职责编号与源码归属**

下面按代码实体的定义位置说明 Core 内外的划分。运行时持有其他 crate 的对象引用，不会改变这些对象的代码归属。

| 职责 | Core 内定义的实现 | Core 框外的实现或依赖 |
| --- | --- | --- |
| CLI 启动与 M01 接入 | 图中没有 Core 实现 | CLI、TUI／exec、SDK、通信客户端，以及集成方的程序代码；[CLI 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/Cargo.toml#L1-L16) |
| M02 App Server | 图中没有 Core 实现 | 接入处理主要位于 `codex-app-server`；协议数据另由 `codex-app-server-protocol` 定义；[App Server 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/Cargo.toml#L1-L16) |
| M03 会话管理 | 线程入口、会话、共享服务与 `LocalAgentControl`；[Core 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/Cargo.toml#L1-L16) | 共享服务使用的存储、扩展、技能等依赖按各自定义位置另列 |
| M04 轮次执行 | `RegularTask`、`run_turn`、`TurnContext`、`StepContext` | 调用的模型、工具等依赖沿连线说明 |
| M05 模型通信 | `ModelClient`、`ModelClientSession` | `codex-api`、`codex-client`；远端模型推理服务再单独表示 |
| M06 工具调用与控制 | 路由、注册表、调用生命周期、审批与执行编排 | `McpRuntime` 定义在 `codex-mcp`；MCP 服务属于连接目标；[MCP 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/Cargo.toml#L1-L16) |
| M07 执行环境 | 图中的五个实体均不在 Core 定义 | 环境与进程后端位于 `codex-exec-server` |
| M08 上下文准备 | 指令管理、历史管理、压缩实现 | 配置、技能、插件和记忆组件作为材料与能力来源另列；[配置 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/config/Cargo.toml#L1-L16)、[技能 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/skills/Cargo.toml#L1-L16)、[插件 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core-plugins/Cargo.toml#L1-L16) |
| M09 线程存储与恢复 | 图中的存储实体均不在 Core 定义 | `codex-thread-store`、`codex-rollout`、`codex-state`；[线程存储 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/Cargo.toml#L1-L16)、[历史写入 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/rollout/Cargo.toml#L1-L16)、[元数据 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/state/Cargo.toml#L1-L16) |
| M10 扩展接口与调度 | Core 负责相应装配和调用，图中以会话服务代表接入位置 | 扩展 API、Hooks、Goals、Queue 等配套 crate；子代理控制已归 M03；[扩展 API 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/Cargo.toml#L1-L16)、[Hooks 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/hooks/Cargo.toml#L1-L16)、[Goals 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/goal/Cargo.toml#L1-L16)、[Queue 包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/Cargo.toml#L1-L16) |

这张表只覆盖图中展示的实现，不是整个仓库的完整依赖清单。图中数据模型的定义还可能来自 `protocol` 等共享 crate；使用一个类型，不表示该类型在调用方所在 crate 中定义。

### 2.1 任务接入与客户端（M01）

模块功能：接收用户、程序或脚本的任务输入，组织请求，并向调用方交还执行进度、交互请求和结果。图 2 将这些工作概括为任务接入与客户端通信，客户端的具体实现及内部协作由图 3 展开。CLI 启动入口位于 M01 外，负责进入任务分支或服务分支。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 补充：CLI 启动入口（M01 上游） | `codex-cli` 中的 `dispatch_cli`（函数） | 读取命令参数，将 exec、默认 TUI 和 app-server 分别交给对应入口。app-server 分支启动服务，具体用户任务由后续客户端请求发起。 | [CLI 入口][cli-main]、[服务启动分支](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L1289-L1376)；[MultitoolCli](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L127-L142)、[Subcommand](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L145-L160)、[定义：`codex-rs/cli/src/main.rs:1058`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L1055-L1070) |
| CLI 任务处理（TUI／exec） | `codex-exec`、`codex-tui`（两个 crate） | exec 提交任务、输出文字或 JSONL 结果并设置退出状态；TUI 接收终端输入、展示进度并处理支持的人工交互。两者都可按各自支持的选项选择进程内或远程连接。 | [入口：`codex-rs/exec/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L1-L13)；[exec 启动][exec-start]；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/Cargo.toml#L1-L45)；[入口：`codex-rs/tui/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/lib.rs#L1-L13)；[TUI 启动][tui-start]；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/Cargo.toml#L1-L45) |
| 应用程序／脚本入口 | 集成方定义，无统一仓内类型 | 读取参数或接收外部输入，再调用本程序的业务逻辑；可以用于应用、服务程序或自动化脚本。 | 无固定仓内文件；调用接口见 [SDK 用法][sdk-readme]、[App Server 协议][app-doc] |
| 业务逻辑 | 集成方实现，无统一仓内类型 | 决定要执行的任务，组织业务输入，消费结果并更新界面或业务流程；可调用 SDK、复用远程 Rust 客户端，或调用自实现协议客户端。 | 应用侧职责；接入依据见 [SDK 用法][sdk-readme]、[Rust 客户端][client-facade]、[App Server 协议][app-doc] |
| 进程内 Rust 客户端 | `InProcessAppServerClient`（类型） | 创建本进程内的 App Server 运行时，通过 Rust 类型化通道收发请求、响应和事件。 | [共享客户端][client-facade]；[定义：`codex-rs/app-server-client/src/lib.rs:363`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/lib.rs#L360-L375)、[RemoteAppServerClient](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/remote.rs#L163-L178) |
| 远程 Rust 客户端 | `RemoteAppServerClient`（类型） | 连接已运行的目标服务，通过 WebSocket 收发 JSON-RPC；应用可复用此 Rust 组件，但仍自行负责业务与交互。 | [共享客户端][client-facade]；[InProcessAppServerClient](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/lib.rs#L360-L375)、[定义：`codex-rs/app-server-client/src/remote.rs:166`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/remote.rs#L163-L178) |
| 自实现协议客户端 | 集成方实现，无统一仓内类型 | 按 App Server 协议实现消息编码、收发、请求关联和通知分发，并将审批等交互请求交给应用处理和答复；可以连接新启动或已有的目标服务。 | [协议与官方客户端][app-doc] |
| TypeScript SDK | `sdk/typescript`（目录） | 为应用提供线程和任务调用接口，启动 exec 子进程并解析其 JSONL 事件，保存可继续使用的线程 ID。 | [入口：`sdk/typescript/src/codex.ts:11`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/codex.ts#L8-L23)；[SDK 实现][sdk-exec]、[用法][sdk-readme]；[执行封装](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/exec.ts#L1-L45) |

图 2 的 M01 用一组输入、回传连线表示客户端与 App Server 的整体关系。图 3 再区分应用程序／脚本入口、业务逻辑、SDK 和三类通信客户端，说明相同职责如何分布在直接 CLI、SDK 子进程与独立服务中；具体部署和执行步骤见图 5 至图 9。

图 3 中，入口先调用业务逻辑，业务逻辑可以选择 SDK、远程 Rust 客户端或自实现协议客户端；CLI 任务处理逻辑则按支持的选项调用进程内或远程 Rust 通信客户端。三类通信客户端均先接入 App Server，进程内路径传递 Rust 类型化消息，外部路径按相应协议与传输交换消息。

图 3 将 SDK 启动 CLI 与交换 exec 数据分别画线：灰线表示 SDK 创建子进程，蓝绿数据线表示 stdin 输入与 stdout JSONL 事件。两类协议客户端直接接入 App Server，无需经过 SDK 或 exec。SDK 的 JSONL 接口与 App Server 双向协议的区别见第 1.2.1.1 节。

官方客户端和第三方客户端都可能使用外部协议，具体连接方式以相应实现为准。官方文档明确将 VS Code 扩展列为 App Server 客户端；桌面客户端的具体传输仍缺少本次可确认的证据。[协议与客户端][app-doc]。


### 2.2 App Server：请求接入与事件返回（M02）

实现主体：`codex-app-server`。M02 是接入职责分组，也包含独立的 `codex-app-server-protocol` 协议数据依赖；它不等于某一个 crate 的完整文件范围。

模块功能：把客户端理解的线程、轮次和条目接口接到 Core，并把 Core 产生的进度、交互需求及结束状态转换回客户端消息。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 协议数据定义 | `codex-app-server-protocol`（crate） | 定义请求参数、响应、通知及反向请求的数据结构，使双方能够按同一约定交换 thread、turn、item 等信息。 | [入口：`codex-rs/app-server-protocol/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/lib.rs#L1-L13)；[协议导出](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/src/lib.rs#L1-L35)；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-protocol/Cargo.toml#L1-L45) |
| 进程内消息通道 | `in_process`（Rust 模块） | 在调用进程内传递消息。 | [通道与协议区别][client-facade]、[外部传输][app-doc]；[模块：`codex-rs/app-server/src/in_process.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/in_process.rs#L1-L45) |
| 外部消息传输 | `transport`（Rust 模块） | 管理外部连接与消息收发。 | [通道与协议区别][client-facade]、[外部传输][app-doc]；[模块：`codex-rs/app-server/src/transport.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/transport.rs#L1-L45) |
| 请求分派 | `MessageProcessor`（类型） | 识别客户端请求，将它交给对应的业务处理器，并维护处理所需的服务状态。 | [请求入口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/message_processor.rs#L750-L784)；[定义：`codex-rs/app-server/src/message_processor.rs:154`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/message_processor.rs#L151-L166) |
| 线程请求处理 | `ThreadRequestProcessor`（类型） | 创建、恢复和管理对话。 | [线程监听及生命周期][listener]、[轮次提交][turn-start]；[定义：`codex-rs/app-server/src/request_processors/thread_processor.rs:536`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L533-L548)、[TurnRequestProcessor](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L84-L99) |
| 轮次请求处理 | `TurnRequestProcessor`（类型） | 整理输入，提交当前轮次。 | [线程监听及生命周期][listener]、[轮次提交][turn-start]；[ThreadRequestProcessor](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_processor.rs#L533-L548)、[定义：`codex-rs/app-server/src/request_processors/turn_processor.rs:87`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L84-L99) |
| 线程事件监听 | `thread_lifecycle`（Rust 模块） | 接收 Core 事件，维护监听。 | [事件监听][listener]、[结束通知][terminal]、[审批答复回 Core](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)；[模块：`codex-rs/app-server/src/request_processors/thread_lifecycle.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_lifecycle.rs#L1-L45) |
| 通知与交互转换 | `bespoke_event_handling`（Rust 模块） | 转换事件，处理审批往返。 | [事件监听][listener]、[结束通知][terminal]、[审批答复回 Core](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)；[模块：`codex-rs/app-server/src/bespoke_event_handling.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L1-L45) |
| 补充：运行时启动 | `in_process / run_main_with_transport_options` | 装配消息处理器及所需服务。嵌入入口在调用进程内启动；独立入口在 app-server 命令进程内运行服务。 | [嵌入入口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/in_process.rs#L488-L579)、[独立入口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/lib.rs#L1028-L1073) |

进程内与外部接入可以使用相同的请求、通知和反向请求语义，但只有外部接入需要跨进程的协议传输。App Server 负责接口适配，实际模型与工具循环由下面的 Core 推进。

### 2.3 Core 会话管理：保存并管理对话运行状态（M03）

模块功能：让一段对话可以创建、继续、接收控制请求，并在执行期间持有历史、当前任务及所需服务。这里的线程指一段可持续的对话。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 线程管理器 | `ThreadManager`（类型） | 管理当前运行时中的线程入口，创建或恢复线程，并把请求导向相应线程。 | [管理器][manager]；[定义：`codex-rs/core/src/thread_manager.rs:327`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/thread_manager.rs#L324-L339) |
| 线程入口 | `CodexThread`（类型） | 向上层提供提交输入、启动或调整轮次、获取事件等操作，使调用方能够控制一段对话。 | [线程入口][thread]；[定义：`codex-rs/core/src/codex_thread.rs:210`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L207-L222) |
| 会话状态 | `Session`（类型） | 保存当前对话的运行状态、历史及任务相关信息，协调输入处理和事件产生。 | [会话结构][session]；[定义：`codex-rs/core/src/session/session.rs:73`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/session.rs#L70-L85) |
| 会话服务 | `SessionServices`（类型） | 持有这段对话要使用的模型客户端、工具与 MCP、指令服务、存储和扩展等依赖。 | [服务集合][services]；[定义：`codex-rs/core/src/state/service.rs:52`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/state/service.rs#L49-L64) |
| 子代理控制 | `LocalAgentControl`（类型） | 管理父子线程关系及容量准入，创建或控制子代理线程，使其他代理能够参与任务。 | [子代理准入][spawn]；[定义：`codex-rs/core/src/agent/control.rs:98`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agent/control.rs#L95-L110) |
| 补充：输入与事件通道 | `Submission / Event` | 承载进入 Core 的任务和控制信息，以及 Core 返回的进度和结果。它们是通信数据与通道，不是独立执行任务的服务。 | [会话通道][session-io] |

ThreadManager 管理多个线程入口；每个线程有自己的会话运行状态。客户端连接状态、会话内存状态和已落盘历史由不同组件维护。

### 2.4 Core 轮次执行：推进一次用户任务（M04）

模块功能：接到一次用户请求后，准备模型输入、读取模型回复、安排工具工作，再把工具结果交回模型，直到当前轮次结束、失败或中断。一轮任务可以包含多次模型采样。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 普通任务入口 | `RegularTask`（类型） | 承接普通用户任务，进入轮次执行流程，并处理任务结束时的相关工作。 | [任务入口][regular]；[定义：`codex-rs/core/src/tasks/regular.rs:36`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tasks/regular.rs#L33-L48) |
| 轮次循环 | `run_turn`（函数） | 反复组织模型采样与工具反馈，根据待处理输入、工具反馈和停止条件决定继续还是收尾。 | [循环实现][turn-loop]；[定义：`codex-rs/core/src/session/turn.rs:215`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L212-L227) |
| 轮次上下文 | `TurnContext`（类型） | 保存当前轮次使用的设置和相关标识，使这一轮的执行能够使用相应配置。 | [轮次上下文][turn-context]；[定义：`codex-rs/core/src/session/turn_context.rs:346`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn_context.rs#L343-L358) |
| 步骤上下文 | `StepContext`（类型） | 为一次采样及其相关工具工作提供环境、工具能力和设置快照，供模型请求与工具处理共同使用。 | [步骤快照][step]；[定义：`codex-rs/core/src/session/step_context.rs:28`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/step_context.rs#L25-L40) |
| 补充：响应条目处理 | `handle_output_item_done` | 接收模型完成的响应条目，按内容处理文本或识别工具调用，并接到后续执行路径。 | [条目处理][stream-tool] |

轮次循环调用模型通信模块；模型要求使用工具时，再调用工具模块。工具返回的数据进入对话历史，成为下一次采样的输入之一。

### 2.5 模型通信：把准备好的上下文交给模型（M05）

模块功能：管理模型请求需要的认证、服务配置、连接及响应流，将模型返回的文本和工具调用交给 Core。图外的模型服务执行推理。

**Core 内部实现**

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 模型客户端 | `ModelClient`（类型） | 持有会话级模型服务配置、认证和传输状态，为轮次提供模型请求能力。 | [客户端结构][model-client]；[定义：`codex-rs/core/src/client.rs:306`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client.rs#L303-L318) |
| 轮次模型会话 | `ModelClientSession`（类型） | 在一个轮次内组织多次模型请求，管理相应连接和路由状态。 | [模型会话][model-client]；[定义：`codex-rs/core/src/client.rs:337`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client.rs#L334-L349) |

**框外配套组件与外部目标**

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 模型 API 适配 | `codex-api`（crate） | 构造带类型的 API 请求，将 SSE 等响应数据转换成模型事件，并处理 API 特有的错误与服务配置。 | [入口：`codex-rs/codex-api/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-api/src/lib.rs#L1-L13)；[API 层说明][api-readme]；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-api/Cargo.toml#L1-L45) |
| 通用传输支持 | `codex-client`（crate） | 提供通用的重试、退避、SSE 原始数据帧处理和观测回调；具体模型 API 的含义由上一层解释。 | [入口：`codex-rs/codex-client/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-client/src/lib.rs#L1-L13)；[传输层说明][transport-readme]；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-client/Cargo.toml#L1-L45) |
| 补充：外部模型服务 | `仓外模型服务，无仓内推理实现` | 接收模型请求，返回文本、工具调用等响应。本报告只能确认公开客户端的输入输出，无法还原推理集群内部结构。 | [公开边界][open-source]、[模型客户端][model-client] |

“一次采样”是向模型发出一次请求并消费其响应。工具执行后的再次采样，仍由 Core 的轮次循环发起。


### 2.6 工具调用与执行控制：把模型动作交给具体能力（M06）

模块功能：识别模型要求调用的工具，找到实现并安排执行。命令等操作还要先满足审批和沙箱条件；MCP 工具通过对应服务调用完成。

图 4 和第 1.2.1.6 节进一步说明工具信息来源、保存与读取过程，以及注册表、路由和调用运行时的持有关系与生命周期。下面按图 2 的源码归属列出实现位置。

**Core 内部实现**

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 调用生命周期 | `ToolCallRuntime`（类型） | 为一次采样请求协调工具调用，保留 StepContext，并管理并行准入、取消和反馈；重试期间可复用。 | [调用运行时][parallel]；[定义：`codex-rs/core/src/tools/parallel.rs:48`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/parallel.rs#L45-L60) |
| 工具路由 | `ToolRouter`（类型） | 保存当前计划的模型可见定义，直接持有 ToolRegistry，并把调用交给注册表分派。 | [路由实现][router]；[定义：`codex-rs/core/src/tools/router.rs:99`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/router.rs#L96-L111) |
| 工具注册表 | `ToolRegistry`（类型） | 保存工具名到注册条目的映射，条目引用执行器并记录适用规则；随所属 ToolRouter 存活。 | [注册表结构](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/registry.rs#L466-L485)、[实际分派](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/registry.rs#L762-L796)；[定义：`codex-rs/core/src/tools/registry.rs:466`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/registry.rs#L463-L478) |
| 审批与执行编排 | `ToolOrchestrator`（类型） | 在适用的执行路径中协调审批检查、沙箱选择和受控重试，再允许具体操作继续。 | [执行编排][orchestrator]；[定义：`codex-rs/core/src/tools/orchestrator.rs:42`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/orchestrator.rs#L39-L54) |
| 补充：具体工具处理器 | `tools/handlers / tools/runtimes` | 将通用调用转成命令、文件操作或其他工具的具体参数与执行步骤，并生成相应结果。 | [命令运行时示例][unified] |

**框外 MCP 配套组件**

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| MCP 连接与调用 | `McpRuntime`（类型） | 管理 MCP 服务及工具、资源的接入，把调用发给对应服务并将结果交回工具处理流程。 | [MCP runtime][mcp]、[会话依赖][services]；[定义：`codex-rs/codex-mcp/src/runtime.rs:138`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/runtime.rs#L135-L150) |

审批决定操作是否可以继续；沙箱限制适用执行路径可以访问的文件、网络等资源。不同工具有各自的准入路径，不能推断所有工具都经过完全相同的审批步骤。exec／SDK 与 TUI、产品应用的审批差异见各场景调用链。

### 2.7 执行环境与后端：决定操作在哪里运行（M07）

源码归属：下列环境与进程后端实体均定义在 `codex-exec-server`，通过接口供 Core 使用；这里不表示独立进程。

模块功能：给工具提供可选择的执行目标以及进程、文件等操作接口，把调用侧的环境选择与实际命令运行位置连接起来。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 环境管理器 | `EnvironmentManager`（类型） | 管理已知环境和默认环境，供当前任务选择执行目标。 | [环境管理][environment]；[定义：`codex-rs/exec-server/src/environment.rs:105`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/environment.rs#L102-L117) |
| 环境操作接口 | `Environment`（类型） | 组合进程、文件系统、HTTP 客户端及连接状态等能力，让工具能够在选定环境中执行操作。 | [环境接口][environment]；[定义：`codex-rs/exec-server/src/environment.rs:704`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/environment.rs#L701-L716) |
| 进程后端接口 | `ExecBackend`（trait） | 定义进程启动与执行能力。 | [执行服务说明][executor-readme]；[定义：`codex-rs/exec-server/src/process.rs:223`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L220-L235)、[LocalProcess](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/local_process.rs#L173-L188)、[RemoteProcess](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/remote_process.rs#L19-L34) |
| 本地进程后端 | `LocalProcess`（类型） | 在本地启动和管理进程。 | [执行服务说明][executor-readme]；[ExecBackend](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L220-L235)、[定义：`codex-rs/exec-server/src/local_process.rs:176`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/local_process.rs#L173-L188)、[RemoteProcess](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/remote_process.rs#L19-L34) |
| 远程进程后端 | `RemoteProcess`（类型） | 通过远程客户端执行进程操作。 | [执行服务说明][executor-readme]；[ExecBackend](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/process.rs#L220-L235)、[LocalProcess](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/local_process.rs#L173-L188)、[定义：`codex-rs/exec-server/src/remote_process.rs:22`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/remote_process.rs#L19-L34) |
| 补充：执行限制 | `ToolOrchestrator` 与平台沙箱实现（职责集合） | 在适用的执行路径落实文件和网络等访问限制，与执行编排中的策略共同约束操作。 | [Core 说明][core-readme]、[编排][orchestrator] |
| 补充：实际执行目标 | `本地命令子进程 / 远程执行后端` | 实际运行命令或完成文件操作；位置取决于所选环境，本地文件操作也可能直接通过本地接口完成。 | [执行服务][executor-readme] |

Environment 是运行时持有的调用接口；实际子进程或远程 exec-server 有自己的执行边界。场景图把调用侧放在运行时进程内，把实际执行目标放在框外。

### 2.8 上下文与指令准备：组织模型本次需要看的内容（M08）

模块功能：M08 在 Core 内部管理适用指令和模型历史，并按条件执行压缩，与 M04 配合准备当前模型请求。图 2 将配置、技能、插件和记忆组件另列为材料与能力来源；下面按这两类列出原有代码定位。

**Core 内部：M08 上下文准备**

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 指令管理 | `AgentsMdManager`（类型） | 取得适用的用户、线程和仓库指令快照，让当前工作遵循相应约定。 | [指令管理][agents-md]、[上下文中的指令][world-agents]；[定义：`codex-rs/core/src/agents_md_manager.rs:23`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agents_md_manager.rs#L20-L35) |
| 历史与采样准备 | `ContextManager`（类型） | 管理消息和工具结果，并整理当前采样要使用的历史与其他保留内容。 | [历史管理][context]、[采样准备][sampling]；[定义：`codex-rs/core/src/context_manager/history.rs:105`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/context_manager/history.rs#L102-L117) |
| 本地压缩路径 | `compact`（Rust 模块） | 按条件缩短后续携带的历史。 | [压缩入口][compact]、[远端压缩路径][compact-remote]；[模块：`codex-rs/core/src/compact.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/compact.rs#L1-L45) |
| 远端压缩路径 | `compact_remote_v2`（Rust 模块） | 组织远端压缩请求与结果。 | [压缩入口][compact]、[远端压缩路径][compact-remote]；[模块：`codex-rs/core/src/compact_remote_v2.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/compact_remote_v2.rs#L1-L45) |

**支撑依赖：上下文材料与能力来源**

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 配置加载 | `codex_config::loader`（Rust 模块） | 读取和组合适用配置，供运行时取得当前生效的模型、权限和其他设置。 | [配置说明][config-loader]；[加载函数](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/config/src/loader/mod.rs#L148-L180)；[模块：`codex-rs/config/src/loader/mod.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/config/src/loader/mod.rs#L1-L45) |
| 技能发现 | `HostSkillsService`（类型） | 提供可用技能信息。 | [会话服务][services]、[装配入口][extensions]；[定义：`codex-rs/ext/skills/src/host_service.rs:102`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/skills/src/host_service.rs#L99-L114)、[PluginsManager](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core-plugins/src/manager.rs#L660-L675) |
| 插件管理 | `PluginsManager`（类型） | 管理插件信息与发现结果。 | [会话服务][services]、[装配入口][extensions]；[HostSkillsService](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/skills/src/host_service.rs#L99-L114)、[定义：`codex-rs/core-plugins/src/manager.rs:663`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core-plugins/src/manager.rs#L660-L675) |
| 记忆读取 | `codex-memories-read`（crate） | 注入记忆指令，解析使用引用。 | [入口：`codex-rs/memories/read/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/read/src/lib.rs#L1-L13)；[读取实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/read/src/lib.rs#L1-L45)、[写入实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/write/src/lib.rs#L1-L33)、[记忆扩展](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/memories/src/lib.rs#L1-L25)、[启动调用](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L768-L790)；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/read/Cargo.toml#L1-L45) |
| 记忆写入 | `codex-memories-write`（crate） | 生成并维护可复用记忆资料。 | [入口：`codex-rs/memories/write/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/write/src/lib.rs#L1-L13)；[读取实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/read/src/lib.rs#L1-L45)、[写入实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/write/src/lib.rs#L1-L33)、[记忆扩展](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/memories/src/lib.rs#L1-L25)、[启动调用](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L768-L790)；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/write/Cargo.toml#L1-L45) |
| 记忆扩展 | `codex-memories-extension`（crate） | 接入记忆工具和扩展能力。 | [入口：`codex-rs/ext/memories/src/lib.rs`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/memories/src/lib.rs#L1-L13)；[读取实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/read/src/lib.rs#L1-L45)、[写入实现](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/write/src/lib.rs#L1-L33)、[记忆扩展](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/memories/src/lib.rs#L1-L25)、[启动调用](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L768-L790)；[包定义](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/memories/Cargo.toml#L1-L45) |

固定提交的 `memories/README.md` 仍提及 `core/src/memories/`，但该目录在本次 checkout 中不存在；本表以实际的 `memories/read`、`memories/write` 与 `ext/memories` 定义为准。写路径公开导出 `start_memories_startup_task`，本次定位到 App Server 的轮次处理器调用它。[写路径入口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/write/src/lib.rs#L1-L33)、[轮次启动调用](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L768-L790)。

配置、技能、插件、压缩和记忆能力按生效设置及运行条件参与处理，图中列出实现不表示每轮都会执行全部路径。

上下文模块负责准备内容，模型通信模块负责发送请求。历史是否进入当前采样、是否落盘以及是否成为长期记忆，是不同处理流程。


### 2.9 线程存储与恢复：保存可继续使用的对话资料（M09）

模块功能：保存对话历史与可查询的线程信息，使任务结束后仍能找到、读取或恢复相应资料。存储实现通过接口与 Core 连接。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 活动线程写入 | `LiveThread`（类型） | 为正在运行的会话处理持久化策略、历史追加和元数据同步。 | [职责说明][store]、[写入路径][live]；[定义：`codex-rs/thread-store/src/live_thread.rs:40`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/live_thread.rs#L37-L52) |
| 线程存储接口 | `ThreadStore`（trait） | 定义历史追加、读取与元数据更新等存储边界，让 Core 使用统一接口访问不同实现。 | [存储说明][store]；[定义：`codex-rs/thread-store/src/store.rs:156`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/store.rs#L153-L168) |
| 本地存储实现 | `LocalThreadStore`（类型） | 使用本地 rollout 文件保存历史，并在状态数据库可用时维护 SQLite 元数据索引。 | [本地实现][store]；[定义：`codex-rs/thread-store/src/local/mod.rs:149`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/local/mod.rs#L146-L164) |
| 历史文件写入 | `RolloutRecorder`（类型） | 将已经整理为规范条目的历史写入 JSONL；活动会话的存储策略与元数据同步由上一层协调。 | [写入职责边界][store]；[定义：`codex-rs/rollout/src/recorder.rs:83`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/rollout/src/recorder.rs#L80-L95) |
| 元数据数据库 | `StateRuntime`（类型） | 保存可查询的线程元数据，辅助线程查找和管理；完整历史仍按所选存储实现保存。 | [历史与元数据分工][store]；[定义：`codex-rs/state/src/runtime.rs:102`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/state/src/runtime.rs#L99-L114) |

恢复由线程管理与存储协作完成。收到客户端通知不等于所有相关资料已经耐久落盘，具体写入时机仍要沿相应路径核对。

### 2.10 扩展接口与调度组件：在执行接点加入额外能力（M10）

模块功能：在输入、上下文、工具、模型请求及线程／轮次生命周期等位置加入功能，并通过统一线程接口安排后续任务。

| 子模块名 | 代码实体或边界 | 功能说明 | 关键源码 |
| --- | --- | --- | --- |
| 扩展注册表 | `ExtensionRegistry`（类型） | 汇集可用扩展与执行接点。 | [扩展 API][extension-api]、[装配][extensions]；[定义：`codex-rs/ext/extension-api/src/registry.rs:161`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/registry.rs#L158-L173)；[贡献接口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L180) |
| 上下文贡献接口 | `ContextContributor`（trait） | 在上下文准备时提供提示片段。 | [扩展 API][extension-api]、[装配][extensions]；[ExtensionRegistry](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/registry.rs#L158-L173)；[贡献接口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L180)；[定义：`codex-rs/ext/extension-api/src/contributors.rs:124`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L121-L139) |
| 线程生命周期接口 | `ThreadLifecycleContributor`（trait） | 参与线程生命周期回调。 | [扩展 API][extension-api]、[装配][extensions]；[ExtensionRegistry](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/registry.rs#L158-L173)；[贡献接口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L180)；[定义：`codex-rs/ext/extension-api/src/contributors.rs:167`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L164-L182) |
| 生命周期动作 | `Hooks`（类型） | 在相应生命周期接点调用已配置的动作，具体动作与触发条件由配置和实现决定。 | [Hooks 实现][hooks]；[定义：`codex-rs/hooks/src/registry.rs:65`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/hooks/src/registry.rs#L62-L77) |
| 目标续跑 | `GoalRuntimeHandle`（类型） | 在空闲等条件满足时检查目标与续跑条件，并通过线程接口发起下一轮工作。 | [目标调度][goal]；[定义：`codex-rs/ext/goal/src/runtime.rs:26`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/goal/src/runtime.rs#L23-L38) |
| 待办输入调度 | `QueuedItemService`（类型） | 保存等待处理的输入，并在满足条件时将其提交为轮次任务。 | [队列调度][queue]；[定义：`codex-rs/ext/queue/src/service.rs:67`](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L64-L79) |

这些能力按配置和状态生效。Core 的子代理控制实现单列在 M03，不再与这些框外配套 crate 混放。

## 3. 模块之间怎样协作

本节按状态对象的包含关系、图中连线交换的数据、进程内调用与外部协议的区别，以及各场景的运行时归属，说明图中的模块如何协作。

### 3.1 线程、轮次与步骤的包含关系

下表的共享管理和会话状态均限定在当前 App Server／Core 实例内。在图 5 至图 7 中，这些组件随嵌入运行时位于 CLI 进程内；在图 8、图 9 中，它们位于独立服务端。外部客户端主要保存连接与客户端侧状态。

| 层次 | 主要类型 | 保存或固定什么 | 生命周期 |
| --- | --- | --- | --- |
| 进程内共享管理 | `ThreadManager`、`ThreadManagerState` | 活动线程表、认证、模型目录、环境管理器、技能与插件服务、存储和扩展注册表 | 管理器存活期间 |
| 线程／会话运行时 | `CodexThread`、`Session`、`SessionServices` | 输入端点、事件端点、会话状态、活动轮次、MCP 运行时、执行管理器、历史句柄和模型客户端 | 线程被加载执行期间 |
| 一轮用户工作 | `TurnContext`、`ActiveTurn` | 轮次 ID、轮次配置、父轮次信息、预算相关状态、取消与任务状态 | 一次 turn |
| 一次模型采样／调用 | `StepContext` | 本次设置版本、环境快照、MCP 绑定、工具路由和 AGENTS.md 快照 | 一次采样请求及其关联工具工作 |
| 模型传输会话 | `ModelClientSession` | 轮次级 WebSocket 状态、增量请求依据和粘性路由状态 | 一次 turn 内的多次请求 |

图 4 进一步展开工具相关对象：StepContext 持有当前 ToolRouter，ToolRouter 内含 ToolRegistry；ToolCallRuntime 在处理采样请求时取得并保留该步骤上下文。缓存和持久化数据的范围与这些执行对象分开，详见第 1.2.1.6.6 节。

[线程管理器][manager]、[Session 定义][session]、[会话服务][services]、[轮次上下文][turn-context]、[步骤快照][step]、[模型客户端][model-client]。

`Session` 的注释与状态结构限定同一会话最多有一个运行任务；多个线程、子代理以及单轮工具并行属于其他层次。Core 初始化时创建容量为 512 的提交通道，以及无界事件通道。提交循环还处理控制类操作；轮次内部也会消费待处理输入。[会话任务约束][session]、[通道创建][session-io]、[提交分派][submission]。

App Server 的用户视图使用 thread、turn、item：线程容纳轮次，轮次容纳消息、工具调用、命令执行、文件变更等条目。Core 的 session、task、step 是执行实现概念。将它们分开，才能解释“一条用户请求、多次模型采样、多个工具条目”的关系。[协议基本对象][app-doc]。

### 3.2 图中的连线分别交换什么

图 2 用蓝色实线表示请求或操作下发，绿色实线表示数据、状态和事件回传。F1 至 F9 是下表的路径编号，按两端模块定位。M01 与 M02 的连线概括客户端输入输出，具体客户端及传输在图 3 展开；其他跨组端点表示职责间的协作边界，不限定端点旁的卡片为唯一调用入口。

| 路径 | 请求方向与下发数据 | 回传方向与内容 | 源码依据 |
| --- | --- | --- | --- |
| F1 客户端与 App Server | M01 → M02：用户输入、线程／轮次标识及设置覆盖；具体客户端和传输方式见图 3 | M02 → M01：请求回执、条目增量、进度及 turn/completed 等终态通知；即时回执不等于任务已完成 | [共享客户端][client-facade]、[协议][app-doc] |
| F2 App Server 与会话 | M02 → M03：整理后的轮次输入或控制操作，提交到相应 CodexThread／Session | M03 → M02：Core 事件，由线程监听和映射逻辑转换为客户端通知 | [请求转换][turn-start]、[输入分派][submission]、[事件监听][listener] |
| F3 会话与轮次 | M03 → M04：当前任务输入、轮次设置和执行上下文，由普通任务入口启动执行 | M04 → M03：文本、工具进度、结束或错误等轮次事件，以及需要维护的执行状态 | [普通任务][regular]、[会话][session]、[轮次循环][turn-loop] |
| F4 轮次与模型通信 | M04 → M05：整理好的指令、历史、工具定义等采样输入，以及本轮模型会话所需信息 | M05 → M04：模型响应流，包含文本增量、工具调用条目及结束／错误信号 | [采样循环][turn-loop]、[模型客户端][model-client] |
| F5 模型通信与模型服务 | M05 的 Core 客户端 → 框外 API／传输组件 → 模型服务：先在程序内组装和编码请求，再由所选网络路径发出 | 模型服务 → API／传输组件 → Core 模型客户端：响应数据经解析后交回轮次；配套组件组不表示另一个服务进程 | [模型客户端][model-client]、[API 适配][api-readme]、[通用传输][transport-readme] |
| F6 轮次与工具 | M04 → M06：工具名称、参数、调用标识、StepContext 及取消等执行上下文 | M06 → M04：工具结果条目或错误，供会话历史记录及后续采样使用；模型输出工具调用不等于工具已执行 | [调用识别][stream-tool]、[工具路由][router]、[并行调度][parallel] |
| F7 工具与环境 | M06 → M07：具体命令、文件等操作请求，以及所选环境和适用的执行约束 | M07 → M06：环境操作的结果、状态或错误，交给工具处理器封装 | [执行编排][orchestrator]、[环境][environment] |
| F8 环境与执行目标 | M07 → 实际执行目标：进程启动参数、输入、PTY 或文件操作等后端请求 | 执行目标 → M07：输出流、退出状态、文件操作结果或错误；本地文件访问也可以直接使用本地接口，图中不把这些操作一概视为 IPC | [环境][environment]、[执行服务][executor-readme] |
| F9 工具与 MCP | M06 的 Core 处理器 → 框外 `McpRuntime` → MCP 服务：调用方交付工具和参数，运行时经具体连接发出协议请求 | MCP 服务 → `McpRuntime` → Core 工具处理器：返回工具内容或协议／调用错误，再整理为轮次反馈；前一段是程序内接口，后一段按 MCP 连接传输 | [MCP runtime][mcp]、[会话 MCP 服务][services] |

图 2 的 Core 外框现在严格按 `codex-core` 的源码定义位置划分。M05 和 M06 跨越 Core 与配套 crate，但仍分别是一项职责；框外库组件可以与 Core 在同一进程内通过 Rust 接口协作。只有连接外部模型服务、MCP 服务或适用的远程执行目标时，才按相应实现发生协议传输。图 3 及场景图另行说明进程归属，图 2 不承担进程边界的表达。

绿色回传在轮次运行期间持续发生。模型的一次响应结束后，轮次仍可能执行工具并继续采样；工具结果也不会绕过轮次直接变成客户端的最终回答。Core 经会话历史和事件路径分别处理模型后续输入与客户端展示。[响应处理][stream-tool]、[采样与反馈][turn-loop]、[终态通知][terminal]。

| 支撑关系 | 调用或供给方向、数据 | 返回内容与执行条件 | 源码依据 |
| --- | --- | --- | --- |
| 来源依赖 → 上下文准备 | 配置、技能、插件和记忆组件按阶段提供设置、能力快照或材料，供 Core 中相应调用方使用；图中汇总为指向 M08 的材料供给线 | 部分组件负责后台维护；该线不表示每次采样都串行调用所有来源，也不要求所有数据都经过同一个函数 | [配置加载][config-loader]、[会话服务][services]、[记忆模块][memories] |
| S1 上下文 → 轮次（Core 内部） | M08 提供适用指令和整理后的历史，M04 结合步骤中的能力定义组织采样输入；它们是同一 Core 运行时内的职责协作 | M04 的 `build_prompt` 组装 `Prompt` 后进入模型通信路径；S1 表示上下文供给，不是跨进程协议 | [指令管理][agents-md]、[历史与采样][sampling]、[步骤快照][step] |
| S2 会话与存储 | M03 → M09：读取或追加规范历史条目，读取／更新线程元数据；活动会话通过 LiveThread 协调持久化策略和元数据同步 | M09 → M03：读取返回历史或元数据，写入返回完成状态或错误；不能把写入接口返回等同于所有产品部署都达到同一种耐久性 | [存储职责][store]、[活动线程写入][live] |
| S3 会话服务接入的 Core 扩展 | M03 会话服务代表 Core 的共享扩展接入位置，Core → M10：在相应执行接点调用已注册扩展，传入线程／轮次上下文及相关生命周期输入 | 回调可以返回完成状态，贡献接口可返回提示片段等内容；Goals／Queue 等满足条件时另行提交后续输入，由线程准入决定启动、排队或忽略。这是新的工作请求，不能画成原回调的普通返回值 | [上下文贡献接口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L119-L154)、[线程生命周期接口](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L167-L206)、[扩展装配][extensions]、[Goals][goal]、[Queue][queue] |

拆分后，M03 中的 `SessionServices` 明确列为会话服务卡片，M10 分别列出扩展注册表、贡献接口、Hooks 与调度实现。图中 S3 的三条紫色虚线分别表示 M03 → M10 的接点调用、M10 → M03 的贡献／回调结果，以及 M10 → M03 的后续输入。共享会话服务包含扩展注册表；图中用这一位置连接扩展，具体调用仍发生在各自的执行接点，不能将它理解为所有扩展都由线程管理器直接调用。[会话共享服务][services]、[扩展接口][extension-api]。

| 条件审批路径 A | 发出的请求与决定如何关联 | 决定返回后做什么 | 源码依据 |
| --- | --- | --- | --- |
| M06 工具 → M03 会话 | 适用的执行编排提出待审动作；会话登记等待中的审批，保存调用／审批标识并发出事件 | 会话将对应决定交回等待中的执行路径，工具据此继续、拒绝或取消 | [工具编排][orchestrator]、[Session 发出审批并等待决定](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L3345-L3468) |
| M03 会话 → M02 App Server → M01 客户端 | App Server 把 Core 审批事件转换为带请求 ID 的服务端请求，客户端展示动作并返回决定 | 客户端响应经 App Server 转为 Core 控制操作；客户端请求 ID 与 Core 调用／审批 ID 由相应映射关联，不要求所有层使用同一个 ID | [协议与反向请求][app-doc]、[审批返回 Core](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L2194-L2224)、[审批操作分派](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/handlers.rs#L834-L843) |

A 橙色路径直接连接主图中的工具、会话、App Server 和客户端，展示需要客户端决定时的控制消息往返，不表示每次工具执行都询问用户，也不经过模型推理服务。exec／SDK 的非交互处理与 TUI／产品的交互能力继续以各场景调用链为准。[审批编排][orchestrator]、[客户端协议][app-doc]。

图 2 将 CLI 启动入口放在 M01、M02 上游，两条灰色虚线分别表示任务分支进入 TUI／exec、服务分支启动 App Server。SDK 启动子进程、SDK 与 exec 的数据交换，以及各类客户端的协议连接统一在图 3 展开。SDK 的 JSONL 输出和 App Server 的双向协议分别属于不同接口，具体流程见第 1.2.1.1 节。[CLI 分派][cli-main]、[客户端门面][client-facade]、[SDK 实现][sdk-exec]。

### 3.3 进程内调用与外部双向协议传输的区别

进程内路径与外部协议路径都经过 App Server 的请求处理和 thread／turn／item 语义，但在运行位置、消息传递方式、初始化责任和集成方需要管理的内容上不同。

| 比较项 | 进程内 App Server 路径 | 通过外部协议接入的路径 |
| --- | --- | --- |
| 运行位置 | 客户端代码与 App Server 运行时位于同一进程，内部由 Tokio 任务推进 | 客户端与 App Server 跨进程，可在同机，也可跨机器 |
| 请求和事件怎样传递 | 异步句柄与内存通道传递 ClientRequest、ClientNotification、InProcessServerEvent 等类型化值 | 请求、响应和通知序列化为 JSON-RPC 消息，经 stdio／WebSocket 等传输 |
| 请求返回怎样对应 | 内部保留 App Server 的 JSON-RPC result／error 响应封装 | 线上消息以 id 关联请求与响应；通知没有 id |
| 初始化由谁完成 | in_process::start 内部完成 initialize／initialized，交回已就绪的句柄 | 外部客户端按连接执行初始化握手 |
| 交互能力 | 可收取通知，也可收到服务端请求并答复 | 同样能接收通知、处理服务端请求并回送答复 |
| 集成方要管理什么 | 嵌入运行时的依赖、任务、通道和关闭流程 | 连接或子进程、消息编解码、请求关联、断连和恢复流程 |

进程内路径仍经过 App Server 的请求处理和输出路由，保留 thread／turn／item 语义；它没有把调用简化成直接执行 `run_turn`。通道中的请求与事件采用 Rust 类型，也不意味着内部完全没有 JSON 值：响应仍沿用共同的 JSON-RPC 结果封装。[传输模型][client-facade]、[进程内运行时说明](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/in_process.rs#L1-L24)。

“双向”描述双方都能发起交互：客户端请求启动或中断轮次；服务端推送文字增量、进度和终态，并在需要时发起带请求 ID 的审批或工具请求，等待客户端答复。服务端请求与无需答复的通知是不同消息。进程内通道也支持这种双向交互，外部连接则把它编码成线上协议；stdio 的输入、输出两条管道即可承载双向通信。[消息结构与服务端请求][app-doc]、[通道事件类型][client-facade]。

整体图 2 中还有模型通信链路：`ModelClient` 与模型服务之间的 HTTP／WebSocket 通信。它负责模型采样；客户端与 App Server 之间的协议负责控制任务和展示结果。两条链路即使采用同一种底层传输，也有不同的端点、消息内容和生命周期。[模型客户端][model-client]、[App Server 协议][app-doc]。

图 3 的两条复用虚线分别表示应用 Rust 客户端、自实现协议客户端独立连接 A。连接 B 时仍走相同的 App Server 协议，只是目标实例不同。服务端监听、认证和初始化决定能否接入；现有 stdio 管道不是供任意新客户端追加连接的监听端口。复用已经监听的服务在图中使用 WebSocket。复用同一服务与使用同一线程也是两件事，客户端需要显式选择 thread ID。[远程连接](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/src/remote.rs#L186-L225)、[WebSocket 接入](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-transport/src/transport/websocket.rs#L169-L225)。

### 3.4 按场景确认运行时归属

图 3 汇总可选连接，图 5 至图 9 则各自展示一种部署情形。四个执行实例内部都包含 App Server 和 Core：直接调用的 CLI 与 SDK 子进程分别持有各自的内嵌实例，A、B 的执行状态则分别属于两个独立服务进程。图中的实例归组框不承担请求转发。

| 使用场景 | 客户端在哪个进程 | App Server 与 Core 在哪里 | 关键边界 |
| --- | --- | --- | --- |
| 图 5：本地 exec | CLI 命令进程 | 同一个 CLI 进程 | 客户端与运行时之间是内存通道 |
| 图 6：TUI Embedded | TUI 所在 CLI 进程 | 同一个 CLI 进程 | 交互与审批经过进程内路径 |
| 图 7：SDK 本地调用 | 业务应用／SDK 与 CLI 各有进程 | CLI 子进程 | 外层是子进程输入／JSONL，内层是内存通道 |
| 图 8：产品集成 | 产品应用进程 | 独立服务进程 | App Server 双向协议跨进程 |
| 图 9：CLI／TUI 外部连接 | CLI 客户端进程 | daemon 或远程 App Server 进程 | Remote 客户端经连接使用服务端运行时 |

这些图表示各场景的部署示例，不规定系统中只有一个服务或固定进程数。多次独立启动嵌入 CLI 时，各命令进程拥有自己的活动运行时；多个客户端可以按传输及服务配置连接同一独立服务。两个进程指向同一持久化目录，也不等于共用一份活动 Session 内存。[共享客户端][client-facade]、[线程及存储装配](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/message_processor.rs#L323-L429)、[App Server 传输][app-doc]。

## 4. 沿图追踪一次任务的执行调用链

以“检查测试失败并修复”为例，先按图 5 至图 9 确定实际使用场景及运行时位置，再沿整体图 2 的 ① 至 ⑧ 展开一轮普通工作。具体工具与命令由模型输出和运行配置决定；这是一条源码归纳的路径，未在本次执行真实任务实验。

### 4.1 ① 输入进入 App Server，再提交给线程

命令启动阶段先完成 CLI 分派：CLI 任务处理（TUI／exec）按支持的选项选择进程内或外部连接；`codex app-server` 则启动服务端并等待客户端。嵌入场景的请求经进程内通道到达同进程的 App Server；产品集成或 CLI 外部连接场景则经进程间传输到达服务端 App Server，后续在该服务端的 Core 中推进。运行时就绪后，调用方通过通信客户端创建或恢复线程，再发送 `turn/start`。App Server 整理输入、设置覆盖、附加上下文和追踪信息，通过 `CodexThread::start_or_steer_turn` 把请求提交给 Core。空闲时可以启动新轮次，运行中符合条件时可以追加到活动轮次。[CLI 分派][cli-main]、[请求入口][turn-start]。

输入由 `SubmissionOp::TurnInput` 承载，提交循环将它交给 `turn_input::handle` 并返回路由回执。收到回执后，客户端还要消费后续事件，才能跟踪实际执行进度。[提交分派][submission]。

图 3 中通往 Core 的箭头均从 App Server 发出。客户端提交的是 App Server 请求，并不直接调用 Core 的 `run_turn`。即时提交响应只说明输入已被接受或路由，轮次结束仍以后续事件和终态通知为准；配置等管理请求可以在 App Server 层完成。[请求转换][turn-start]、[输入准入][submission]。

### 4.2 ② 普通任务进入 RegularTask 和 run_turn

普通轮次由 `RegularTask` 驱动，进入 `run_turn`。`Session` 保存活动轮次和待处理输入，控制操作仍有自己的接收与分派路径。轮次运行期间可以出现追加输入、中断或后续调度。[普通任务][regular]、[Session][session]、[控制分派][submission]。

一个 turn 可以包含多次模型采样与工具反馈。[轮次循环][turn-loop]。

### 4.3 ③ 准备上下文，并发起一次模型采样

Core 取得本次 `StepContext`，将适用指令、历史、环境和工具能力准备为采样输入。`run_turn` 克隆当前历史，调用 `run_sampling_request`，并使用本轮的 `ModelClientSession` 发送请求。[步骤快照][step]、[采样循环][turn-loop]。

请求经过模型通信层到达模型服务，响应流再返回 Core。工具声明说明这次模型能请求哪些能力；步骤快照则把这些能力与对应处理路径、环境及设置关联起来。[模型客户端][model-client]、[工具路由][router]。

### 4.4 ④ 处理模型响应，识别是否产生工具调用

文字增量可沿事件路径发送给客户端。遇到完整的工具调用条目时，`handle_output_item_done` 先记录条目，再创建工具执行 future，并将 `needs_follow_up` 设为真。[响应条目处理][stream-tool]。

这一分支把模型输出变为运行时要执行的工作。模型也可能只返回文字；此时轮次继续检查待输入内容、停止条件和运行状态，不必经过工具分支。一次模型响应的 `Completed` 事件只结束本次响应，Core 仍要完成后续判断。[响应与后续判断][turn-loop]。

### 4.5 ⑤ 把调用分派到具体工具路径

前一步准备 StepContext 时，已经构建好当前 ToolRouter 及其 ToolRegistry；这一步使用现有计划处理模型提出的调用。ToolRouter 先将响应条目整理为 ToolCall，ToolCallRuntime 再协调执行资格，调用该步骤的路由，并由注册表找到具体执行器。ToolInvocation 携带 Session、StepContext、调用 ID、参数和取消令牌等执行信息。[工具计划构建][tool-plan]、[调用入口][stream-tool]、[路由与分派][router]。

支持并行的调用通过共享锁准入，需要独占的调用使用排他锁。结果经执行器、注册表、路由和调用运行时返回 M04。图 4 展开这条内部链路；图 2 的命令／文件和 MCP 分支表示工具最终使用的能力路径，动态工具等路径见第 6 节。[并行准入][parallel]。

### 4.6 ⑥ 在所选环境或服务中执行

命令／文件写入路径由处理器与 `ToolOrchestrator` 协调审批和沙箱，再进入所选环境。环境的执行后端启动进程或处理文件操作；远程路径可以交给 exec-server。需要用户决定时，相应执行暂停，经 App Server 与客户端完成请求和答复后再处理后续分支。[执行编排][orchestrator]、[环境后端][environment]、[执行服务][executor-readme]。

MCP 调用使用当前绑定的服务连接，由外部服务处理业务数据或动作并返回结果。这条路径有自己的连接、能力和交互条件，不能仅按命令沙箱推定其权限。[MCP runtime][mcp]、[安全控制][security-doc]。

### 4.7 ⑦ 工具结果进入历史，再决定是否继续采样

命令输出、退出状态或服务结果返回后，Core 收集工具执行结果，并通过历史记录路径加入后续模型输入。`drain_in_flight` 中可以看到工具结果条目交给 `record_annotated_conversation_items` 的处理。[工具结果与采样循环][turn-loop]。

轮次将模型要求的后续工作与待处理输入一起判断。在“检查测试失败并修复”的例子里，测试错误输出因此可以成为下一次采样的依据，模型再决定检查文件、修改代码或重跑测试。工具错误可以成为后续判断材料；是否继续还受到预算、取消和终止错误等条件限制。[后续判断][turn-loop]、[普通任务退出条件][regular]。

### 4.8 ⑧ 轮次收尾，向客户端报告终态

没有待续工作时，轮次进入收尾，并处理 Stop hook、错误、预算和中断等条件。App Server 根据 Core 事件及轮次状态构造 `turn/completed`，客户端读取 `turn.status`，区分 `completed`、`failed` 与 `interrupted`。[轮次收尾][turn-loop]、[终态映射][terminal]。

进度与条目事件在轮次期间也会不断发送。历史由存储路径保存，事件通知和耐久写入各有相应处理位置。[事件监听][listener]、[历史存储][store]。

结果沿 Core → App Server → 原客户端返回。App Server 监听 Core 事件，更新条目及线程状态，再转换为协议通知；进程内客户端通过类型化事件读取，外部客户端通过原连接读取。SDK 则还要由 exec 将这些消息转换成 JSONL，再由 SDK 提供给应用。[线程监听][listener]、[终态映射][terminal]、[SDK 实现][sdk-exec]。

### 4.9 这些回执各自表示哪一步完成

| 可见信号 | 可以据此判断什么 | 仍需检查什么 |
| --- | --- | --- |
| `turn/start` 的响应 | 输入已得到轮次路由结果 | 关联后续事件及返回的轮次 ID |
| 单次模型 `ResponseEvent::Completed` | 这一次模型响应完成 | 工具、追加输入和下一次采样是否仍待处理 |
| `item/completed` | 某个条目进入最终可见状态 | 条目中的成功或错误字段，以及整轮状态 |
| `turn/completed` | 轮次已经报告终态 | `completed`、`failed` 或 `interrupted` |
| 历史查询结果 | 查询时可读取的持久信息与适用的活动视图 | 分页、条目视图以及具体写入路径的完成时机 |

[响应处理][turn-loop]、[App Server 条目与轮次事件][app-doc]、[历史存储][store]。命令测试是否通过要检查执行结果；历史是否耐久保存要检查具体写入路径。

## 5. 模型通信与上下文管理

本节说明模型通信中业务与传输的职责划分、哪些材料会进入模型上下文，以及上下文压缩、线程恢复和跨会话记忆各自的边界。

### 5.1 模型通信分成业务与传输两部分

`ModelClient` 保存会话级认证、provider 选择与传输回退状态；每个 turn 创建 `ModelClientSession`，一个轮次可用它发送多次 Responses 请求。固定源码支持按条件复用 WebSocket、记录上一份请求、携带轮次粘性状态，并在相应失败路径回退 HTTP。源码特别要求轮次状态不能泄漏到另一个 turn，认证所有者变化时也要清除相关复用状态。[生命周期与缓存约束][model-client]。

向下看，`codex-api` 提供 Responses 请求／事件类型、API 相关错误映射和 SSE 解析；`codex-client` 提供通用重试、退避和流帧处理，底层再使用 HTTP 客户端。Core 保留认证刷新与 Agent 业务逻辑。这种划分使工具循环和 HTTP 细节分别演进。[API 客户端职责][api-readme]、[通用客户端职责][transport-readme]。

这里的 provider 能力、账户权限和具体传输由配置及服务决定。源码存在某条适配路径，只能证明客户端实现了该能力；本次没有登录服务或发送模型请求。

### 5.2 指令、技能与工具目录怎样进入上下文

配置约束、项目指令、环境与权限状态、技能、插件与 MCP 工具以及历史记录分别由不同机制准备，共同决定模型本次采样看到的内容和可用工具。

| 输入 | 负责机制 | 对采样的影响 |
| --- | --- | --- |
| 配置与托管约束 | `codex-config` 的分层加载、来源标记和版本指纹 | 得到实际生效配置，供线程和步骤解析设置；禁用层不会参与有效值计算 |
| 用户、线程与仓库指令 | `AgentsMdManager` 解析并校验一致快照 | 在启动或请求边界刷新；环境或信任状态变化可触发仓库指令重载 |
| 环境、权限和能力变化 | `StepContext` 与 World State 更新 | 模型看到的设置、环境及工具声明与本次调用快照对应 |
| 技能 | 技能服务及 skills extension | 先展示目录信息，采用技能后读取完整指令；可配合资源和脚本完成流程 |
| 插件与 MCP 工具 | 插件服务、MCP 运行时与工具路由器 | 按可用目录和策略构造本次模型可见工具，并绑定调用处理器 |
| 历史、工具结果与保留资料 | `ContextManager` | 形成模型输入历史，维护条目和采样相关元数据 |

工具目录的准备也包含内置工具和调用方声明的动态工具。构建过程从代码接口、MCP 快照、扩展提供者和当前动态声明中取数，而非每次采样都重新读取全部源码、重新发现所有服务或扫描历史文件。来源与读取细节见图 4 和第 1.2.1.6.2—1.2.1.6.3 节。[工具计划构建][tool-plan]。

[配置加载器][config-loader]、[指令快照][agents-md]、[World State 指令更新][world-agents]、[步骤快照][step]、[扩展装配][extensions]、[上下文历史][context]。

例如，World State 的 AGENTS.md 部分会比较当前和上次可见快照：内容相同则不发更新；替换或移除时构造相应上下文片段。项目指令由此作为带状态的模型输入更新处理。[指令差异生成][world-agents]。

技能文档将渐进披露说明为先加载名称与描述，选用后读取完整 `SKILL.md`。这降低初始目录占用的上下文，同时把具体工作流交给可维护文件。技能脚本仍要通过实际工具和执行权限运行。[官方技能说明][skills-doc]。

### 5.3 上下文压缩、历史恢复与长期记忆

`ContextManager` 保存带封装元数据的条目、保留上下文、历史版本和 token 使用信息。采样进度另记已采样范围，注释明确指出压缩与重放不代表新输入已经被正常推理消费。[上下文数据结构][context]、[采样检查点][sampling]。

当上下文达到相关条件，轮次可在采样前或后续边界进入压缩路径。代码同时保留本地压缩任务和远程压缩路径，并存在后台压缩协调；它们受模型能力、配置和运行状态影响。压缩涉及替换当前模型历史、建立检查点及保留必要条目，不能笼统描述为“删除旧聊天”。[轮次压缩入口][turn-loop]、[本地压缩构造][compact]、[远程压缩入口][compact-remote]。

| 机制 | 处理对象 | 目的与限制 |
| --- | --- | --- |
| 上下文压缩 | 当前模型窗口中的历史与保留资料 | 控制模型输入规模；压缩摘要仍可能损失细节 |
| 线程恢复／分叉 | 已保存的线程历史、设置和相关元数据 | 继续旧会话或建立新分支；执行中的资源和网络连接有自己的恢复规则 |
| 跨会话记忆 | 符合条件的历史 rollout | 提取并整合可复用信息；依赖功能开关、持久会话和可用状态数据库 |

记忆目录说明给出了独立的后台流水线：先从符合条件的 rollout 提取记忆，再整合产物。启动条件包括根会话、非 ephemeral、启用记忆功能和状态数据库可用。这是一条按条件启用的跨会话流程，与当前窗口压缩各有入口。本次对记忆采用目录设计说明，未逐函数复核完整流水线。[记忆模块与启动条件][memories]。

## 6. 工具、执行环境与安全控制

本节区分工具的声明、分派与执行职责，说明 harness 与执行环境可以分开部署，以及审批决定和操作系统沙箱各自限制什么。

### 6.1 工具声明、调用与执行分别由谁负责

工具准备与调用执行的完整关系见图 4。工具定义由各类来源提供，构建代码将适用工具登记为当前 ToolRegistry，并生成模型可见定义，二者一起保存在 ToolRouter 中。StepContext 持有路由；ToolCallRuntime 保留该步骤上下文，协调本次采样产生的调用，再经路由和注册表交给执行器。输入输出与生命周期的详细定义见第 1.2.1.6 节。[工具计划][tool-plan]、[工具路由][router]、[并行准入][parallel]。

模型可见定义与本地注册表不保证逐项对应：hosted_specs 等由模型服务执行的工具可以单独合并为可见定义。共享缓存也不表示注册表全局唯一；执行器和定义可以复用，当前 Step 的工具计划仍独立构建。[定义生成与合并][tool-model-specs]。

| 能力路径 | 实际执行者 | 本次证据 |
| --- | --- | --- |
| 命令、终端与文件操作 | 所选环境的进程／文件系统后端 | [`Environment` 抽象][environment]、[unified exec runtime][unified] |
| MCP 工具与资源 | 当前绑定的 MCP 服务与连接 | [会话 MCP 所有权][services]、[MCP runtime][mcp] |
| 动态工具 | 客户端响应 App Server 的 `item/tool/call` 请求 | [动态工具协议][app-doc] |
| Code Mode | 代码会话运行时，通过委托能力调用工具 | [进程宿主 provider][code-mode]、[App Server 宿主选择][code-mode-config] |
| 托管搜索等能力 | 对应服务能力及扩展适配 | [扩展装配][extensions]；内部服务实现不在本次范围 |

Code Mode 在这个快照中是需要单独认识的组件：会话 provider 可以使用延迟启动的宿主进程；App Server 也可以按配置接入 gRPC 宿主，并检查所需功能开关。Core 的采样路径启动相应 turn worker。它属于工具编排运行能力，命令与文件操作仍有选定环境和权限边界。[Code Mode provider][code-mode]、[宿主配置][code-mode-config]、[采样路径][turn-loop]。

### 6.2 harness 与执行环境可以分开部署

`EnvironmentManager` 持有环境集合和默认环境；`Environment` 组合执行后端、文件系统、HTTP 客户端、连接状态和本地运行路径。远程环境可以使用独立 exec-server，进程与文件系统共享相关连接和重连机制。无可用默认环境时，模型侧 shell／文件系统工具的可用性也会受影响。[环境管理器与后端][environment]。

exec-server 的职责是进程和文件系统服务，包含 PTY、输出流、输入写入和进程生命周期。它有自己的协议和连接生命周期，和承载会话协议的 App Server 分工不同。[执行服务说明][executor-readme]。

整体图 2 只表达模块接口，实际进程归属看图 5 至图 9。场景图将 EnvironmentManager／Environment 放在各自的运行时进程内，框外执行目标再按所选配置连接。实际命令可启动子进程，远程 exec-server、MCP 服务和 Code Mode 宿主还可能有自己的进程或主机边界；本地文件访问不能一概视为进程间消息。场景图中的外部目标分组仅为便于阅读，不表示其中组件共用一个进程。[执行服务][executor-readme]、[环境抽象][environment]、[Code Mode provider][code-mode]。

### 6.3 审批决定与操作系统限制

命令执行经过 `ToolOrchestrator` 协调：读取步骤的审批设置与环境权限，判断执行要求，取得必要决定，选择沙箱，运行工具；遭遇沙箱或网络拒绝后，再按策略判断是否能重试。代码为部分自动审批路径明确要求升级执行的权限重新审查，避免将较窄授权直接用于更宽权限。[执行编排与升级复核][orchestrator]。

平台实现承担技术限制。固定版本的 Core 说明列出 macOS Seatbelt、Linux Landlock／bubblewrap 路径和 Windows 受限令牌／提升后沙箱路径，并说明分离文件系统策略存在支持条件。具体使用哪个后端取决于操作系统、策略表达能力和配置，不能仅凭 `workspace-write` 名称推断全部细粒度行为。[平台执行条件][core-readme]。

官方文档也将 sandbox 的技术权限与 approval 的询问时机分别说明。命令网络、托管搜索、应用与 MCP 各有能力路径；命令网络控制不能自动证明所有外部服务均已隔离。[审批与安全说明][security-doc]。

## 7. 持久化、恢复与可观察性

本节说明对话历史经哪个接口写入和读取，以及客户端可见事件、持久历史与遥测记录在用途和恢复能力上的区别。

### 7.1 历史写入的接口边界

`ThreadStore` 统一线程历史和元数据操作，`LiveThread` 是活动会话使用的持久化句柄。其 `append_items` 先经历史保存路径，再由元数据同步逻辑观察条目并更新相应事实；原始 history append 与元数据变更有明确职责区分。默认本地存储用 rollout JSONL 保存历史，在可用时用 SQLite 保存可查询元数据，并保留兼容路径。[存储设计说明][store]、[`LiveThread` 写入实现][live]。

Core 通过句柄使用存储，接口也允许其他实现；本地后端的存在不能证明桌面同步或云端使用同一种数据库部署。`thread/resume`、`thread/fork` 与分页读取应按所用存储和客户端协议核对。[线程管理器依赖][manager]、[存储接口][store]。

### 7.2 事件、持久历史和遥测的用途

Core 事件、规范历史和追踪遥测记录的内容与保留目的不同，断线后能否恢复线程，要按对应的存储接口和写入路径判断。

| 信息 | 主要用途 | 对恢复的意义 |
| --- | --- | --- |
| Core `Event` 与 App Server 通知 | 展示进度、处理交互和报告运行状态 | 客户端要维护关联 ID；断线后通常还需查询历史 |
| 规范历史与元数据 | 恢复线程、分页读取和形成后续模型输入 | 由存储接口和具体写入路径保证，不能从显示增量推定耐久性 |
| 追踪与遥测 | 关联模型请求、工具耗时和执行决定 | 便于排查链路；本次未验证采集后端和生产观测数据 |

会话服务同时持有 telemetry、历史 trace、state DB 与存储句柄；输入、工具和采样路径也携带 thread、turn 和 call 等关联信息。它们在代码中相邻，但记录目的与保留策略不同。[会话服务][services]、[工具调用追踪][stream-tool]、[轮次追踪][regular]。

## 8. 扩展机制与集成选择

本节列出扩展可以进入系统的位置、多代理与 Goals 和 Queue 接回执行循环的方式，并按接入需求给出接口选择。

### 8.1 四种扩展位置

扩展可以通过 Skills 与插件、Hooks、Rust extension contributors，以及客户端协议与 SDK 四个位置接入；它们能改变的内容和生效条件各不相同。

| 位置 | 可以改变什么 | 代表实现与条件 |
| --- | --- | --- |
| Skills 与插件 | 为模型提供可复用流程、资源及工具能力 | skills、plugins 和 MCP 相关服务；按来源与配置加载 |
| Hooks | 在生命周期节点追加上下文、处理工具前后逻辑或参与收尾 | Core hook runtime 与工具注册表中有调用接点；具体事件能力按配置和处理器决定 |
| Rust extension contributors | 参与输入、上下文、工具、模型请求、线程／轮次生命周期等 | `ExtensionRegistry`；App Server 统一装配 Queue、Goals、MCP、Skills 等扩展 |
| 客户端协议与 SDK | 把运行时接入终端、业务应用或自动化流程 | App Server、TypeScript SDK、Rust `core-api` |

[扩展 API][extension-api]、[装配入口][extensions]、[Hooks 接点][hooks]、[工具注册表][registry]。这些位置具有不同权限与生命周期：技能文本由模型采用，hook 由宿主在接点调用，Rust extension 是运行时组合接口。

### 8.2 多代理、Goals 与 Queue 如何接回执行循环

多代理控制路径会解析父线程关系、继承配置和历史条件，并进行容量准入。子代理拥有自己的线程／会话和轮次；代理消息与状态通过控制接口协调。不能仅凭创建子代理就推断文件系统隔离，实际目录和环境仍需看对应配置。[子代理准入][spawn]、[线程管理器][manager]。

Goals 在空闲边界检查目标与续跑条件，再通过 `start_turn_if_idle` 提交续跑请求；Queue 同样在满足调度条件时把已保存输入提交为轮次工作。它们利用统一的线程与轮次接口扩展跨轮行为。具体目标状态、预算和队列可用性由扩展自身管理。[Goals 续跑][goal]、[Queue 派发][queue]、[扩展装配][extensions]。

### 8.3 集成时选哪一层

本报告讨论的 CLI 与 App Server 接入，可以从三类使用方式理解：直接使用 CLI、应用通过 TypeScript SDK 使用、外部应用直接接入服务。TUI／exec／app-server 是 CLI 启动角色，进程内／远程 Rust 客户端及自实现客户端是具体连接实现；它们在图 3 中组合为四条任务链，关系详见 1.2.1.1。

| 需求 | 接口选择 | 对应图 | 需要承担的部分 |
| --- | --- | --- | --- |
| 一次脚本、CI 或批处理工作 | codex exec | 图 5 | 输入、退出状态、输出消费和目录配置 |
| 终端内交互开发 | codex／TUI | 图 6 或图 9 | 输入、进度与审批交互；按配置选择嵌入或外部服务 |
| TypeScript 应用自动化 | Codex SDK | 图 7 | 任务结果及线程 ID；SDK 封装 CLI 子进程 |
| 持续会话嵌入产品 UI | 复用 Rust 远程组件，或自实现 App Server 协议客户端 | 图 3、图 8 | 服务目标、初始化、关联 ID、增量、反向请求及断连恢复 |
| 连接已有或远程运行时 | CLI／TUI 外部连接 | 图 9 | 端点、连接生命周期及服务端配置 |
| 运行供其他客户端连接的服务 | codex app-server | 图 8、图 9 的服务端 | 服务进程、传输与认证；用户 turn 由客户端发起 |
| Rust 中直接组合线程运行时 | core-api／ThreadManager | 本组图未展开 | 依赖、配置、认证、存储和生命周期装配 |
| 使用 OpenAI 托管 harness | Agents API | 第 9 节边界说明 | 业务工具及执行环境模式对应的生命周期 |

固定提交的 TypeScript SDK 实际构造 `codex exec --experimental-json`，恢复时附加 `resume` 和线程 ID，然后启动子进程。当前 SDK 标准实现自动启动 exec，并走本地进程内任务链；它未提供切换 TUI、app-server 或远程客户端的 SDK 入口。[SDK 启动实现][sdk-exec]、[SDK 说明][sdk-readme]。CLI 的交互、exec 与服务启动分支见第 2.1 节；其余接口的职责分别见 [App Server][app-doc]、[Rust 门面][core-api]及 [托管架构][agents-api]。

图 2 用于定位能力由哪个模块提供，图 3 用于选择接入方式并识别进程与服务实例，场景图再确定各场景的执行位置。SDK 到 CLI 的子进程边界、客户端到 App Server 的边界，以及工具到执行后端的边界需要分别处理。源码入口与协议相同，不代表这些部署共享同一个运行实例。[SDK 实现][sdk-exec]、[服务启动分派](https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L1289-L1376)、[执行环境][environment]。

## 9. 产品边界与公开实现范围

本节说明哪些部分可以从公开源码确认，以及托管 harness 与应用各自承担什么职责。

### 9.1 哪些部分可以从公开源码确认

CLI、App Server、Rust Core 和 TypeScript SDK 有可检查的源码或启动参数；IDE 扩展、托管 Codex Cloud、桌面界面与模型推理服务只能确认公开接入能力或客户端可见行为，不能据此还原内部实现。

| 部分 | 本次能确认的范围 | 证据边界 |
| --- | --- | --- |
| CLI、交互与非交互执行 | 命令分派、CLI 任务处理（TUI／exec）、App Server 服务启动、输出与交互事件消费 | 本地源码可直接检查 |
| App Server 与协议 | 初始化、线程管理、流式通知、审批交互、客户端接入 | 本地实现与官方协议文档均可检查 |
| Rust Core 与工具运行时 | 会话状态、模型请求、工具处理、环境选择、上下文与持久化接口 | 本报告的主要实现证据 |
| TypeScript SDK | 启动 CLI 子进程并消费事件，封装线程调用 | SDK 是集成入口；本次源码中的启动参数见第 8 节 |
| IDE 扩展、托管 Codex Cloud | 官方说明 IDE 扩展与 Codex cloud 未开源；可检查其公开接入能力 | 不能据此还原 UI 或云端调度实现 |
| 桌面产品界面 | 官方平台文章说明 App 复用开放 harness | 本次未取得桌面界面内部实现证据 |
| 模型推理服务 | 可检查客户端发送的请求及消费的事件 | 模型权重、推理集群、服务端路由内部实现不在本仓库证据范围内 |

官方开放组件清单将 CLI、SDK、App Server、技能和插件等分别列出。因此，“Codex 的整体架构”需要同时描述开放运行时与产品使用它的边界。[开放组件清单][open-source]、[仓库入口说明][repo-readme]。

### 9.2 托管 harness 与应用的职责

官方 Agents API 架构进一步公开了托管部署方式：OpenAI 运行 harness，应用提交任务并接收进度；执行环境可由 OpenAI 托管，也可由应用准备并连接 executor。文档中的 “application server” 指集成方业务服务，不能直接替换成本仓库的 `codex app-server`。这份文档证明部署职责可分离，没有证明托管控制面与本地 Core 在每个内部模块上完全相同。[Agents API 架构][agents-api]。

## 10. 从模块协作与执行链路归纳架构特点

Codex 的公开架构可以按五个职责理解：产品客户端负责交互，App Server 提供线程与轮次协议，Rust Core 推进 Agent 执行，模型服务提供推理，执行环境与外部工具完成实际操作。配置、历史存储和扩展机制贯穿这些部分。官方将其中管理上下文、模型调用、工具反馈和审批的运行系统称为 harness。开放代码覆盖 harness 和集成接口；模型及托管服务有各自的服务边界。[官方平台说明][platform]、[开放组件清单][open-source]。

以下设计取舍根据前述源码关系归纳，尚无本次性能测量结果。

| 设计 | 带来的能力 | 需要处理的复杂度 |
| --- | --- | --- |
| 多种客户端共享 App Server 语义 | UI 与批处理复用线程生命周期和交互机制 | 要处理内部事件、外部通知及兼容语义之间的转换 |
| 线程、轮次和步骤分别持有状态 | 可以在明确边界捕获环境、设置与能力快照 | 调试时必须追踪设置在哪个层次、哪个版本生效 |
| harness 与 executor 分开 | 同一执行逻辑可以接入不同位置的计算与文件 | 远程连接、权限、进程与文件生命周期都要独立管理 |
| 工具结果回到模型循环 | Agent 能利用命令输出与错误继续调整 | 停止条件、取消、预算和工具错误需要专门处理 |
| 存储和扩展采用接口组合 | 可以替换存储，按配置组合产品能力 | 本地默认实现不能代表所有产品部署；开关与接口版本增加验证范围 |

这些推断分别由共享客户端、步骤上下文、环境后端、轮次循环和存储／扩展接口支持。[共享客户端][client-facade]、[步骤快照][step]、[环境][environment]、[轮次][turn-loop]、[存储][store]、[扩展][extensions]。

建议按任务路径阅读源码：先看 CLI 与共享客户端，接着看 App Server 的 turn 请求转换，再看 `CodexThread`、`Session`、`RegularTask` 和 `run_turn`；随后沿一类工具读到 orchestrator 与环境后端，最后回查上下文、存储和扩展。这样能先理解工作如何推进，再进入专题机制。

## 11. 证据覆盖与实际验证

本轮于 2026-12-17 局部复查 M06：将工具关系图加入第 1.2.1.6 节，补齐四类工具信息的来源、保存、读取和注册过程，校准 ToolRegistry、ToolRouter、ToolCallRuntime 的持有关系、调用顺序与生命周期。第 2.6、3.1、4.5、5.2 和 6.1 节同步说明；新增图 4 后，原场景图 4—8 顺延为图 5—9，全文交叉引用同步调整。原有图片内容及 Rust 定义节选保留。

采用的源码仍为 openai/codex 提交 `3dbc6f86570ec10aaf1df2b1011912d47274622b`。本轮读取的是这一提交的干净 checkout，没有查询或升级为远端最新版。官方资料与官方原图沿用 2026-11-19 的快照，未在本轮重新访问，也没有据此确定该源码提交所属的产品发行版本。[固定提交][commit]。

| 核对范围 | 实际完成的验证 | 验证边界 |
| --- | --- | --- |
| 工具信息来源与保存 | 阅读内置 Handler 的名称／定义接口、MCP 发现与绑定及缓存、扩展提供者及三层状态、动态声明的内存读取与持久更新代码；区分模型定义、执行器和单次调用数据 | 固定源码的静态核对；未连接 MCP 服务或执行动态工具 |
| 对象关系与生命周期 | 核对 build_tool_router、StepContext 保存路由、ToolRouter 内含注册表、注册条目引用执行器、ToolCallRuntime 在重试循环前创建及其并发锁和异步引用 | 解释代码中的创建和持有范围，没有测量运行时释放时间、内存占用或并发性能 |
| 新图及图文一致性 | 采用此前已完成连线、碰撞、构图检查及视觉复核的 4800 × 2460 PNG；复核最终图片路径、文件一致性、图注位置与正文的数据方向、对象关系和生命周期 | 图 4 是对象关系与执行图，不是进程图；Core 代码边界仍见图 2，进程与实例归属见图 3 及图 5—9 |
| 原有内容与交叉引用 | 原图 1—3 及各场景图片的文件内容不变，原 Rust 代码块逐一比对；检查新增图号、章节层级、源码引用与本地链接 | 原有产品集成、源码归属和其他模块的证据继续沿用，未宣称全篇重新调研 |

图 2 的 53 处文件归属、21 个 crate 及其中 19 处 Core 内定位继续沿用前轮结果；其 37 条有向关系、零交叉布局也未在本轮改绘。两份历史 SVG 原样保留，本轮不执行删除或新增 SVG 附件。

本轮没有构建 Codex、运行上游测试、发起模型请求或执行真实工具任务。桌面客户端的具体传输、托管内部部署及运行性能、恢复和跨平台权限效果仍保持原有证据边界。本次校验通过表示局部说明和交付文件完成核对，不表示这些运行行为已经实测。

## 12. 来源与版本索引

官方资料的访问日期均为 2026-11-19；源码链接均固定到本报告采用的完整提交。OpenAI 平台文章发布于 2026-08-19，其余页面未采用未经核实的发布日期。文中的行号定位用于复查实现，滚动文档中的模型示例和产品命名不作为该源码提交的发行信息。

- [固定源码提交][commit]与 [Rust workspace][workspace]：仓库身份、版本及组件范围。
- [Codex as a platform][platform]、[Open Source][open-source]：产品、开放 harness 与托管边界。
- [Codex App Server][app-doc]：协议、生命周期、审批及接入方式。
- [Build skills][skills-doc]：技能组织、发现与渐进披露。
- [Agent approvals & security][security-doc]：审批、沙箱与网络控制的职责。
- [Agents API architecture][agents-api]：托管 harness 与执行环境的公开关系。

本轮工具模块源码复核日期为 2026-12-17，固定提交不变。新增定位覆盖工具计划构建、MCP 元数据／绑定／缓存、扩展工具接口、动态工具保存与转发，以及采样请求内的创建和持有关系；各主张在第 1.2.1.6 节就近引用。官方资料的原访问日期保持不变。

[commit]: https://github.com/openai/codex/commit/3dbc6f86570ec10aaf1df2b1011912d47274622b
[platform]: https://developers.openai.com/blog/codex-as-a-platform
[open-source]: https://learn.chatgpt.com/docs/open-source.md
[app-doc]: https://learn.chatgpt.com/docs/app-server.md
[skills-doc]: https://developers.openai.com/codex/skills.md
[security-doc]: https://learn.chatgpt.com/docs/agent-approvals-security
[agents-api]: https://developers.openai.com/api/docs/guides/agents-api/architecture.md
[repo-readme]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/README.md#L1
[workspace]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/Cargo.toml#L1-L135
[client-facade]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server-client/README.md#L1-L66
[cli-main]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/cli/src/main.rs#L1124-L1239
[tui-start]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/tui/src/lib.rs#L504-L563
[exec-start]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec/src/lib.rs#L1106-L1135
[manager]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/thread_manager.rs#L599-L628
[thread]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/codex_thread.rs#L210-L222
[session]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/session.rs#L70-L122
[session-io]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L457-L474
[services]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/state/service.rs#L52-L109
[step]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/step_context.rs#L26-L58
[turn-context]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn_context.rs#L344-L399
[turn-start]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/turn_processor.rs#L710-L750
[submission]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/handlers.rs#L615-L640
[regular]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tasks/regular.rs#L138-L178
[turn-loop]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L535-L850
[stream-tool]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/stream_events_utils.rs#L351-L422
[listener]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/request_processors/thread_lifecycle.rs#L534-L599
[terminal]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/bespoke_event_handling.rs#L1582-L1657
[model-client]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/client.rs#L294-L350
[api-readme]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-api/README.md#L1
[transport-readme]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-client/README.md#L1
[router]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/router.rs#L278-L433
[parallel]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/parallel.rs#L319-L346
[orchestrator]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/orchestrator.rs#L125-L206
[unified]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/runtimes/unified_exec.rs#L165-L245
[environment]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/src/environment.rs#L90-L111
[executor-readme]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/exec-server/README.md#L1-L95
[core-readme]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/README.md#L1-L115
[config-loader]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/config/src/loader/README.md#L1-L58
[agents-md]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agents_md_manager.rs#L65-L160
[world-agents]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/context/world_state/agents_md.rs#L44-L79
[context]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/context_manager/history.rs#L103-L150
[sampling]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/context_manager/sampling.rs#L1-L49
[compact]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/compact.rs#L75-L170
[compact-remote]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/compact_remote_v2.rs#L122-L176
[memories]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/memories/README.md#L1-L43
[store]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/README.md#L1-L35
[live]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/live_thread.rs#L241-L294
[extensions]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/extensions.rs#L49-L154
[extension-api]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/lib.rs#L59-L133
[hooks]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/hook_runtime.rs#L1-L110
[registry]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/registry.rs#L130-L205
[mcp]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/runtime.rs#L138-L191
[code-mode]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/code-mode/src/remote_session.rs#L44-L107
[code-mode-config]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/app-server/src/lib.rs#L620-L637
[spawn]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/agent/control/spawn.rs#L665-L705
[goal]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/goal/src/runtime.rs#L440-L509
[queue]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/queue/src/service.rs#L450-L487
[core-api]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core-api/src/lib.rs#L1-L110
[sdk-exec]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/src/exec.ts#L94-L206
[sdk-readme]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/sdk/typescript/README.md#L1-L95

[tool-plan]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/spec_plan.rs#L122-L210
[tool-plan-finalize]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/spec_plan.rs#L401-L588
[tool-model-specs]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/spec_plan.rs#L661-L695
[registered-tool]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/registry.rs#L440-L470
[builtin-tool-definition]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs#L94-L117
[mcp-tools-discovery]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/rmcp_client.rs#L879-L955
[mcp-tool-info]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/tools.rs#L27-L60
[mcp-tools-binding]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/codex-mcp/src/binding.rs#L42-L97
[mcp-tools-cache]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/mcp_tool_exposure.rs#L29-L233
[extension-tool-registry]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/registry.rs#L161-L174
[extension-tool-contributor]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/ext/extension-api/src/contributors.rs#L417-L445
[extension-tools-for-step]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/spec_plan.rs#L382-L399
[dynamic-tool-model]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/protocol/src/dynamic_tools.rs#L13-L63
[dynamic-tool-state]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/session.rs#L679-L682
[dynamic-tool-update]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/thread_settings.rs#L24-L57
[dynamic-tool-registration]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/spec_plan.rs#L1662-L1695
[dynamic-tool-handler]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/handlers/dynamic.rs#L123-L179
[thread-store-interface]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/thread-store/src/lib.rs#L1-L6
[dynamic-tool-rollout]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/rollout/src/recorder.rs#L964-L1018
[step-tool-plan]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mod.rs#L4643-L4688
[tool-execution-lifetime]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L1967-L2000
[tool-feedback]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/turn.rs#L2903-L2929
[dynamic-tool-restore]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/session.rs#L1602-L1610
[extension-tool-adapter]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/tools/spec_plan.rs#L1714-L1738
[local-rollout-path]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/rollout/src/recorder.rs#L1579-L1630

[mcp-call-preparation]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/session/mcp_runtime.rs#L59-L73

[mcp-call-context]: https://github.com/openai/codex/blob/3dbc6f86570ec10aaf1df2b1011912d47274622b/codex-rs/core/src/mcp_tool_call.rs#L196-L219
