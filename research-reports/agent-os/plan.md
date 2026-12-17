---
kind: research-plan
theme: agent-os
title: Agent OS 调研计划
status: active
created_at: "2026-11-18"
updated_at: "2026-12-17"
created_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
updated_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
changes:
  - "2026-12-17 r49 统一工作分类定义与任务标注，支持一项工作归入多类。"
---

# Agent OS 调研计划

## 研究范围与分类

本计划关注 Agent 与操作系统如何分工。这里的 **Agent** 指能围绕目标连续调用工具、观察执行结果并决定下一步的程序。**Agent 原生**指系统在设计交互入口、执行环境或权限机制时，直接考虑了这类程序的工作方式。清单既收录整套系统，也收录能解释某项系统机制的论文、组件和对照案例。

例如，人可以在 Omarchy 桌面上指挥 Agent 修改配置；Mola Core 则把 Omarchy 装进虚拟机，让 Agent 拥有自己的桌面，人需要时再接手。两者可以使用相同的软件，研究问题却不同：前者关心人怎样使用系统，后者关心谁控制哪一个桌面。

| 研究方向 | 主要问题 | 待调研 |
| --- | --- | --- |
| [面向人的 Agent OS](#tasks-1) | 人怎样通过 Agent 使用计算机？关注桌面、发行版、应用入口和实体终端如何承接用户意图。 | 31 项 |
| [面向 Agent 的 OS](#tasks-2) | 系统怎样承载 Agent 任务？关注内核或运行时怎样提供工具接口、分配资源、限制权限并恢复状态。运行时是执行过程中管理请求、状态和资源的软件层。 | 75 项 |
| [面向人机协作的 Agent OS](#tasks-3) | 人与 Agent 怎样共同完成一项工作？关注双方共享哪些文件、账号或桌面，谁可以输入、接管和交还，以及交接后任务怎样继续。 | 16 项 |

每项工作按主要研究问题在一个小节登记，工作分类可多选。下列[已有调研成果（2 项）](#completed-research)单独列出，表中待调研数合计 122 项。

**表内标记**　“计划调研视角”说明准备从论文（`paper`）、源码（`open-source`）、产品（`product`）或评测（`benchmark`）中的哪些角度开展调研。只有计划核对实现时，才把源码列为视角。“相关对象”或“关联对象”指向其他子类中的同一项工作。

P0（首轮必查）、P1（优先调研）、P2（专题补充）、P3（暂缓）表示调研次序。“高／中／低”表示已有证据支持的传播或采用程度。例如，一项影响力较低的工作也可能列为 P1，因为它的源码能直接检验某个关键机制。状态栏的 `planned` 表示已列入待查，`deferred` 表示暂缓，“已完成”对应成果表中的报告。

## 工作分类

按下表给每项工作选择一个或多个分类，多选用顿号分隔。原有小节编号保留，例如第 2.9 节“身份、授权与安全”在表中简写为“身份与授权安全”。

| 工作分类 | 判断依据 |
| --- | --- |
| 个人操作系统架构 | 看整台个人电脑如何组织用户目标、应用和个人数据。[1.1 详解](#tasks-1-1) |
| Agent 原生发行版 | 发行版把操作系统组件、默认服务和工具打包成可安装或启动的环境。[1.2 详解](#tasks-1-2) |
| 桌面与工作环境 | 人登录电脑后怎样与 Agent 一起工作。[1.3 详解](#tasks-1-3) |
| 自然语言与生成式界面 | 自然语言界面把描述转成操作；生成式界面还可按任务生成表单、视图或应用。[1.4 详解](#tasks-1-4) |
| 应用模型与软件生态 | 这里的应用模型指软件向系统声明角色、动作和权限的方式。[1.5 详解](#tasks-1-5) |
| 个人智能与多设备系统 | 以同一个人的身份、数据和持续任务为中心，关注切换设备或底层模型后，哪些记忆、权限和工作进度仍可沿用。[1.6 详解](#tasks-1-6) |
| 专用硬件与终端 | 人通过语音终端、按键或桌边小屏等设备交代任务和接收反馈。[1.7 详解](#tasks-1-7) |
| 基础理论与系统抽象 | 系统抽象是运行时可以识别并管理的单位，例如一次任务、一个可委派的权限或一笔资源预算。[2.1 详解](#tasks-2-1) |
| 原生内核 | 看 Agent 所需的隔离、授权或调度怎样由内核执行。[2.2 详解](#tasks-2-2) |
| 进程与运行时 | 看宿主操作系统之上如何启动、调度和恢复 Agent 任务。[2.3 详解](#tasks-2-3) |
| 专用计算机与虚拟化 | 看怎样为 Agent 提供可操作的计算环境，例如容器、虚拟机或远端桌面。[2.4 详解](#tasks-2-4) |
| 文件系统与上下文 | 上下文指 Agent 处理当前任务时可以读取的信息。[2.5 详解](#tasks-2-5) |
| 记忆管理 | 记忆管理关心哪些信息值得跨步骤或会话保留，何时更新、取回或遗忘，以及谁可以读取。[2.6 详解](#tasks-2-6) |
| 调度与资源管理 | 调度决定下一步先运行哪个任务，资源管理决定它可以占用多少内存、算力或调用预算。[2.7 详解](#tasks-2-7) |
| 状态管理与可靠执行 | 从中断、出错或尝试多个分支的任务出发，检查哪些状态可以保存、重试和回滚。[2.8 详解](#tasks-2-8) |
| 身份与授权安全 | 沿一次工具调用追踪谁发起、获准访问什么资源，以及由哪个组件放行、拒绝或撤销权限。[2.9 详解](#tasks-2-9) |
| 系统调用与通信接口 | 系统调用是程序请求内核服务的入口；本类也涵盖由运行时或应用提供的动作接口。[2.10 详解](#tasks-2-10) |
| 可观测性与系统验证 | 可观测性帮助解释一次执行中时间和资源花在哪里；系统验证检查某项约束在指定条件下是否成立。[2.11 详解](#tasks-2-11) |
| 具身执行 | 具身执行把任务落实到机器人等实体设备的感知和动作上。[2.12 详解](#tasks-2-12) |
| 共用一个系统 | 人和 Agent 在同一套桌面系统或应用中操作。[3.1 详解](#tasks-3-1) |
| 分别使用独立系统 | Agent 有单独的操作环境，可以是一台虚拟机、独立图形会话或另一名本机用户的桌面。[3.2 详解](#tasks-3-2) |
| 共享工作空间 | 看双方共同操作哪份文件、目录或任务产物。[3.3 详解](#tasks-3-3) |
| 任务委派与协同执行 | 委派关心“下一步由谁负责”。[3.4 详解](#tasks-3-4) |
| 人工干预与控制权转移 | 接管关心“现在谁能操作”。[3.5 详解](#tasks-3-5) |
| 代理身份与信任 | 看 Agent 代表谁做事、哪份授权随任务传递，以及什么结果需要本人确认。[3.6 详解](#tasks-3-6) |
| 跨系统状态与恢复 | 这里串看多个子类共有的恢复问题：桌面、工作区或执行者切换后，哪些状态可以接续，哪些外部动作仍然有效。[3.7 详解](#tasks-3-7) |
| 一人多 Agent 与团队协作 | 看一个人或团队同时协调多个 Agent 或多台工作机时，怎样安排任务、区分各自账号，并找到需要人工介入的会话。[3.8 详解](#tasks-3-8) |
| 跨设备协作 | 聚焦同一项工作怎样跨本机、其他设备或云端执行。[3.9 详解](#tasks-3-9) |

## 对象与任务

<a id="completed-research"></a>

### 已有调研成果

| ID | 研究对象 | 计划调研视角 | 工作分类 | 所属分类（方向／子类） | 状态 | 实际成果 | 工作简介 | 影响力及依据 | 调研范围与验收 | 缺口与下一步 | 调研人 | 调研或修订时间（北京时间） | 实际 run_id | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T001 | <a id="work-muse"></a>Muse Gadget SDK | open-source | 专用硬件与终端 | [面向人／1.7 专用硬件与终端](#tasks-1-7) | 已完成 | [Muse Gadget SDK 调研](muse-gadget-sdk__20261118-155515/report.md)。完成三张 Mermaid 图的渲染和报告文件校验。初版通过 Linux 103 项测试及 ESP32 源码契约 37 项检查，r3 另通过两项 Linux Link 模拟 VM 测试。 | Muse Gadget SDK 面向制作按钮、小屏、传感器和执行器的开发者。它让外部硬件向 Muse 暴露能力，也能把设备事件送回服务。用户因此可以通过实体设备参与 Agent 任务。<br>设备端 SDK 和固件承担连接、配对、消息收发与本地执行，Link 调用把外部请求送到已暴露的能力。消息被确认、设备执行完成和用户看到结果是三个不同时间点。云端如何选择工具尚缺直接证据。 | **中**　[muse-gadget-sdk · 3,111 Star、747 Fork](https://github.com/facebookincubator/muse-gadget-sdk)。可确认 SDK 在开发者中的传播，第三方硬件出货与部署量未知。 | 以提交 `6a44074` 为基线，覆盖参考报告的七个主题、原图及设备端协议、场景和扩展机制。设备端依据固定提交，云端行为依据官方资料。[官方仓库](https://github.com/facebookincubator/muse-gadget-sdk)（2026-11-18） | 正式 Muse App 的令牌申请顺序、VM 内部路由和工具选择策略缺直接证据。实机配对、通话和固件联调留待可用设备及服务环境。 | technologyHu | 2026-11-18 15:55:15 | 20261118t074654z-19edf162 | muse-gadget-sdk |
| T002 | <a id="work-hachi"></a>HachimoDock | open-source | 专用硬件与终端 | [面向人／1.7 专用硬件与终端](#tasks-1-7) | 已完成 | [HachimoDock 调研](hachimodock__20261119-203934/report.md)。追踪六类场景、外部 Agent 协作、米家回读与 PetUI 组件制作，含架构、部署和场景时序图及官方演示。报告汇总注册表 5 项、语音平台条件 3 项、米家前端 4 项离线测试。 | HachimoDock 给编程 Agent 增加一个桌边小屏。用户可以跟随任务、用按键把语音送入编程会话，或切换到独立宠物对话，通过已授权的工具控制家居设备。<br>ESP32-P4 设备承担显示、输入和音频，电脑客户端连接外部会话及服务。编程入口先产生待确认草稿，家居入口可以执行写入并回读状态。同一句话从不同入口发出，生效条件不同。 | **中**　[HachimoDock · 1,148 Star、146 Fork](https://github.com/ai-maker-lab/HachimoDock)。已有可见的社区关注，第三方实际部署量未知。 | 按官方 v0.1.241 / R287 核对源码、协议和组件包，覆盖设备分工、会话、语音、家居控制与扩展。自有代码受非商业许可限制。[官方发布页](https://github.com/ai-maker-lab/HachimoDock/releases/tag/v0.1.241) | 真实米家账号和灯具联调、实机、在线服务、MiMo Desktop 平台差异与发行二进制复现待验证。 | technologyHu | 2026-11-19 20:39:34 | 20261119t122848z-0be04ea6 | hachimodock |

影响力评估于 2026-12-14；量化数据以 2026-12-10 的快照为主，各条目注明的其他日期沿用其来源。

<a id="human"></a>
<a id="tasks-1"></a>

### 一、面向人的 Agent OS（31 项）

[1.1 个人操作系统架构](#tasks-1-1) · [1.2 Agent 原生发行版](#tasks-1-2) · [1.3 桌面与工作环境](#tasks-1-3) · [1.4 自然语言与生成式界面](#tasks-1-4) · [1.5 应用模型与软件生态](#tasks-1-5) · [1.6 个人智能与多设备系统](#tasks-1-6) · [1.7 专用硬件与终端](#tasks-1-7)

<a id="section-1-1"></a>
<a id="tasks-1-1"></a>

#### 1.1 个人操作系统架构

看整台个人电脑如何组织用户目标、应用和个人数据。本类既有可构建的系统，也有提出整体分工的架构论文。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T006 | P0 | <a id="work-aohp"></a>AOHP · Android Open Harness Project<br>[论文](https://arxiv.org/abs/2606.23449) · [仓库](https://github.com/aohp-os/aohp) | open-source | 个人操作系统架构 | AOHP 面向希望修改手机系统的研究者。它提供可构建的 Android 分支，用来研究助手如何组合多个应用服务、少走界面操作步骤，同时限制个人信息流向。<br>项目在 AOSP 上加入个性化服务组合、减少重复界面操作的调用接口和信息流控制。这样可以同时改变用户看到的入口、Agent 获取能力的方式和数据传递规则，又能沿用 Android 应用生态。初步实验中，作者报告任务完成率提高、Token 成本降低 51.55%，结果取决于任务集和基线。 | **中**　Android 分支和论文分别有社区关注与学术引用；商用终端采用情况未知。<br>[被引 3 次](https://api.openalex.org/works/W7165681941?select=title,cited_by_count,doi) · [aohp · 164 Star、21 Fork](https://github.com/aohp-os/aohp) | 跨应用调用是判断 Agent 能力应放在哪一层的核心问题。沿 Android 分支追踪一次服务发现、授权和返回，确定哪些步骤确实依赖系统框架。 | planned | aohp |
| T013 | P1 | <a id="work-personal"></a>Personal AgentOS<br>[论文](https://arxiv.org/abs/2603.08938) | paper | 个人操作系统架构 | 这篇论文讨论个人电脑如何围绕用户持续交代的目标来组织应用。例如筹备出差时，用户只说明行程和偏好，系统负责找日历、行程和预订服务，并把需要确认的决定交还给人。<br>自然语言入口把请求交给 Agent Kernel。它拆分任务、检索技能、协调执行，再利用个人知识图谱解释“常住的酒店”等指代。作者把重复工作流发现、技能推荐和偏好更新归结为数据挖掘问题。 | **低**　已出现少量学术引用。公开依据为架构提案，可安装实现与跨应用授权标准仍待确认。<br>[被引 6 次](https://api.openalex.org/works/W7134941599?select=title,cited_by_count,doi) | 用架构提案整理入口、个人数据和确认权的分工，再与 AOHP 的可运行路径核对，能区分愿景和已有系统能力。 | planned | personal-agentos |
| T028 | P1 | <a id="work-llmos"></a>LLM as OS, Agents as Apps<br>[论文](https://arxiv.org/abs/2312.03815) | paper | 个人操作系统架构 | 论文提出“模型像操作系统、Agent 像应用”的分工，试图解释许多不同助手为什么可以建立在同一个通用模型之上，以及开发者可以共享哪些能力。<br>模型承担理解、推理和协调任务的公共职责，Agent 再加入领域知识、工具与任务规则。作者据此讨论应用开发、资源共享和访问管理。这里的 OS 是架构类比，底层机器仍由传统系统运行。 | **中**　论文已有数十次引用，AIOS 延续了其中的调度与系统调用设想。<br>[被引 73 次](https://api.openalex.org/works/W4389500792?select=title,cited_by_count,doi) · [AIOS 实现](#work-aios) | 有可查引用及 AIOS 的后续实现。与 AIOS 配套阅读，优先识别“模型即 OS”的哪些主张已经成为可调用接口。 | planned | llm-as-os-agents-as-apps |
| T099 | P2 | <a id="work-p2os"></a>Prompt-to-OS<br>[论文](https://arxiv.org/abs/2310.04875) | paper | 个人操作系统架构 | Prompt-to-OS 探讨一种通用交互方式。用户描述想得到的结果，计算机按请求组织处理内容、生成界面或调用现有软件，减少学习各个应用菜单的负担。<br>方案让多个生成模型分担理解请求、产生内容和衔接软件功能的工作。比如用户提出制作材料的要求后，系统可以组合文本、图像与已有工具。固定功能与临时生成的功能可以并存。 | **中**　已有十余次学术引用。当前证据覆盖交互设计，生成界面的稳定性和复用成本仍待验证。<br>[被引 16 次](https://api.openalex.org/works/W4391923572?select=title,cited_by_count,doi) | 为自然语言入口提供早期设计对照。生成式界面专题可检查它对界面持久性和操作反馈的假设。 | planned | prompt-to-os |

<a id="section-1-2"></a>
<a id="tasks-1-2"></a>

#### 1.2 Agent 原生发行版

发行版把操作系统组件、默认服务和工具打包成可安装或启动的环境。这里关注安装完成后，Agent 如何随系统启动、以什么权限工作。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T005 | P1 | <a id="work-herald"></a>Herald OS<br>[仓库](https://github.com/iamlukethedev/Herald-OS) | open-source | Agent 原生发行版 | Herald OS 将 Hermes Agent 放在日常操作的入口。用户可以说出或输入要求，让系统查找文件、打开程序、安排例行任务，或在用户观察下构建软件。<br>Hermes 负责理解任务和调用工具，发行版把它与本机程序、文件、语音入口和变更许可连接起来。核心设计问题是常驻助手怎么获得持续工作的权限，以及用户怎样干预正在改变系统的动作。 | **中**　在早期发行版中已有较多关注。作者标注 Alpha，并说明项目独立于 Nous Research；稳定装机量未知。<br>[Herald-OS · 682 Star、113 Fork](https://github.com/iamlukethedev/Herald-OS) | 常驻助手随发行版启动，提供 Omarchy 之外的权限对照。先核对服务身份与用户撤权路径，再判断发行版打包增加了哪些能力。 | planned | herald-os |
| T014 | P1 | <a id="work-agentlinux"></a>AgenticLinux<br>[仓库](https://github.com/agenticlinux/agenticlinux) · [设计](https://ericcurtin.github.io/2026/09/18/announcing-agenticlinux/) | open-source | Agent 原生发行版 | AgenticLinux 面向在本机并行使用多个编程 Agent 的开发者。系统把助手、模型管理、并行操作工具和 Docker 沙箱放进可启动桌面，方便在不同机器上取得相近的初始配置。<br>发行版基于 Fedora，用 bootc 将操作系统作为镜像发放。升级时准备新镜像，失败后可以切回旧版本。需要区分系统镜像、用户目录和沙箱内部状态。回退系统版本未必能撤回 Agent 修改的项目文件。 | **低**　仓库可见关注有限。已公开发行版与 Docker Sandboxes 的集成，长期装机量未知。<br>[agenticlinux · 62 Star、6 Fork](https://github.com/agenticlinux/agenticlinux) | 整体项目传播较早，但发行版集成 Docker Sandboxes 提供了可核查的对照。与 Omarchy 比较同一开发任务的默认隔离。 | planned | agenticlinux |
| T015 | P1 | <a id="work-aos"></a>AOS · realadeel（Yocto 发行版）<br>[仓库](https://github.com/realadeel/aos) | open-source | Agent 原生发行版 | realadeel 的 AOS 为边缘设备构建一套以语音和文字为主要入口的 Linux 系统。用户可以请求设备执行操作，开发者则可以分别替换模型、语音服务和硬件能力。<br>Yocto 将功能分层打进系统镜像。后台服务通过 D-Bus 通信，能力请求经过策略判断、代理执行和审计记录。部分服务缺失时，其他能力可以继续工作，例如没有语音输入时仍可保留文字入口。 | **低**　Yocto 发行版仍处早期，量产设备采用未知。计数归属 realadeel 仓库，与 Sharma 和 Shah 的同名论文分别统计。<br>[aos · 1 Star、0 Fork](https://github.com/realadeel/aos) | Yocto 镜像把模型服务、设备能力和授权配置放在同一条链上。可作为整机重组的对照，先核对构建入口及一个设备请求。 | planned | aos-realadeel |
| T016 | P2 | <a id="work-tensor"></a>TensorAgent OS<br>[仓库](https://github.com/viralcode/tensoragentos) | open-source | Agent 原生发行版 | TensorAgent OS 面向希望直接启动一台 AI 计算机的用户。系统提供可启动镜像和虚拟机镜像，用户可用自然语言管理文件、软件包、后台服务和部分设备。<br>项目从 Ubuntu 用户空间构建镜像，通过工具层连接进程、网络、硬件信息与系统服务，还提供支持 WebMCP 的浏览器。模型提出动作，具体操作由 Linux 接口和工具完成。 | **低**　镜像仓库有少量关注，独立部署量和跨硬件兼容性未知。<br>[tensoragentos · 28 Star、5 Fork](https://github.com/viralcode/tensoragentos) | 补充镜像化部署路线。对硬件兼容性有具体疑问时，查镜像在不同设备上如何暴露本机管理能力。 | planned | tensoragent-os |
| T103 | P3 | <a id="work-ainix"></a>AINIX<br>[仓库](https://github.com/ANFAIA/AINIX) | open-source | Agent 原生发行版 | AINIX 是一个极简发行版实验，尝试让 Agent 同时承担首次配置向导、登录后的命令入口和部分常驻管理职责。它探索一台机器最少需要哪些软件，才能让 Agent 从开机开始工作。<br>设计借鉴 Android 的分层思路，用 Nix 描述构建过程，引入 MAX 与 Mojo 作为运行技术，并尝试用 Agent 承接传统应用层的职责。代码和面向编程助手的说明共同描述系统如何组装。 | **低**　快照时仓库尚无 Star 或 Fork。公开的是启动链概念验证，长期运行情况未知。<br>[AINIX · 0 Star、0 Fork](https://github.com/ANFAIA/AINIX) | 等有可重复的构建记录和连续运行样本，再投入极简启动链的验证。 | deferred | ainix |
| T104 | P3 | <a id="work-nix"></a>Agent OS · Dillon DeVoe<br>[仓库](https://github.com/dillondevoe/agent-os) | open-source | Agent 原生发行版 | Dillon DeVoe 的实验系统开机后直接进入本地 AI 命令环境。用户可以用对话调整设置，让助手读写以 Markdown 保存的记忆，并在离线条件下继续处理本机事务。<br>系统以 NixOS 描述机器配置，由本地模型和工具执行请求。默认封闭配置用出站网络规则限制外联，同时提供较开放的配置。这样可以把“本地推理”和“能否联网”拆成两个可检查的问题。 | **低**　本地离线系统仍处早期，独立部署及安全评估记录待核实。<br>[agent-os · 3 Star、1 Fork](https://github.com/dillondevoe/agent-os) | 离线部署或限制出站访问成为选型条件时，核对本机模型和网络策略的实际边界。 | deferred | agent-os-dillon-devoe |
| T105 | P3 | <a id="work-tensorlocal"></a>AIOS · rwrife<br>[仓库](https://github.com/rwrife/aios) | open-source | Agent 原生发行版 | rwrife 的 AIOS 保留桌面，同时把对话启动器作为统一入口。用户可以打字、使用语音、调用浏览器工具，或按需打开应用。基本对话可在本机完成。<br>系统基于 Alpine Linux 和原生 Qt 桌面，把模型选择、应用启动与工具调用放到同一工作空间。需求超过本机算力时，可以切换模型或连接外部服务，数据边界也随之变化。 | **低**　当前仓库的可见关注较小。该桌面实验与 agiresearch 的 AIOS 分别统计。<br>[aios · 5 Star、1 Fork](https://github.com/rwrife/aios) | 本地与远端模型的切换成为关键约束时，再用它检验对话式桌面保留哪些状态。 | deferred | aios-rwrife |
| T106 | P3 | <a id="work-jongos"></a>AgentOS OS Prototype · Jongtae<br>[仓库](https://github.com/Jongtae/agentos-os-prototype) | open-source | Agent 原生发行版 | 这是 Jongtae 较早的无显示器系统原型。用户可以通过终端、网页或消息渠道发出要求，并查看回复和操作记录。它关注系统启动后由谁持续接收并执行工作。<br>不同入口汇入意图分派模块，再调用对应能力，保存执行证据和活动日志。仓库推荐先通过容器体验运行时。容器能跑通请求，并不能单独证明完整镜像的启动链和设备支持。 | **低**　早期原型的仓库与迁移说明可追溯。该仓库的关注度只归本原型，后继个人运行时另列。<br>[agentos-os-prototype · 1 Star、1 Fork](https://github.com/Jongtae/agentos-os-prototype) | 系统启动链由此早期原型覆盖，后续个人运行时已在单独条目中收录。需要对照启动镜像与后继代码时，再追踪迁移前后的任务入口。 | deferred | agentos-os-prototype-jongtae |

<a id="section-1-3"></a>
<a id="tasks-1-3"></a>

#### 1.3 桌面与工作环境

这里看人登录电脑之后怎样与 Agent 一起工作。例如在 Omarchy 中，窗口布局、终端和配置脚本决定了人怎样在多个任务间切换。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T003 | P0 | <a id="work-om"></a>Omarchy<br>[官网](https://omarchy.org/) · [手册](https://omarchy.org/manual/ai/) · [仓库](https://github.com/omacom/omarchy) | open-source | 桌面与工作环境 | Omarchy 是围绕开发者日常工作组织的 Linux 发行版。人可以在自动排列的窗口中同时查看代码、终端和多个 Agent，切换任务、管理模型与账号，也可以让 Agent 帮忙改变桌面本身。<br>它把 Arch Linux、Hyprland、快捷键、命令脚本和多种 Agent 工具预先组织好。随系统提供的 Skills 告诉 Agent 如何按本发行版的约定修改配置。例如调整顶栏时，模型可以先读对应说明，再调用已有工具。桌面会话与硬件仍由 Linux 管理。 | **高**　镜像下载和仓库关注均有记录。独立项目 Mola Core 直接采用 Omarchy 桌面镜像；下载量按镜像折算，活跃桌面用户数未知。<br>[Mola Core 的镜像说明](https://github.com/obaid/mola-core) · [omarchy · 48,398 Star、6,587 Fork](https://github.com/omacom/omarchy) · [Quattro 镜像下载折算超过 20 万次（2026-09）](https://sg.omarchy.org/news/2026/09/quattro-crosses-200000-iso-downloads/) · [Mola Core](#work-core) | 它既是人使用的发行版，又实际成为 Mola 的来宾桌面。同一环境可作共用与分开的基线，先追踪一次桌面修改以及实际执行身份。 | planned | omarchy |
| T058 | P2 | <a id="work-claudeos"></a>claudeos · heytcass<br>[仓库](https://github.com/heytcass/claudeos) | open-source | 桌面与工作环境 | 这个个人 NixOS 桌面把 Agent 用于维护机器本身。服务出错后，助手可以读取诊断信息、提出配置修改、提交审查，并按限定条件处理部分小改动。<br>Nix 让系统配置可以版本化。助手通过专用工具查找真实配置选项、读取运行健康信息，把修复写成可审阅的代码变更。部分路径还要经过构建、范围限制和复核。配置能构建与故障已消失需要分别检查。 | **低**　能确认的是作者在自己的 NixOS 桌面上使用，第三方机器采用情况未知。<br>[claudeos · 2 Star、0 Fork](https://github.com/heytcass/claudeos) | 在自动维护系统的专题里，检查改动怎样由人工审批转为自动合并，补充运行期间修改宿主的案例。 | planned | claudeos |
| T059 | P2 | <a id="work-kin"></a>KinetixOS<br>[仓库](https://github.com/AstraeusAI/KinetixOS) | open-source | 桌面与工作环境 | KinetixOS 希望用户能在 Linux 桌面里直接布置和观察任务。桌面面板负责对话、配置模型和展示运行情况，后台 Agent 可以操作窗口、输入设备和文件。<br>Quickshell 提供界面，常驻运行时经本地套接字接收请求，组织步骤、上下文压缩、日志和策略检查。部分情况下界面可退回直接执行，因此需要分别核对两条路径的权限和记录。 | **低**　快照时仓库尚无 Star 或 Fork，也未找到独立采用记录。<br>[KinetixOS · 0 Star、0 Fork](https://github.com/AstraeusAI/KinetixOS) | 取桌面面板与后台执行分开的路线，专题复查服务失效时人从哪里接手。 | planned | kinetixos |
| T060 | P3 | <a id="work-fab"></a>Fab OS<br>[仓库](https://github.com/PatienceAIiN/fab-os) | open-source | 桌面与工作环境 | Fab OS 面向希望继续使用常规 Linux 软件、又能用一句话交办跨应用任务的人。桌面提供统一输入栏，可以请求查资料、整理文档或准备邮件，并在需要时确认操作。<br>它以 Ubuntu 26.04 LTS 和 KDE Plasma 6 的 Wayland 桌面为基础，把任务入口和本机工具执行整合进桌面。原有应用仍然可用，用户可以在自动执行后回到熟悉的界面检查结果。 | **低**　仓库标注预发布，公开关注有限。产品站核查时访问超时，活跃用户数未核实。<br>[fab-os · 1 Star、0 Fork](https://github.com/PatienceAIiN/fab-os) | 常规图形桌面已有对照。待有可访问发布物和完整接管演示时，再核实预发布能力。 | deferred | fab-os |
| T107 | P3 | <a id="work-synth"></a>Synthesis OS<br>[仓库](https://github.com/GastonGelhorn/Synthesis-OS) | open-source | 桌面与工作环境 | Synthesis OS 是 macOS 上的本地桌面交互层。用户用自然语言提出请求，系统可借助本机工具处理文件、邮件、应用和网页，并把工作呈现在空间化界面中。<br>桌面层把请求分派给可调用 macOS 工具的 Agent，再将不同操作及结果放进工作空间。它沿用宿主系统的应用与访问能力，所以评估时应跟踪真实授权在哪个系统组件发生。 | **低**　项目为 Alpha，仓库有少量关注，规模化使用未核实。<br>[Synthesis-OS · 10 Star、0 Fork](https://github.com/GastonGelhorn/Synthesis-OS) | 若要判断在 macOS 上只改桌面交互能做到什么，再核对其 Alpha 版本。 | deferred | synthesis-os |

<a id="section-1-4"></a>
<a id="tasks-1-4"></a>

#### 1.4 自然语言与生成式界面

自然语言界面把描述转成操作；生成式界面还可按任务生成表单、视图或应用。关键在于界面上的结果怎样对应到真实的文件或服务。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T061 | P2 | <a id="work-instant"></a>Instant OS<br>[仓库](https://github.com/CasingAI/instant-os) | open-source | 自然语言与生成式界面 | Instant OS 探索一种可按任务临时生成内容和应用的桌面。用户既能打开按需产生的邮件、新闻和应用界面，也能操作真实文件、网页及代码仓库。<br>系统让模型和人使用同一套窗口、文件、终端与网络能力，集中管理模型账号、用量和调用事件。界面中的内容可能由模型生成，也可能来自外部服务，来源和写入回执因此格外重要。 | **低**　仓库关注有限，尚缺外部采用记录。<br>[instant-os · 1 Star、0 Fork](https://github.com/CasingAI/instant-os) | 该桌面目前公开关注较小，AOHP 与 Veda 已覆盖系统动作接口。需要专门区分生成内容和真实回执时再对照。 | planned | instant-os |
| T108 | P3 | <a id="work-intent"></a>OpenIntentOS<br>[仓库](https://github.com/OpenIntentOS/OpenIntentOS) | open-source | 自然语言与生成式界面 | OpenIntentOS 为希望用自然语言串起多个服务的用户提供常驻执行程序。用户从聊天等入口描述目的，程序选择模型和适配器完成操作，并能在机器重启后继续提供服务。<br>项目以 Rust 实现，可安装为宿主系统服务。模型负责解释请求，适配器连接工具和消息渠道，多个模型提供方之间可以切换。系统能力取决于所接的适配器及其凭证。 | **低**　当前仓库关注有限，尚无其他发行版广泛采用其意图接口的证据。<br>[OpenIntentOS · 4 Star、0 Fork](https://github.com/OpenIntentOS/OpenIntentOS) | 当研究转向跨宿主的意图分派协议时，再追踪一次请求在不同执行端的语义。 | deferred | openintentos |

<a id="section-1-5"></a>
<a id="tasks-1-5"></a>

#### 1.5 应用模型与软件生态

这里的应用模型指软件向系统声明角色、动作和权限的方式。关注第三方应用或技能怎样接入，以及 Agent 如何发现并调用它们。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T026 | P1 | <a id="work-linkee"></a>灵玑 OS（LinkeeOS）<br>[研发方](https://www.tlaic.ac.cn/research/) · [社区](https://linkee.ac.cn/) · [织语](https://tlaic.ac.cn/research/d3917488-adf7-4699-9d23-107e89ecc487) · [发布与案例](https://kfqgw.beijing.gov.cn/ywdt/kjcgzhgd/kjqy/202612/t20261204_4967323.html) | product | 应用模型与软件生态 | 北京通明湖信息技术应用创新中心于 2026 年 12 月 1 日发布灵玑 OS V1.0。它面向已有大量业务软件的组织，让 Agent 跨软件调用能力、积累组织记忆、协作执行任务。这里研究的是跨系统的软件能力和运行管理层。<br>以“织语”为例，研发方介绍了代码分析、按业务场景拆分功能、协议适配和技能管理。一个园区巡检流程可以把查询、告警和运维动作拆开复用。后续要查接口如何登记、旧账号权限如何延续、跨系统失败后怎样确认结果。 | **中**　研发方披露了智慧园区合作，支持特定场景的落地判断。用户数和持续使用时间未知；完整系统的构建仓库、统一许可证和独立效果评估仍待确认。 | 已有园区场景披露，优先核实一个组织侧跨软件流程的接入和权限边界，再判断披露覆盖的实际使用范围。 | planned | linkeeos |
| T062 | P1 | <a id="work-anr"></a>Agent-Native Applications 与 ANR<br>[论文](https://arxiv.org/abs/2611.23243) · [仓库](https://github.com/agent-native-apps/ANR) | paper | 应用模型与软件生态 | 这篇论文把 Agent 放进应用的核心业务逻辑。开发者预先说明有哪些角色、数据和人工确认点，应用运行时可以根据新情况决定执行路径，必要时调整协作关系。<br>配套的 ANR 把 YAML 描述转成可执行的应用关系图。协调器管理任务与图的变化，涉及授权的交互经过策略检查并留下事件记录。可以比较改动前后的规则，验证新加的 Agent 是否获得了未经许可的能力。 | **低**　该版本有少量引用，作者公开了原型、配置与运行日志；尚未形成可核实的独立应用生态。<br>[被引 1 次](https://api.openalex.org/works/W7172421101?select=title,cited_by_count,doi) · [ANR · 0 Star、0 Fork](https://github.com/agent-native-apps/ANR) | 给出可执行的应用描述和日志，可与 AOHP 对照应用自行暴露能力的路径。先查配置变化后授权是否随之更新。 | planned | agent-native-applications-anr |
| T063 | P1 | <a id="work-anis"></a>DeskIF-Bench 与 ANIS<br>[论文](https://arxiv.org/abs/2610.15765) | benchmark | 应用模型与软件生态 | 研究者利用桌面软件多年版本变化，观察同一个 Agent 做同一道题时，哪些接口变化让任务更容易完成。随后提出 ANIS，尝试把现有软件的能力整理成更适合模型使用的命令。<br>DeskIF-Bench 在六个应用上设置 255 个可用最终产物验收的任务，固定执行者和判据，改变软件版本。作者从中提炼了能力是否易找、单次动作粒度和执行结果是否可观察，再比较细粒度调用与直接表达目标的命令。作者将实验扩展到八个应用，报告细粒度接口相较原生 SDK 减少约 73% 的在线 Token 用量；结果随应用和模型而变。 | **低**　该论文记录显示 0 次被引。八个应用的结果属于作者评测。<br>[被引 0 次](https://api.openalex.org/works/W7221752870?select=title,cited_by_count,doi) | 直接衡量为 Agent 改造应用接口能节省什么，是判断系统改造收益的评测对照。复核八个应用的任务、基线和统计单位。 | planned | deskif-bench-anis |
| T066 | P1 | <a id="work-mobile"></a>Mobile-MCP<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_18.pdf) · [仓库](https://github.com/system-pclub/mobile-mcp) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 应用模型与软件生态 | Mobile-MCP 让本机助手发现并调用第三方 Android 应用公开的细粒度工具。例如日历应用可以提供新增日程的能力，助手无需逐屏寻找按钮。<br>方案借用 Android Intent 等应用间通信机制承接 MCP 的发现和调用语义。工具实现留在各应用内，助手通过约定接口访问，应用可独立升级。实际授权仍需核对组件暴露范围和调用身份。 | **低**　协议与配套仓库可查，公开关注有限，平台级采纳和应用兼容范围未知。<br>[mobile-mcp · 23 Star、1 Fork](https://github.com/system-pclub/mobile-mcp) | 用原生进程间通信提供第三方应用能力，是 AOHP 的直接接口对照。核对同一个调用的发现、授权和返回值。 | planned | mobile-mcp |
| T064 | P2 | <a id="work-skill"></a>Skills are the new Apps · Skill OS<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_13.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 应用模型与软件生态 | 这篇论文把可以反复安装和调用的技能看成一种新应用形态。作者关心的是，当同一技能被反复使用时，系统能否统一准备依赖、复用执行环境并验证结果。<br>作者分析近十万个公开技能的结构、执行方式和系统需求。技能往往针对具体场景，具有重复使用和共享依赖的特征，因此系统有机会提前准备资源，并针对预期结果设置检查。 | **低**　预印本已有少量引用。作者分析的是技能样本，Skill OS 装机量未知。<br>[预印本被引 3 次](https://api.openalex.org/works/W7128812483?select=title,cited_by_count,doi) | 大规模技能样本可解释分发与依赖复用。研究技能能否承担应用职责时，再对照实际调用与许可。 | planned | skills-are-the-new-apps |
| T065 | P2 | <a id="work-interfaces"></a>From Human Interfaces to Agent Interfaces<br>[论文](https://arxiv.org/abs/2603.20300) | paper | 应用模型与软件生态 | 论文讨论软件同时服务人和模型时，开发者应该向 Agent 提供什么信息。以订票为例，人可以从页面布局读懂操作，Agent 更需要明确的参数、约束、状态和错误结果。<br>作者从软件接口设计入手比较人类界面与结构化调用。研究重点是让调用者发现能力、理解输入、判断动作是否成功，并在失败后选择下一步。可将这些要求转成接口评审清单。 | **低**　现有影响主要见于论文引用，尚无其建议成为通用接口标准的证据。<br>[被引 4 次](https://api.openalex.org/works/W7140207939?select=title,cited_by_count,doi) | 设计讨论适合补齐软件提供者视角。接口专题中用一个真实应用检查其建议能否落地。 | planned | from-human-interfaces-to-agent-interfaces |

<a id="section-1-6"></a>
<a id="tasks-1-6"></a>

#### 1.6 个人智能与多设备系统

以同一个人的身份、数据和持续任务为中心，关注切换设备或底层模型后，哪些记忆、权限和工作进度仍可沿用。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T017 | P1 | <a id="work-bucky"></a>BuckyOS<br>[仓库](https://github.com/buckyos/buckyos) | open-source | 个人智能与多设备系统 | BuckyOS 面向拥有多台设备、希望自己管理个人服务与数据的用户。它把设备、应用和 Agent 组织到个人控制的 Zone，提供网页桌面与控制面板，用户可从多个入口访问服务。<br>系统通过身份、设备配置、应用打包和服务管理把分散资源组织成私人云。Agent 作为其中的服务参与工作。研究时可以沿一次跨设备文件访问，分别定位凭证、实际存储位置和执行主机。 | **低**　仓库有少量关注。版本间配置变化较大，长期用户数和跨版本迁移规模未知。<br>[buckyos · 32 Star、17 Fork](https://github.com/buckyos/buckyos) | 多设备环境提供系统身份和个人数据归属的主要样本。跟踪用户换设备之后一次访问的凭证与状态来源。 | planned | buckyos |
| T029 | P2 | <a id="work-dan"></a>OpenDAN Personal AI OS<br>[仓库](https://github.com/fiatrete/OpenDAN-Personal-AI-OS) | open-source | 个人智能与多设备系统 | OpenDAN 较早探索个人 AI 操作系统。用户可以为不同角色配置模型和工具，让个人助手围绕知识、日常事务和其他服务分工，并通过统一环境使用这些能力。<br>早期版本将 Agent、提示、模型和可调用功能组合成个人应用。多个角色共享底层 AI 服务，项目从概念原型发展到可尝试的基础框架。其主要实现位于应用与服务组织层。 | **中**　数千 Star 体现历史社区关注。当前使用规模及其与 BuckyOS 的版本继承关系待核实。<br>[OpenDAN-Personal-AI-OS · 2,068 Star、220 Fork](https://github.com/fiatrete/OpenDAN-Personal-AI-OS) | 可解释早期个人 AI 应用怎样打包。若要论证后来系统继承了哪些机制，先核对版本与仓库关系。 | planned | opendan-personal-ai-os |
| T030 | P2 | <a id="work-verse"></a>AgentVerse OS<br>[仓库](https://github.com/agentverse-os/AgentVerse-OS) | open-source | 个人智能与多设备系统 | AgentVerse OS 给个人开发者和其 Agent 提供常驻服务器桌面。用户可以从电脑、平板或手机打开同一个项目，换设备后继续观察和处理仍在服务器上运行的工作。<br>项目把工作空间、文件和执行中的 Agent 留在一台服务器，浏览器承担显示与交互。跨端连续性主要来自连接同一份服务端状态，避免在每个客户端之间复制整个工作环境。 | **中**　仓库已有千余 Star。作者说明当前为单人 Alpha，未提供多用户权限体系。<br>[AgentVerse-OS · 1,366 Star、64 Fork](https://github.com/agentverse-os/AgentVerse-OS) | 单服务器常驻桌面可用于多终端连续性研究。先检验同一用户换端后的会话与文件，再考虑多人授权。 | planned | agentverse-os |
| T114 | P2 | <a id="work-jong"></a>Personal AgentOS · Jongtae（后继项目 Still）<br>[早期原型迁移说明](https://github.com/Jongtae/agentos-os-prototype) · [Still](https://github.com/Jongtae/Still) | open-source | 个人智能与多设备系统 | Personal AgentOS 面向在本机自托管个人助手的用户。早期可启动的 OS 原型把多个入口汇入同一执行服务，后续个人运行时将所有者的记忆、未完成工作和权限保存在本机，使更换底层模型后仍可继续任务。<br>维护者把后续代码导入新仓库并将产品更名为 Still，保留了兼容命令和存储路径。可从公开版本核查这些机制。[更名提交](https://github.com/Jongtae/Still/commit/ea06c124f635832793ec892467dde714588b3a23) | **低**　早期原型的迁移说明指向 Personal AgentOS。Still 的维护者随后说明，新仓库从私有前身导入代码，并单独保留了旧计划。12 月 14 日公开的后继仓库有 3 Star、1 Fork，可确认这条实现路线延续且外部关注有限；旧仓库自身的历史计数仍不可得。[维护者的导入说明](https://github.com/Jongtae/Still/commit/d90db20807c0) · [Still 仓库](https://github.com/Jongtae/Still) | 已有可追溯代码，可从本机存储和权限记录核对更换模型后哪些状态能保留。 | planned | personal-agentos-jongtae |

<a id="section-1-7"></a>
<a id="tasks-1-7"></a>

#### 1.7 专用硬件与终端

这里看人通过哪种实体设备交代任务、收到反馈，例如语音终端、按键或桌边小屏。为这些设备提供接入协议和开发工具的 SDK 也归在这里。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T092 | P1 | <a id="work-rabbit"></a>rabbit r1 与 rabbitOS<br>[产品](https://www.rabbit.tech/) · [界面说明](https://dlam.rabbit.tech/support/article/gen-ui-rabbit-r1) | product | 专用硬件与终端 | rabbit r1 是以语音和小屏为主要入口的专用设备，rabbitOS 负责承接请求和展示结果。用户可以直接描述任务，也可以让 Magic Interface 按需求改变屏幕呈现。<br>按厂商说明，终端负责采集和反馈，模型及所连接的服务解释意图并执行相应动作。动态界面负责把结果呈现给用户。实际动作由何处执行、断网后能保留多少功能，需要按版本和服务分别核查。 | **高**　厂商销量、创始人访谈中的日用设备数和独立项目的设计借鉴共同支持高影响力。Open Interpreter 01 明确把 r1 列为灵感来源。<br>[厂商披露销量超过 10 万台（2024）](https://www.rabbit.tech/newsroom/quarterly-update-2024-q1) · [约 5,000 台每天使用（2024-09，创始人访谈转述）](https://9to5google.com/2024/09/26/rabbit-5000-people-use-the-r1-daily/) · [Open Interpreter 01](#work-oi) | 消费设备已有销量、日用设备数据和后续设计借鉴，适合优先作为实体终端对照。沿一次真实请求区分本地入口与云端执行。 | planned | rabbit-r1-rabbitos |
| T093 | P2 | <a id="work-oi"></a>Open Interpreter 01<br>[仓库](https://github.com/OpenInterpreter/01) | open-source | 专用硬件与终端 | 01 让用户通过便携语音设备操作一台功能更完整的电脑。可以口头要求执行代码、管理文件、查询网页或控制第三方软件，终端本身不必运行全部应用。<br>设备传递语音，服务端结合 Open Interpreter 把请求转成可执行操作，再把结果传回。项目提供适合低功耗设备的轻量服务和基于 LiveKit 的选项，便于比较音频链路与主机执行的分工。 | **中**　终端项目有数千 Star，设备实际使用量未知。早期版本的保护措施仍有限。<br>[01 · 5,166 Star、528 Fork](https://github.com/OpenInterpreter/01) | 为语音入口提供可读设备端与主机实现，可用于检查一次语音命令的执行和反馈。 | planned | open-interpreter-01 |

<a id="machine"></a>
<a id="tasks-2"></a>

### 二、面向 Agent 的 OS（75 项）

[2.1 基础理论与系统抽象](#tasks-2-1) · [2.2 原生内核](#tasks-2-2) · [2.3 进程与运行时](#tasks-2-3) · [2.4 专用计算机与虚拟化](#tasks-2-4) · [2.5 文件系统与上下文](#tasks-2-5) · [2.6 记忆管理](#tasks-2-6) · [2.7 调度与资源管理](#tasks-2-7) · [2.8 状态管理与可靠执行](#tasks-2-8) · [2.9 身份、授权与安全](#tasks-2-9) · [2.10 系统调用与通信接口](#tasks-2-10) · [2.11 可观测性与系统验证](#tasks-2-11) · [2.12 具身执行](#tasks-2-12)

<a id="section-2-1"></a>
<a id="tasks-2-1"></a>

#### 2.1 基础理论与系统抽象

系统抽象是运行时可以识别并管理的单位，例如一次任务、一个可委派的权限或一笔资源预算。这里看作者怎样定义这些单位，以及传统进程模型遗漏了什么。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T018 | P1 | <a id="work-aospaper"></a>Agent Operating Systems · Sharma 与 Shah<br>[论文](https://arxiv.org/abs/2606.01508) | paper | 基础理论与系统抽象 | Sharma 和 Shah 提出 Agent Operating Systems 的架构定义，讨论当工作跨进程、跨设备且随时可能等待用户时，谁应负责整体任务。它提供一套划分系统职责的办法，方便比较彼此差异很大的产品。<br>作者把调度、上下文与记忆、工具注册、信任策略和审计分开，再讨论这些服务可以放在用户态运行时、现有 OS 内部或分布式管理层的哪些位置。以重启为例，进程退出并不意味着委派和授权也随之结束。 | **低**　目前可确认少量学术引用。尚无证据将该架构论文与 realadeel 的 AOS 发行版相连。<br>[被引 4 次](https://api.openalex.org/works/W7128612986?select=title,cited_by_count,doi) | 它给出跨架构的职责清单。以一项已实现机制核查抽象边界，为后续比较统一术语。 | planned | agent-operating-systems-sharma-shah |
| T079 | P1 | <a id="work-mismatch"></a>The Abstractions Are Slipping<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_5.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 基础理论与系统抽象 | 论文从真实 Agent 程序出发，归纳传统 OS 对执行轮次、外部操作等信息表达不足的问题。例如程序崩溃后，系统能重启进程，却可能无法判断上一次工具调用能否安全重试。<br>作者结合 DeepSeek 的执行日志、Omarchy 的权限启动选项和推测执行实验，考察应用不得不自行补充哪些信息。提前猜测下一步虽可能节省等待时间，也会持续产生推理开销。 | **低**　找到 1 篇外部文章点名引用本论文，并用其中第二种错配解释为什么工具框架只能约束经过自己的调用。可确认观点已被他人用于分析实际系统，尚无可核实的总被引数。[Max Medawar 的系统分析](https://efreedom.com/blog/bolted-on-agents-failing-computer-work/) | 作者分析了清单内的真实系统，外部讨论也明确用到了其中一个判断。优先沿工具重试案例核实副作用是否越过框架边界。 | planned | the-abstractions-are-slipping |
| T080 | P1 | <a id="work-formalagent"></a>An AgentOS Needs a Formal Representation of Agents<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_21.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 基础理论与系统抽象 | 作者希望运行时在启动前就能回答三个问题，即程序由什么组成、允许接触哪些资源、最多可能消耗多少预算。这样调度器和授权系统可以依据同一份描述做决定。<br>方案用带类型的表达式描述执行结构，通过效果推断标记文件或工具访问，再用成本标记表示资源上界。静态信息不足时还需要运行时限制。可以把它理解为一份可由机器检查的任务合同。<br>作者从公开仓库收集 2,225 份配置，其中 835 份通过静态检查。原文给出的执行器 `cek_machine.py` 和成本模型 `cost_grade.py` 均可在作者仓库核查。 | **低**　截至 2026-12-14，本篇在 Semantic Scholar 被引 0 次。第一作者 Qin Liu 的 lambdagent 仓库有 10 Star、2 Fork；第二作者在 MiniAgentOS Coder 中应用了该方法。外部项目 nanoLAOS 仅将论文列作备查，尚缺第三方独立复现。<br>[论文引用记录](https://www.semanticscholar.org/paper/1cf18e07993e94668b5287c6cb032ddecaf93383) · [lambdagent](https://github.com/kenny67nju/lambdagent) · [第二作者的工程说明](https://github.com/bbyuan/MiniAgentOSCoder/blob/3cc1b3d5f3f41de188ba1c2aa029c5f70bac3318/README.md) · [nanoLAOS 选题记录](https://github.com/Yfredy/LAOS/blob/2bcada2c29c1f11086512348c048613057d5eb40/docs/research/2026-09-05-agentos-next-steps.md#L34) | 已有演算实现和编码 Agent 的运行时可对读。优先沿一份任务契约核对推断出的权限、预算如何进入执行检查，再与作者实验的适用范围对照。 | planned | an-agentos-needs-a-formal-representation-of-agents |
| T048 | P2 | <a id="work-arch"></a>Architecting AgentOS<br>[论文](https://arxiv.org/abs/2602.20934) | paper | 基础理论与系统抽象 | Architecting AgentOS 从模型内部看到的上下文出发，讨论长任务和多个 Agent 为什么会逐渐偏离最初目标。论文把模型视作推理核心，把上下文视作可以定位和调度的语义空间。<br>方案尝试按含义切分信息，把来自不同时间的观察对齐，再选择当前推理需要的部分。其分页、调度等术语借自操作系统，指向的是模型输入组织和多 Agent 协同。 | **低**　有少量架构论文引用。尚缺同任务下的独立错误率、调用开销和复测结果。<br>[被引 5 次](https://api.openalex.org/works/W7131429739?select=title,cited_by_count,doi) | 用于解释上下文组织与任务偏移。待有具体长任务案例，再对照错误和调用成本。 | planned | architecting-agentos |
| T067 | P2 | <a id="work-lessons"></a>Towards an Agent Operating System<br>[论文](https://arxiv.org/abs/2607.25076) | paper | 基础理论与系统抽象 | 作者希望不同 Agent 平台能像传统程序跨 Unix 系统、容器跨集群一样迁移。要实现这一点，开发者必须知道一次调用、一次取消或一次状态恢复到底保证什么。<br>论文回顾经典 OS 和云平台怎样形成稳定接口，再讨论如何把这些经验用于由自然语言驱动、结果具有不确定性的执行。重点是把可移植的行为约定写清楚，同时让不同实现自由选择内部机制。 | **低**　能确认少量学术引用，尚无跨平台接口成为通行规范的证据。<br>[被引 3 次](https://api.openalex.org/works/W7171624406?select=title,cited_by_count,doi) | 经典 OS 和云平台经验可作接口可移植性的参照，在形成首轮实现结论后再对照。 | planned | towards-an-agent-operating-system |
| T068 | P2 | <a id="work-ring"></a>Ring-0 by Default · Agents as Operating Systems<br>[论文](https://arxiv.org/abs/2610.33753) | paper | 基础理论与系统抽象 | 这篇论文把已经负责启动程序、读写文件、加载扩展和保存状态的 Agent 当作一套小型操作系统，检查它具备多少传统系统保护。标题中的 Ring-0 用来形容权限集中。<br>作者按 19 个子系统对照 116 项经典机制，区分完整对应、保护依赖模型、缺失和形态变化等情况。由此可以追问哪些规则只能靠模型遵守，哪些由模型无法更改的组件执行。 | **低**　该论文记录显示 0 次被引。架构风险判断限于作者映射的对象及分类方法。<br>[被引 0 次](https://api.openalex.org/works/W7223781247?select=title,cited_by_count,doi) | 作为跨项目权限审查清单使用，优先复用样本而后核查其对新架构的适用性。 | planned | ring-0-by-default |
| T069 | P2 | <a id="work-virtual"></a>It is Time to Virtualize Foundation Models<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_26.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 基础理论与系统抽象 | 这篇立场论文提出基础模型操作系统 FMOS。目标是让应用依赖稳定的虚拟模型接口，同时允许底层更换供应商、推理资源和知识来源。<br>虚拟基础模型把模型执行、上下文、记忆、推理与信任机制组合起来。系统在应用请求与真实模型之间分配资源，并管理跨调用状态。关键难点是换模型后如何保留相同的行为约束。 | **低**　预印本已有少量引用。跨供应商兼容与独立生产部署尚待验证。<br>[预印本被引 3 次](https://api.openalex.org/works/W7213591067?select=title,cited_by_count,doi) | 模型虚拟化可解释跨供应商迁移的接口要求。统一模型后端成为约束时再调查。 | planned | it-is-time-to-virtualize-foundation-models |

<a id="section-2-2"></a>
<a id="tasks-2-2"></a>

#### 2.2 原生内核

看 Agent 所需的隔离、授权或调度怎样由内核执行。例如，内核能否在两个执行者通信时检查一项权限是否允许转交。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T021 | P0 | <a id="work-chitti"></a>Chitti<br>[仓库](https://github.com/chittios/chitti) | open-source | 原生内核 | Chitti 是从裸机开始构建的研究操作系统。用户给出目标后，系统启动 Agent，让模型选择可用能力，再由系统完成文件、媒体或设备操作。它试图回答“如果开机后的基本执行者就是 Agent，会怎样设计系统”。<br>模型可以在本机 CPU 上运行，也有连接外部模型的示例。模型输出被当作待检查的计划，由受限格式表达。确定性的执行器核对能力、执行基础动作并记录结果。将选择动作与实际改变机器状态分开，是理解其内核设计的关键。 | **低**　公开启动和交互示例已获得少量仓库关注；接口与磁盘格式仍会变化。<br>[chitti · 15 Star、0 Fork](https://github.com/chittios/chitti) | 虽仍是小规模内核原型，裸机启动到执行器的可查路径能直接检验是否需要新内核。与 Quine 的 Unix 进程基线对读。 | planned | chitti |
| T007 | P1 | <a id="work-fable"></a>Fable OS<br>[仓库](https://github.com/robiot/fable-os) | open-source | 原生内核 | Fable OS 是从头构建的 x86-64 实验系统，尝试把自然语言作为主要操作入口。用户可以请求打开应用，界面同时显示模型的回复和系统真正执行动作的返回结果。<br>按仓库说明，系统在内核中处理网络连接，向模型暴露一组可调用的系统操作。模型选择动作后，由本地代码分派并打印返回值。可用一次操作失败来检查界面能否明确区分模型承诺与实际执行。 | **中**　在裸机原型中已有数百 Star。现有证据覆盖社区关注，个人数据上的长期使用仍待验证。<br>[fable-os · 346 Star、71 Fork](https://github.com/robiot/fable-os) | 对内核直接分派模型动作给出可读样本。与 Chitti 比较权限拦截和失败回执，可判断进入内核的实际代价。 | planned | fable-os |
| T022 | P1 | <a id="work-sel"></a>agentOS · Jordan Hubbard<br>[仓库](https://github.com/jordanhubbard/agentos) | open-source | 原生内核 | Jordan Hubbard 的 agentOS 研究怎样在一台机器上分隔设备、系统服务和来宾操作系统。它以 seL4 为基础，可以把 Linux 或 FreeBSD 放在来宾环境中，重点是限制每个组件可控制的资源。<br>seL4 负责底层隔离。启动时根任务把内存、地址空间和访问能力分给不同保护域，设备驱动和服务在用户态运行。来宾通过虚拟设备访问资源，权限边界可以沿启动配置与通信路径核对。 | **低**　仓库有少量关注。作者区分启动镜像、宿主模拟与历史模型，部分 Agent 服务尚未进入镜像。<br>[agentos · 62 Star、9 Fork](https://github.com/jordanhubbard/agentos) | 用微内核和设备隔离对照裸机设计。核查哪些 Agent 服务已进入启动镜像，哪些仅有宿主模拟。 | planned | agentos-jordan-hubbard |
| T027 | P1 | <a id="work-agate"></a>Agate<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_13.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 原生内核 | Agate 研究能否用能力微内核承载 Agent。一个典型需求是只允许某个执行者读指定对象，并允许它在调用工具时转交这一项权力。<br>作者以地址空间隔离、携带能力的进程间通信和授权检查为基础，增加调用来源追踪、上下文对象状态和带任务语义的期限调度。把授权附着到对象和通信路径，可以追查某次调用到底继承了什么。 | **低**　至少有两处外部讨论。Gravity 将其列作直接研究 OS 的实例，Silent Zero 的研究笔记进一步比较了微内核、用户态代理和期限调度。后者标注使用了 LLM 辅助评阅。可确认早期设计传播，未找到独立内核部署。[领域文章](https://gravity.fast/blog/what-is-an-agent-operating-system/) · [针对 Agate 的技术笔记](https://silentzero.ooo/wiki/sources/2026-zhao-agate-capability-microkernels.html) | 地址空间隔离、跨进程转交权限和调用来源均能沿同一条内核路径核查，优先作为能力微内核样本。 | planned | agate |
| T019 | P2 | <a id="work-ferrum"></a>FerrumOS<br>[仓库](https://github.com/VyomKulshrestha/Ferrum-OS) · [技术报告](https://doi.org/10.5281/zenodo.23469362) | open-source | 原生内核 | FerrumOS 是一个可启动的 Rust 研究系统，研究模型怎样在有限权限下操作系统服务和模拟设备。它尤其关注模型认为某个动作合理时，系统是否仍能独立决定拒绝执行。<br>推理程序运行在低权限用户态，内核对系统调用检查能力。部分动作执行前还经过世界模型预判和规则检查。可追踪模型预测、授权判断和设备返回三个独立结果，区分模拟器证据和真实硬件证据。 | **低**　已有源码与技术报告，仓库公开关注有限，第三方采用及跨硬件复现待查。<br>[Ferrum-OS · 2 Star、0 Fork](https://github.com/VyomKulshrestha/Ferrum-OS) | 工程传播尚处早期，裸机与模型动作的首轮对照已有 Chitti 和 Fable OS。需要进一步区分用户态权限时再查技术报告。 | planned | ferrumos |
| T020 | P2 | <a id="work-yuva"></a>Yuva<br>[仓库](https://github.com/cogitave/yuva) | open-source | 原生内核 | Yuva 从轻量内核与虚拟机管理器入手，尝试为 Agent 提供可检查的执行环境。它特别强调启动时说明当前启用了什么、哪些模块还在模拟、哪些安全性质依赖外部假设。<br>项目用 Rust 实现底层组件，把部分硬件相关操作集中到单独的抽象层。构建和启动测试检查预期输出，记录持久数据及来源链。某些演示明确使用确定性的模拟推理后端，因此能验证调用路径，却不能证明真实模型表现。 | **低**　仓库公开关注有限。作者的局部机器检查仅覆盖已说明的内核性质。<br>[yuva · 1 Star、0 Fork](https://github.com/cogitave/yuva) | 启动断言有助于分清自有内核与宿主模拟。验证方法专题先查一项断言实际覆盖的执行路径。 | planned | yuva |
| T023 | P2 | <a id="work-oxide"></a>Oxide OS<br>[仓库](https://github.com/gkganesh12/oxide-os) | open-source | 原生内核 | Oxide OS 是为多 Agent 协作设计的 Rust 微内核实验。项目希望让系统直接管理执行者之间的消息、资源访问和故障恢复，减少每个小组另搭消息服务与监控程序的工作。<br>仓库描述了可撤销的资源访问能力、进程间消息、共享内存、发布订阅和监督树。监督树让上级组件按策略处理子任务故障。阅读时应逐项区分内核接口、示例演示和真正并发的工作负载。 | **低**　仓库有少量社区关注，独立部署、规模测试和连续运行记录仍少。<br>[oxide-os · 4 Star、0 Fork](https://github.com/gkganesh12/oxide-os) | 多 Agent 底层通信属于并发专题。先核对启动和并发测试覆盖，再考虑实机对比。 | planned | oxide-os |
| T109 | P3 | <a id="work-tom"></a>AgentOS · tomstuhl<br>[项目](https://github.com/tomstuhl/agentos) | open-source | 原生内核 | tomstuhl 的 AgentOS 尝试从底层启动、网络、设备支持一直做到本地模型推理与远程管理。项目还描述了面向多核服务器的版本，目标是让 AI 工作负载直接使用机器资源。<br>按项目说明，核心设计把部分执行和硬件管理职责放在高权限系统层。需要分别核实哪些代码实际运行于内核、哪些模型后端或管理接口位于其他层。公开说明不足以完整还原权限路径。 | **低**　公开证据集中于作者的启动和硬件进展；完整内核的可重建性及第三方复现待核实。<br>[agentos · 3 Star、1 Fork](https://github.com/tomstuhl/agentos) | 待能取得可重建的内核代码与版本清单，再评估对底层执行路径的主张。 | deferred | agentos-tomstuhl |

<a id="section-2-3"></a>
<a id="tasks-2-3"></a>

#### 2.3 进程与运行时

看宿主操作系统之上如何启动、调度和恢复 Agent 任务。有些项目把负责这项工作的服务称为“内核”，实际运行位置仍是宿主上的进程。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T008 | P0 | <a id="work-quine"></a>Quine<br>[论文](https://arxiv.org/abs/2603.18030) · [仓库](https://github.com/kehao95/quine) | paper | 进程与运行时 | Quine 研究能否用现有 Unix 机制运行一棵 Agent 任务树。一个 Agent 可以像命令行程序一样接收输入、返回输出、启动子任务，并由调用者检查退出状态。<br>每个实例用系统进程号标识，通过标准输入输出通信，状态分布在进程内存、环境变量和文件系统中。同一程序可以递归启动自己，借用进程调度和资源限制。跨进程的长期业务身份仍需另行关联。 | **中**　论文已有早期引用，参考实现可检查宿主抽象和运行时的分工。<br>[被引 7 次](https://api.openalex.org/works/W7139960540?select=title,cited_by_count,doi) · [quine · 10 Star、1 Fork](https://github.com/kehao95/quine) | 用普通 Unix 进程与任务树作基线，先确定身份、派生和通信已有何种保证，再判断专用运行时要增加什么。 | planned | quine |
| T010 | P0 | <a id="work-aios"></a>AIOS · agiresearch<br>[论文](https://arxiv.org/abs/2403.16971) · [仓库](https://github.com/agiresearch/AIOS) | open-source | 进程与运行时 | AIOS 为并发运行的 Agent 提供共享模型、工具、上下文、记忆和存储服务。应用开发者可以通过 SDK 提交请求，由运行时统一安排资源。<br>系统把不同请求送入相应队列，调度器可以采用先来先服务或轮转策略。上下文管理帮助恢复被切换的任务。这里的内核是运行在宿主系统上的服务层，远端模型是否支持中途切换仍受后端约束。作者在特定并发条件下报告最高 2.1 倍加速。所查版本的许可证文件缺少有效正文，复用前需核实授权。 | **高**　后续个性化共享记忆研究实际使用 AIOS 作为实验平台。两项工作有共同作者，独立部署规模未知。<br>[共享记忆论文](https://arxiv.org/abs/2609.10144) · [被引 287 次](https://api.openalex.org/works/W4393247776?select=title,cited_by_count,doi) · [AIOS · 6,618 Star、938 Fork](https://github.com/agiresearch/AIOS) · [共享记忆研究](#work-shared) | 学术引用、仓库传播和共享记忆实验均能追踪。首轮沿实际请求确认宿主与运行时分别承担调度、状态和存储的哪些职责。 | planned | aios-agiresearch |
| T009 | P1 | <a id="work-lib"></a>Agent libOS<br>[论文](https://arxiv.org/abs/2606.03895) · [研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_8.pdf) · [仓库](https://github.com/yingqi-z20/Agent-libOS) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 进程与运行时 | Agent libOS 是建立在宿主 OS 之上的实验运行时，服务于会等待、派生子任务、请求人工许可和持续修改环境的 Agent。它希望一次任务即便跨越多轮模型调用，也保有清楚的身份与授权边界。<br>运行时把操作送入统一检查点，结合进程身份、任务权限上限、具体资源能力、预算和人工决定来判断。信息流还可携带来源标签，在数据离开系统时检查目的地和一次性授权。执行记录用于解释决定及恢复任务。 | **中**　已有论文引用，预印本、研讨会版本和配套实现可对读；外部操作的恢复能力取决于具体工具。<br>[被引 18 次](https://api.openalex.org/works/W7163375171?select=title,cited_by_count,doi) · [Agent-libOS · 25 Star、5 Fork](https://github.com/yingqi-z20/Agent-libOS) | 与 Quine 同读，检查子任务继承、权限收窄和恢复状态需要增加哪些记录。该对照可在基线厘清后开展。 | planned | agent-libos |
| T049 | P2 | <a id="work-anolisa"></a>ANOLISA<br>[仓库](https://github.com/agentic-os-org/ANOLISA) | open-source | 进程与运行时 | ANOLISA 为构建 Agent 系统的开发者提供一组可以组合的系统软件。用户保留熟悉的终端工作方式，同时让后台组件管理技能、上下文、执行策略和运行记录。<br>它沿用宿主内核，把面向 Agent 的服务放在其上。开发者可以接入自己的系统组件，并尝试通过上下文整理和响应压缩减少模型输入。判断收益时需同时看节省了多少输入和丢失了哪些信息。 | **中**　仓库已有数百 Star。不同后端的独立采用规模和实际节省仍待核实。<br>[ANOLISA · 704 Star、251 Fork](https://github.com/agentic-os-org/ANOLISA) | 检查多层优化组合的边际收益。先核对一项可替换组件和所需配置，再安排组合测试。 | planned | anolisa |
| T110 | P3 | <a id="work-unix"></a>AgentOS · jimmc414<br>[仓库](https://github.com/jimmc414/AgentOS) | open-source | 进程与运行时 | jimmc414 的 AgentOS 试图让熟悉 Shell 的模型直接调用其他 Agent、访问记忆和外部服务。调用者可以像读写目录那样发现功能、提交问题并取得结果。<br>运行时把不同服务投射到挂载的文件路径。命令行程序对这些路径执行读写时，背后可以触发推理或服务调用。因此，表面相似的文件操作可能有不同成本、延迟和副作用。 | **低**　公开仓库关注有限，尚缺其他系统复用其文件式 Agent 接口的证据。<br>[AgentOS · 4 Star、0 Fork](https://github.com/jimmc414/AgentOS) | 文件触发的任务服务成为专门问题时，再与 Quine 和 AFS 对照一次有副作用的调用。 | deferred | agentos-jimmc414 |

<a id="section-2-4"></a>
<a id="tasks-2-4"></a>

#### 2.4 专用计算机与虚拟化

看怎样为 Agent 提供可操作的计算环境，例如容器、虚拟机或远端桌面。环境可以提供 Shell、文件或屏幕，资源和账号的隔离程度因实现而异。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T032 | P1 | <a id="work-cua"></a>Cua<br>[仓库](https://github.com/trycua/cua) | open-source | 专用计算机与虚拟化 | Cua 服务于需要让 Agent 操作真实图形软件的开发者。它组合计算环境、桌面控制工具和任务评估，让开发者可以更换模型，并在代码、应用接口和界面操作间切换。<br>环境层负责提供桌面，驱动层把屏幕和输入动作暴露给 Agent，评测工具负责构造任务并检查结果。这样可以保持环境与任务相对固定，单独比较操作方式或模型带来的差异。 | **高**　关注数覆盖整个 Cua 项目，各平台驱动的部署规模与兼容性需分别核对。<br>[cua · 35,322 Star、2,647 Fork](https://github.com/trycua/cua) | 提供跨平台桌面驱动与任务环境，可让接管实验复用相同输入。先界定驱动观测得到的动作与状态。 | planned | cua |
| T033 | P1 | <a id="work-e2b"></a>E2B<br>[产品](https://e2b.dev/) · [仓库](https://github.com/e2b-dev/runtime) | product | 专用计算机与虚拟化 | E2B 面向需要在应用中批量运行 Agent 代码的团队。开发者可以从模板创建独立 Linux 环境，安装依赖、执行命令、读写文件，并暂停或继续任务。<br>运行时包含模板构建、请求路由和执行环境管理。会话从快照启动，应用通过接口控制其生命周期。相比每次手工准备机器，这种模式方便反复获得相同的起始环境。 | **高**　smolagents 和 Deep Agents 均提供 E2B 后端。沙箱启动量与企业注册数由厂商披露，融资归公司，Star 归运行时仓库。<br>[smolagents 执行器](https://huggingface.co/docs/smolagents/main/tutorials/secure_code_execution) · [Deep Agents 沙箱](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [runtime · 1,925 Star、538 Fork](https://github.com/e2b-dev/runtime) · [截至 2026-10 累计启动 20 亿个沙箱。公司称《财富》百强中有 94 家注册，公司 A 轮融资 2,100 万美元](https://e2b.dev/about) | 有下游框架提供可用接入路径，适合作为托管执行环境基线。核对暂停后文件、进程和身份各自的保留范围。 | planned | e2b |
| T034 | P1 | <a id="work-day"></a>Daytona<br>[产品](https://www.daytona.io/) · [仓库](https://github.com/daytonaio/daytona) | product | 专用计算机与虚拟化 | Daytona 为自动写代码和调用工具的 Agent 提供按需计算环境。开发者可以准备项目、执行命令、操作文件，并把环境生命周期纳入自己的任务系统。<br>平台通过可编程接口管理沙箱和资源配额，把代码运行与发起请求的应用隔开。项目环境可从预先准备的内容启动。部署时需要明确后端提供的隔离边界，以及停止、归档和删除各保留什么。 | **高**　Deep Agents 已接入 Daytona 沙箱。仓库关注数累计了项目早期用途，A 轮融资归公司，客户数未知。<br>[Deep Agents 沙箱](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [daytona · 71,167 Star、5,636 Fork](https://github.com/daytonaio/daytona) · [Daytona 公司 A 轮融资 2,400 万美元（2026-02）](https://www.daytona.io/dotfiles/daytona-raises-24m-series-a-to-give-every-agent-a-computer) | 同类托管沙箱中具有较高传播和明确框架接入。用它与 E2B 对照同一操作的环境供应、持久化和回收。 | planned | daytona |
| T035 | P1 | <a id="work-sandbox"></a>OpenSandbox<br>[仓库](https://github.com/opensandbox-group/OpenSandbox) | open-source | 专用计算机与虚拟化 | OpenSandbox 面向需要把不同 Agent 接到统一执行环境的团队。它提供创建、连接、执行和回收沙箱的通用接口，减少业务代码对某一种部署方式的依赖。<br>管理服务接收生命周期请求，执行端处理命令、文件或交互操作，底层可接不同容器和集群方案。隔离强度、快照与网络控制都取决于实际后端，同名接口可能有不同保障。 | **高**　DeerFlow 的 OpenSandboxProvider 配置记录了下游申请和回收沙箱的路径。仓库关注覆盖整套实现。<br>[DeerFlow 配置文档](https://github.com/bytedance/deer-flow/blob/main/backend/docs/CONFIGURATION.md) · [OpenSandbox · 18,305 Star、1,805 Fork](https://github.com/opensandbox-group/OpenSandbox) | 有真实下游配置且工程传播较广，是统一沙箱接口的代表。先核实一个调用在两种后端的权限和恢复保证。 | planned | opensandbox |
| T081 | P1 | <a id="work-docker"></a>Docker Sandboxes<br>[隔离架构](https://docs.docker.com/ai/sandboxes/security/isolation/) | product | 专用计算机与虚拟化 | Docker Sandboxes 的本地模式为编程 Agent 准备独立 Linux 环境，允许安装依赖和运行工具。开发者决定是否把主机工作目录交给它，也可以只让它使用自己的文件系统。<br>本地方案以轻量虚拟机隔开内核、进程和 Docker 引擎，并单独处理网络、凭证与工作区。直接读写挂载时，虚拟机中的文件修改会反映到宿主。测试时应分别记录沙箱删除、主机改动和远端写入。 | **中**　AgenticLinux 明确把 Docker Sandboxes 纳入发行版，独立用户数未知。本条只评价文档中的本地模式。<br>[发行版仓库](https://github.com/agenticlinux/agenticlinux) · [AgenticLinux](#work-agentlinux) | AgenticLinux 已采用该执行环境，可用同一个共享目录核验独立机器与宿主文件之间的权限边界。 | planned | docker-sandboxes |
| T031 | P2 | <a id="work-kube"></a>Kubernetes Agent Sandbox<br>[仓库](https://github.com/kubernetes-sigs/agent-sandbox) | open-source | 专用计算机与虚拟化 | Kubernetes Agent Sandbox 为需要批量管理独立工作环境的平台团队提供统一对象。开发者可以申请一个有身份和状态的沙箱，控制器负责维护它。预热池可以预先准备环境，减少首次等待。<br>项目在 Kubernetes 中增加 Sandbox 等资源定义和控制器，由底层容器工作负载实际运行任务。沙箱能隔离到什么程度由所选运行后端决定。控制器恢复了工作负载，并不意味着上次进程的内存也被恢复。 | **中**　除仓库关注外，GKE 的部署指南给出了安装控制器和运行工作负载的路径；生产集群启用数未知。<br>[GKE 部署指南](https://docs.cloud.google.com/kubernetes-engine/docs/how-to/how-install-agent-sandbox) · [agent-sandbox · 4,877 Star、666 Fork](https://github.com/kubernetes-sigs/agent-sandbox) | 已有云平台安装路径，是集群级对照。研究扩展到多租户调度时，再核查沙箱如何映射到 Pod 与隔离策略。 | planned | kubernetes-agent-sandbox |
| T036 | P2 | <a id="work-micro"></a>Microsandbox<br>[仓库](https://github.com/superradcompany/microsandbox) | open-source | 专用计算机与虚拟化 | Microsandbox 让开发者在本地程序里按需启动轻量虚拟机。可以使用已有镜像、挂载目录和运行命令，适合需要隔离执行又希望尽量少依赖远端服务的场景。<br>它把虚拟机管理封装成可嵌入接口，并复用 OCI 容器镜像生态。镜像描述用户空间要装什么，虚拟机提供执行边界。目录挂载和凭证传递会决定环境能接触多少宿主数据。 | **中**　社区关注主要体现在仓库；不同宿主上的启动与隔离开销仍需同硬件对照。<br>[microsandbox · 9,395 Star、562 Fork](https://github.com/superradcompany/microsandbox) | 本地轻量虚拟化有助于拆解启动成本。只有本机部署预算进入比较时，才需要单独测量。 | planned | microsandbox |
| T037 | P2 | <a id="work-rivet"></a>AgentOS · Rivet<br>[仓库](https://github.com/rivet-dev/agentos) | open-source | 专用计算机与虚拟化 | Rivet AgentOS 面向希望在现有后端中嵌入大量小型工作空间的开发者。Agent 可以访问文件系统、执行受支持的命令，并按工作空间保留数据。<br>运行时利用 WebAssembly 与 V8 隔离环境，提供部分 Linux 兼容行为。应用可按标识创建或重新取得实例，并配置持久目录。某个依赖原生内核接口的程序能否运行，需要检查兼容范围。 | **中**　仓库已有数千 Star，嵌入式执行模块的生产使用量未知。<br>[agentos · 4,954 Star、287 Fork](https://github.com/rivet-dev/agentos) | 嵌入式执行适合检查兼容性和启动开销。在轻量工作区专题与完整虚拟机比较。 | planned | agentos-rivet |
| T082 | P2 | <a id="work-sprites"></a>Fly.io Sprites<br>[产品](https://fly.io/sprites/) | product | 专用计算机与虚拟化 | Fly.io Sprites 给每个 Agent 一台可持续使用的 Linux 计算机。用户可以安装依赖、修改文件、运行服务，在任务间隔后回来继续工作，也可以在试验前保存检查点。<br>平台将计算环境的生命周期与单次请求分开，管理隔离执行、持久存储和检查点恢复。应用按需唤醒环境，减少每次重建项目的工作。磁盘内容、运行中进程和外部连接是否恢复，要按具体操作分别确认。 | **中**　独立开发者的技术评述覆盖登录、检查点与 API 沙箱。活跃实例数和独立成本对照未知。<br>[Simon Willison 的 Sprites 技术评述](https://simonwillison.net/2026/Jan/9/sprites-dev/) | 对照远端计算机的休眠和持久化。在长任务恢复专题核对磁盘、进程及网络状态。 | planned | fly-io-sprites |
| T094 | P2 | <a id="work-aio"></a>AIO Sandbox<br>[仓库](https://github.com/agent-infra/sandbox) | open-source | 专用计算机与虚拟化 | AIO Sandbox 把浏览器、命令行、文件工具等放入同一执行空间。例如 Agent 可以下载表格、用脚本整理，再打开生成的网页核对结果。<br>项目把工具打包成可部署环境，并通过服务接口提供访问。多个工具共享文件和部分会话状态，减少显式传输。部署者需要检查接口鉴权、目录挂载和网络配置，避免把不同任务意外连在一起。 | **中**　DeerFlow 使用该项目的上游容器镜像，并注明 SDK 路由与版本要求。社区关注针对项目整体。<br>[DeerFlow 配置文档](https://github.com/bytedance/deer-flow/blob/main/backend/docs/CONFIGURATION.md) · [sandbox · 6,439 Star、579 Fork](https://github.com/agent-infra/sandbox) | 作为多工具共享环境的对照。研究同容器浏览器和命令行时，检查文件可见性与用户隔离。 | planned | aio-sandbox |
| T115 | P2 | <a id="work-exe"></a>exe.dev<br>[产品](https://exe.dev/deploy/agents) | product | 专用计算机与虚拟化 | exe.dev 面向想把长期任务交给远端机器的开发者。用户可以连接虚拟机做研究、安装软件、构建原型，也可以让其中的编程 Agent 继续工作。<br>服务提供可通过 SSH 管理的机器，文档介绍了预装的 Claude、Codex、Pi 和网页入口 Shelley。关键状态留在同一台虚拟机上，人和 Agent 可以围绕同一份目录和服务交替操作。 | **中**　两位开发者分别记录了实际使用。一人用 Shelley 在克隆的虚拟机建站并部署到另一台机器，另一人记录了为长期项目反复初始化 exe.dev 工作区的做法。两例覆盖构建、部署和复用；付费用户与留存未知。公司披露的 3,500 万美元是累计融资。[建站实录](https://ypwu.net/2026/06/24/exe-dev-give-your-agents-many-computers/) · [工作区实录](https://lmika.org/2026/11/15/my-approach-to-initting-new.html) · [融资公告](https://blog.exe.dev/series-a) | 已有跨虚拟机构建和部署案例，可作为人和 Agent 共用持久主机的基线，比较哪些状态留在虚拟机内。 | planned | exe-dev |

<a id="section-2-5"></a>
<a id="tasks-2-5"></a>

#### 2.5 文件系统与上下文

上下文指 Agent 处理当前任务时可以读取的信息。这里关注工作目录、历史记录和外部数据怎样被组织、定位，以及内容变化后能否发现旧版本。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T038 | P1 | <a id="work-fs"></a>AgentFS · Turso<br>[仓库](https://github.com/tursodatabase/agentfs) | open-source | 文件系统与上下文 | Turso AgentFS 给每个 Agent 一份可以检查和携带的工作记录。开发者既能读写文件，也能保存键值状态、工具调用和结果，方便在任务失败后回看现场。<br>它用 SQLite 组织文件系统内容和运行记录，通过 SDK、命令行及挂载接口提供访问。普通程序可以继续使用路径，分析程序则可以查询数据库。是否包含全部外部动作，取决于调用是否被记录。 | **中**　Mastra 发布的持久工作区适配器使用了 Turso AgentFS SDK，可定位到下游实际采用的存储能力。<br>[Mastra 发布记录](https://mastra.ai/blog/changelog-2026-03-13) · [agentfs · 3,554 Star、212 Fork](https://github.com/tursodatabase/agentfs) | 项目把文件与执行历史放在可移交的存储中。用一次改稿检查能否从记录复原版本、作者和交接时刻。 | planned | agentfs-turso |
| T039 | P1 | <a id="work-viking"></a>OpenViking<br>[仓库](https://github.com/volcengine/OpenViking) | open-source | 文件系统与上下文 | OpenViking 为长期运行的 Agent 管理资料、记忆和技能。用户可以查看并整理 Agent 知道的内容，Agent 可以先定位主题，再决定是否读取原始材料。<br>它用 viking:// 路径组织虚拟目录，按层生成摘要，将目录浏览、语义检索和原文读取结合起来。比如查一项历史决定，可以先看项目摘要，再沿相关目录找到原始记录，减少无关文本进入模型。 | **高**　Hermes Agent 的记忆插件说明记录了对 OpenViking 的请求及兼容版本，可确认跨项目接入。<br>[Hermes 接入说明](https://github.com/NousResearch/hermes-agent/blob/main/plugins/memory/openviking/README.md) · [OpenViking · 43,465 Star、3,664 Fork](https://github.com/volcengine/OpenViking) | 有较高社区影响和实际插件接口，适合作为文件式上下文方案的主要对照。用同一批资料追踪摘要如何回到原文与权限。 | planned | openviking |
| T070 | P1 | <a id="work-stale"></a>When Agent Context Goes Stale<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_31.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 文件系统与上下文 | 论文研究一种容易忽略的错误。Agent 读过文件后，人或其他程序更新了文件，模型下一轮却仍根据旧内容操作。长会话和多人协作尤其容易出现这种情况。<br>作者提出 Concord，把每次工具观察与来源关联，监测来源变化，并在再次使用旧内容前按策略刷新、标注或暂时隐藏。它需要系统保留“这条信息从哪里来”的关系。 | **低**　预印本已有少量引用，其他工具采用其上下文新鲜度检查的情况未知。<br>[预印本被引 2 次](https://api.openalex.org/works/W7220740762?select=title,cited_by_count,doi) | 共享桌面改稿可能让 Agent 持有过期观察。用论文的变化检测机制检查重新读取是否发生在下一次实际写入前。 | planned | when-agent-context-goes-stale |
| T050 | P2 | <a id="work-afs"></a>Everything is Context · AFS<br>[论文](https://arxiv.org/abs/2512.05470) · [仓库](https://github.com/AIGNE-io/afs) | paper | 文件系统与上下文 | AIGNE 的 AFS 处理一个常见问题，即文件、外部知识、工具和运行中产生的中间结果分散在不同接口。它给 Agent 一个可以按目录探索的统一入口。<br>各类数据源通过适配层挂到虚拟路径下，模型可以根据任务逐步列举、阅读或调用对应资源。文件式接口承载的是不同来源和不同副作用，权限、错误处理及版本一致性仍取决于后端。 | **中**　论文和实现均有公开关注，尚缺多方采用同一跨数据源接口的记录。<br>[被引 15 次](https://api.openalex.org/works/W4417142920?select=title,cited_by_count,doi) · [afs · 15 Star、0 Fork](https://github.com/AIGNE-io/afs) | 跨数据源的统一路径属于上下文访问专题。与 AgentFS 对照读取接口和授权粒度。 | planned | everything-is-context |
| T100 | P2 | <a id="work-fsmem"></a>Filesystem-Based Memory for LLM Agents<br>[论文](https://arxiv.org/abs/2607.26637) | paper | 文件系统与上下文 | 这篇实证论文研究长期用 Markdown 文件记事的 Agent。记录越积越多时，问题从“能不能存”变成“过时、重复或互相冲突的内容还找得准吗”。<br>作者把写入整理、查找和使用经验等职责分开，在长对话和具身任务中改变目录组织、输入规模、搜索工具与模型能力，对照层级目录、原样堆放和分块检索。事实与可复用技能可以放在同一存储中。 | **低**　已有少量学术引用。实验范围取决于任务长度及文件读写分工。<br>[被引 8 次](https://api.openalex.org/works/W7171849062?select=title,cited_by_count,doi) | 对话记忆的文件组织可补充检索专题。比较目录结构时固定模型、任务长度和读写分工。 | planned | filesystem-based-memory-for-llm-agents |
| T111 | P3 | <a id="work-nfs"></a>AgentFS · Neutree<br>[仓库](https://github.com/neutree-ai/afs) | open-source | 文件系统与上下文 | Neutree 的 AgentFS 面向分布在多台主机上的 Agent。它希望多个执行者使用熟悉的文件路径共享资料，同时由一个管理端集中控制访问和撤销。<br>管理端经 gRPC 处理元数据、会话和授权，使用 SQLite 保存管理状态。每台主机上的 FUSE 服务把共享目录挂为本地路径，实际内容可位于磁盘或网络存储。撤权多久生效还取决于会话和缓存行为。 | **低**　跨主机文件访问项目关注较少，独立并发一致性测试及长期部署情况未知。<br>[afs · 0 Star、1 Fork](https://github.com/neutree-ai/afs) | 当任务确实要求多机共享挂载及动态撤权时，再验证远端失去权限后的访问。 | deferred | agentfs-neutree |

<a id="section-2-6"></a>
<a id="tasks-2-6"></a>

#### 2.6 记忆管理

记忆管理关心哪些信息值得跨步骤或会话保留，何时更新、取回或遗忘，以及谁可以读取。同样使用文件存储，研究重点也可能是记忆取舍。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T040 | P1 | <a id="work-memgpt"></a>MemGPT<br>[论文](https://arxiv.org/abs/2310.08560) | paper | 记忆管理 | MemGPT 面向上下文有限、却需要长期对话或阅读长文档的模型。它让助手保留当前最重要的信息，需要时再取回较早内容，避免每一轮都输入完整历史。<br>系统借鉴虚拟内存，把可直接影响下一次推理的当前上下文与外部记录分开。模型借助函数调用主动读写、检索和调换信息，系统事件提示它处理空间不足等情况。代价是检索可能遗漏，还会增加调用次数。 | **高**　独立研究已将 MemGPT 用作记忆任务的比较基线，原型后来演进为 Letta。<br>[独立比较研究](https://www.mdpi.com/2673-2688/7/11/476) · [被引 3,044 次](https://api.openalex.org/works/W4387636003?select=title,cited_by_count,doi) · [Letta](#work-letta) | 有独立比较把它作为记忆基线。复用换入换出设计来区分“恢复模型上下文”与“恢复系统状态”。 | planned | memgpt |
| T042 | P1 | <a id="work-memoryos"></a>MemoryOS · BAI-LAB<br>[论文](https://arxiv.org/abs/2506.06326) · [仓库](https://github.com/BAI-LAB/MemoryOS) | paper | 记忆管理 | BAI-LAB 的 MemoryOS 主要解决个人助手长期聊天中的记忆问题。它尝试分清刚刚说过的话、持续一段时间的主题和更稳定的个人偏好。<br>系统分为短期、中期和长期存储，并将写入、更新、检索、生成拆成不同环节。信息随对话积累在层次间整理和迁移，回答时取回相关内容。一次临时偏好会不会错误地沉淀为长期画像，是很好的边界测试。 | **高**　独立研究用 MemoryOS 比较对话记忆和长文档任务。仓库标注 EMNLP 2025 Oral；与 MemTensor 的 MemOS 分开统计。<br>[比较任务及系统清单](https://www.mdpi.com/2673-2688/7/11/476) · [被引 439 次](https://api.openalex.org/works/W4416035609?select=title,cited_by_count,doi) · [MemoryOS · 1,638 Star、176 Fork](https://github.com/BAI-LAB/MemoryOS) | 独立比较已使用这套对话记忆基线，可降低重新构造对照的成本。与 MemGPT 同读，区分偏好更新和系统状态恢复。 | planned | memoryos |
| T041 | P2 | <a id="work-memos"></a>MemOS · MemTensor<br>[论文](https://arxiv.org/abs/2507.03724) · [仓库](https://github.com/MemTensor/MemOS) | paper | 记忆管理 | MemTensor 的这篇 MemOS 论文希望把长期知识当作有生命周期的系统资源。应用可以写入、检索和更新记忆，并在不同任务之间复用，减少反复提供背景或重新训练的需要。<br>方案用 MemCube 描述明文记录、推理时的内部状态和模型参数中的知识，再由系统处理组织、调度和演化。三种载体的读取、修改与迁移成本不同，实际代码支持到哪一层要按版本核对。 | **高**　论文与仓库均有较广传播。同一仓库收录团队的早期论文，仓库关注只在本条统计；独立生产规模未知。<br>[被引 277 次](https://api.openalex.org/works/W4415163064?select=title,cited_by_count,doi) · [MemOS · 12,611 Star、1,145 Fork](https://github.com/MemTensor/MemOS) · [同团队较早的论文](#work-mag) | 论文和代码均有广泛传播。记忆基线先读 MemGPT 与有独立评测的 MemoryOS，跨存储载体迁移成为重点时再深入。 | planned | memos-memtensor |
| T043 | P2 | <a id="work-letta"></a>Letta 与 Letta Code<br>[沿革](https://github.com/letta-ai/letta) · [仓库](https://github.com/letta-ai/letta-code) | open-source | 记忆管理 | Letta 延续 MemGPT，面向需要保持身份、记忆与会话的长期 Agent。当前开发入口 Letta Code 提供终端交互、应用服务器和消息渠道，使同一助手可以服务于不同入口。<br>运行时将可持久保存的记忆与单次模型输入分开。当前记忆文件实现涉及按范围定位目录、准备本地副本和同步，便于直接检查 Agent 保存的内容。旧 V1 服务已移到历史分支，复现实验应固定代际。 | **高**　MemGPT 演进为 Letta。主仓库和客户端的关注数分别列出，云服务用户数未知。<br>[letta · 25,696 Star、2,704 Fork](https://github.com/letta-ai/letta) · [letta-code · 3,992 Star、492 Fork](https://github.com/letta-ai/letta-code) | 工具链承接 MemGPT 的实现。需追踪跨会话同步或版本迁移时，再核查工程差异。 | planned | letta-letta-code |
| T071 | P2 | <a id="work-shared"></a>Kernel-Managed Shared Memory for System-Wide Personalization<br>[论文](https://arxiv.org/abs/2609.10144) | paper | 记忆管理 | 论文研究多个专业助手怎样复用同一个人的偏好，同时避免把私人记录交给不合适的任务。例如旅行助手记住饮食偏好后，订餐助手可能需要这条信息，却不需要整个旅行记录。<br>各 Agent 写入带标签的结构化记忆，由 AIOS 中的公共服务决定检索、隐私过滤和上下文注入。作者在三个模型、共 1,800 次试验中比较不同管理方式，其中包含使用相同底层存储的对照。 | **低**　该论文记录显示 0 次被引。共享记忆实验由作者完成，尚缺独立团队在真实个人数据与复杂授权下的复现。<br>[被引 0 次](https://api.openalex.org/works/W7212127944?select=title,cited_by_count,doi) | 多助手共享偏好时，核查谁能选择、读写和删除记忆，补充系统级权限的细分场景。 | planned | kernel-managed-shared-memory-for-system-wide-personalization |
| T095 | P3 | <a id="work-mag"></a>MemOS · Memory-Augmented Generation（早期论文）<br>[论文](https://arxiv.org/abs/2505.22101) | paper | 记忆管理 | 这篇较早的 MemOS 论文从记忆增强生成出发，问模型怎样持续使用、追踪和迁移知识。它同时考虑写在文本里的事实、推理时产生的状态和已经进入模型参数的知识。<br>作者提出 MemCube，为不同记忆附加统一描述，使它们可以被组织、追溯、组合和迁移。比如一条个人偏好先存在明文记录中，系统需要知道来源、适用范围和版本，才能判断何时值得改变承载形式。 | **中**　早期论文被引过百，相关抽象在同团队后续 MemOS 工作中延续。两篇引用集合可能重叠，分别计数。<br>[被引 153 次](https://api.openalex.org/works/W4416047871?select=title,cited_by_count,doi) · [MemTensor 研究线](#work-memos) | 已有后续 MemOS 实现。仅在追溯概念演变或核实早期引用归属时重查。 | deferred | memos-memory-augmented-generation |

<a id="section-2-7"></a>
<a id="tasks-2-7"></a>

#### 2.7 调度与资源管理

调度决定下一步先运行哪个任务，资源管理决定它可以占用多少内存、算力或调用预算。重点看多个任务同时运行时的等待与争用。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T011 | P0 | <a id="work-cg"></a>AgentCgroup<br>[论文](https://arxiv.org/abs/2602.09345) · [仓库](https://github.com/eunomia-bpf/agentcgroup) | paper | 调度与资源管理 | AgentCgroup 研究多租户机器上怎样给 Agent 分配资源。同一个任务可能先搜索、再编译、最后运行测试，短时内存峰值很大，只看整个容器的平均值容易错判能并行运行多少任务。<br>作者将 Linux 控制组层次与工具调用边界对齐，结合 Agent 声明的需求和内核中的 eBPF 机制更快调节资源。这样既能把开销归到某次调用，也能在压力出现时改变执行安排。在作者的工具负载测试中，内存峰值最高为均值的 15.4 倍，限制了并发任务数。 | **中**　论文和 Linux 控制组实现分别获得学术引用与仓库关注。<br>[被引 33 次](https://api.openalex.org/works/W7128606377?select=title,cited_by_count,doi) · [agentcgroup · 89 Star、8 Fork](https://github.com/eunomia-bpf/agentcgroup) | 宿主资源归属是比较内核与用户态运行时前必须回答的问题。论文和控制组实现已有可见传播，可作为同类负载实验的首轮基线。 | planned | agentcgroup |
| T096 | P1 | <a id="work-aut"></a>Autellix<br>[论文](https://arxiv.org/abs/2502.13965) | paper | 调度与资源管理 | Autellix 面向同时服务许多 Agent 的模型推理服务器。用户等待的是完整程序结束，某一轮请求即使很快，只要后续请求反复排队，总等待时间仍可能很长。<br>调度器记录请求属于哪个程序及其此前已完成的工作量，再对模型调用排序或抢占。作者分别处理串行程序和有并行分支的程序，让跨轮次的等待进入调度决策。在所测模型和负载上，作者报告相同延迟下程序吞吐量达到对照系统的 4 至 15 倍。 | **中**　调度论文已被引逾百次。生产推理调度器的采用情况待核实。<br>[被引 126 次](https://api.openalex.org/works/W4407800405?select=title,cited_by_count,doi) | 在同类程序级调度论文中已有较广传播。与 AgentCgroup 对读，分别验证模型排队和真实工具争用两类成本。 | planned | autellix |
| T101 | P2 | <a id="work-specbox"></a>SpecBox<br>[论文](https://arxiv.org/abs/2607.23933) | paper | 调度与资源管理 | SpecBox 研究模型推理和工具准备之间的空档。为每个 Agent 长期保留沙箱很耗内存，完全等到工具被选中再启动又会增加用户等待。<br>运行时在模型逐步生成内容时利用关键词和语义信号判断可能需要哪种沙箱，提前准备，并依据前后工具的依赖关系预测下一步。猜错会浪费资源，所以应同时记录命中率、额外内存和最慢一批请求的等待。 | **低**　已有少量论文引用，尚未核实生产集群采用情况。<br>[被引 7 次](https://api.openalex.org/works/W7171516088?select=title,cited_by_count,doi) | 针对沙箱冷启动做预测调度。只有启动等待占主要开销时，再评估误预测成本。 | planned | specbox |
| T116 | P2 | <a id="work-bytes"></a>Patient Bytes<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_26.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 调度与资源管理 | Patient Bytes 研究工作流为提高可靠性付出的额外开销。一个答案可能经历多次试探、验证、重试和评判，网关只看单次请求就很难知道哪些额外工作值得保留。<br>作者把这些请求传输的字节纳入可靠性预算。应用声明可用预算，Patient 网关按整条工作流分配机会，比较可靠完成率与总耗时。这里用传输的字节数衡量开销，不能直接等同于模型费用。 | **低**　论文链接的实现仓库公开了调度代码、实验脚本和结果。12 月 14 日为 1 Star、0 Fork，可见的工程传播很早期；尚缺独立网关采用记录。[论文作者公开稿](https://hanabhp.github.io/files/PatientBytes_AgenticOS26.pdf) · [Patient-Bytes 仓库](https://github.com/hanabhp/Patient-Bytes) | 实现和实验脚本均可检查，可直接对照同一任务在不同重试预算下的完成率与耗时。 | planned | patient-bytes |
| T117 | P3 | <a id="work-pmvx"></a>pMVX<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_17.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 调度与资源管理 | pMVX 研究让 Agent 为操作系统选择内核策略时，怎样知道另一项选择是否更好。只看当前运行结果，通常分不清性能变化来自策略还是负载。<br>它让多个隔离系统实例执行相同负载，各自使用不同内核策略，再比较表现并提炼选择依据。作者以 Linux 调度策略为例。并行试验需要额外机器资源，也要求不同副本足够可比。 | **低**　同一作者团队除 ASPLOS 研讨会外，还在 2026 年芝加哥地区系统研究会议展示了同题海报。研讨会报告录像在 12 月 14 日显示 7 次观看。两处展示反映早期传播，尚缺其他团队复用调优机制的记录。[GCASR 海报目录](https://gcasr.org/2026/posters) · [报告录像](https://www.youtube.com/watch?v=u18kZgdORaA) | 两次展示仍围绕作者自己的内核调优方案。研究转向 Agent 如何调优宿主内核时，再对照多副本试验的资源成本。 | deferred | pmvx |
| T118 | P3 | <a id="work-perf"></a>Towards Agentic Performance Management<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_11.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 调度与资源管理 | 这篇短文研究多个服务分别由 Agent 调优时的协调问题。上游可能追求吞吐，下游已经过载，各自只观察局部指标可能让整体响应变差。<br>作者建议让各方描述负载、目标和当前策略，预测目标是否还能满足，再向上下游或共享资源的同级服务请求调整。例如暂缓部分请求、改变批量大小或临时让出容量。 | **低**　ASPLOS 研讨会公开了演讲和幻灯片。12 月 14 日该场录像显示 9 次观看，仅能确认小范围公开传播。未找到其他系统采用其跨服务协商方案的记录。[报告录像](https://www.youtube.com/watch?v=0uCI8G1Xip4) · [报告幻灯片](https://os-for-agent.github.io/slides/agentic-performance-mgmt-slides.pdf) | 目前可查材料是扩展摘要和报告。待有跨服务性能冲突、实验负载或实现，再评价协商收益。 | deferred | towards-agentic-performance-management |

<a id="section-2-8"></a>
<a id="tasks-2-8"></a>

#### 2.8 状态管理与可靠执行

从中断、出错或尝试多个分支的任务出发，检查哪些状态可以保存、重试和回滚。文件可以恢复到旧版本，已经发给外部服务的请求仍可能生效。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T044 | P1 | <a id="work-modal"></a>Modal Sandboxes<br>[持久化文档](https://modal.com/docs/guide/sandbox-persistence) | product | 状态管理与可靠执行 | Modal Sandboxes 为远端代码执行提供多种状态保留方式。同一条长任务可以只保存文件，也可以在适用条件下保存程序运行现场，或把需要共享的数据放进独立卷。<br>普通持久沙箱暂停时保存文件系统，再次启动可能在另一台宿主上创建容器。内存快照是单独的能力。可以用一个文件、一段只存在于内存的变量和一个远端连接，分别检查恢复后还剩下什么。 | **高**　厂商披露了沙箱累计启动量，smolagents 和 Deep Agents 记录了沙箱接入方式。公司融资、沙箱启动和快照功能的使用比例是不同口径。<br>[smolagents 执行器](https://huggingface.co/docs/smolagents/main/tutorials/secure_code_execution) · [Deep Agents 沙箱](https://docs.langchain.com/oss/python/deepagents/sandboxes) · [累计启动近 30 亿个沙箱。Modal 公司 D 轮融资 7.5 亿美元（2026）](https://modal.com/blog/1-billion-annualized-run-rate-series-d) | 有实际框架接入和用户侧持久化接口说明。用文档区分磁盘快照、内存快照与卷，对照自建系统的恢复承诺。 | planned | modal-sandboxes |
| T045 | P1 | <a id="work-delta"></a>DeltaBox<br>[论文](https://arxiv.org/abs/2605.22781) · [项目](https://github.com/dongyunpeng-sjtu/deltabox) | paper | 状态管理与可靠执行 | DeltaBox 面向经常试错、需要保存运行现场的 Agent。一次检查点要能同时恢复磁盘文件和正在运行的程序，否则脚本可能拿着旧内存继续处理新文件。<br>DeltaFS 冻结当前可写层并增加新层，回滚时切换文件层。DeltaCR 保存冻结的模板进程，通过派生恢复进程状态。协调器把两部分配对，利用相邻状态变化较少的特点减少重复复制。 | **中**　论文已有数十次引用。仓库数字对应项目页，内核补丁、控制器和部分评测材料尚未完整公开，限制外部复现。<br>[被引 31 次](https://api.openalex.org/works/W7162100984?select=title,cited_by_count,doi) · [deltabox · 12 Star、0 Fork](https://github.com/dongyunpeng-sjtu/deltabox) | 论文提供进程级恢复对照。先核实可取得的补丁与实验材料，再决定哪些主张可与容器分叉比较。 | planned | deltabox |
| T051 | P1 | <a id="work-fork"></a>Fork, Explore, Commit<br>[论文](https://arxiv.org/abs/2602.08199) | paper | 状态管理与可靠执行 | 论文研究 Agent 怎样同时尝试多条解题路线，又只保留成功那条。典型情形是两种代码修复都要改文件、启动服务和跑测试，但用户只想接收其中一种。<br>每条路线获得独立视图，修改时才复制相应内容。提交成功后，同级竞争分支失效，也可以继续嵌套分叉。作者给出了用户态 BranchFS 和 Python 接口，还提出更深的 Linux 系统调用方案，两者实现范围不同。丢弃本地分支后，已经送达外部服务的请求仍可能生效。 | **中**　论文已有引用和配套实现，证据支持运行状态分支机制的学术传播。<br>[被引 13 次](https://api.openalex.org/works/W7128525751?select=title,cited_by_count,doi) · [公开实现](https://github.com/multikernel/branching) | 分支与提交规则直接关系到人工改稿能否保留。先核对放弃一个分支后哪些外部动作仍然有效。 | planned | fork-explore-commit |
| T072 | P1 | <a id="work-ttc"></a>TimeTravelContainer<br>[论文](https://arxiv.org/abs/2611.32255) · [仓库](https://github.com/NVlabs/TimeTravelContainer) | paper | 状态管理与可靠执行 | TimeTravelContainer（TTC）让 Agent 在一个工具已经运行很久时复制现场，沿几条路线分别尝试。例如交互式设计软件已读入大型模型，多个方案可以从这一刻出发，省去重放全部命令。<br>作者描述了一种无需管理员权限的容器运行时，复制会话时保留进程、内存、文件等状态，并让分支先共享未改动内容，发生写入后再分开。还需独立检查网络连接和远端业务操作的边界。作者在两个电子设计自动化流程中分别测量克隆步骤和整条任务的耗时。 | **低**　论文与配套仓库均已有少量关注。外部开发工具是否获得同等加速仍待验证。<br>[被引 1 次](https://api.openalex.org/works/W7239742262?select=title,cited_by_count,doi) · [TimeTravelContainer · 28 Star、5 Fork](https://github.com/NVlabs/TimeTravelContainer) | 运行中的容器可从同一状态分叉，能检验文件副本未覆盖哪些进程状态。和 DeltaBox 对照一次恢复。 | planned | timetravelcontainer |
| T083 | P1 | <a id="work-barrier"></a>Externalization Barriers<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_19.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 状态管理与可靠执行 | 这篇论文研究一个本地快照解决不了的问题。Agent 可能必须先得到真实服务的回复才能判断方案好坏，但请求一旦发出就可能被别人看见。<br>作者提出在探索进程与外部世界之间设置系统控制点，统一记录请求、来源及其可见影响。可延迟的动作等选定分支后再提交，已经生效的动作则考虑撤销、补偿或留下可审计的残余记录。 | **低**　逐条核对参考文献，至少有 1 篇论文明确引用本篇，即作者部分重合的《The Irreversibility Budget》。这是同一研究团队延伸工作的证据，尚缺独立团队复用 Effect Domains 的记录。[引用本篇的论文及文末书目](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_30.pdf) | 与风险预算论文合读，可检验快照回滚无法消除外部副作用的边界。先追一次外部请求已生效、回执却丢失的情况。 | planned | externalization-barriers |
| T052 | P2 | <a id="work-lite"></a>DeltaBox Lite<br>[仓库](https://github.com/delta-box/deltabox-lite) | open-source | 状态管理与可靠执行 | DeltaBox Lite 让用户先查看 Agent 对工作目录做了什么，再接受或放弃变化。适合包含二进制文件、大文件或尚未纳入版本管理的临时工作目录。<br>项目根据系统选用不同文件视图或复制机制跟踪变化，在支持的私有模式中暂时隐藏修改，提交后再让宿主看到。比较时应确认平台、模式和挂载范围，不能默认所有进程状态也可恢复。 | **中**　轻量工作区快照仓库已有数百 Star。尚无证据表明它完整复现了 DeltaBox 论文。<br>[deltabox-lite · 358 Star、22 Fork](https://github.com/delta-box/deltabox-lite) | 在只需核对工作目录差异时复用轻量方案，检查文件回退究竟覆盖哪些状态。 | planned | deltabox-lite |
| T084 | P2 | <a id="work-budget"></a>The Irreversibility Budget<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_30.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 状态管理与可靠执行 | 论文关注多个 Agent 共同代表一个主体时的累计风险。即使每次退款、删除或披露都单独获得批准，集中发生时也可能超出委托人能承担的总损失。<br>方案由运行时给每次动作估计无法挽回的剩余损失，计入共享预算，在下一项动作会超额时拒绝执行。难点在于不同损失难以统一计价，而且多个动作可能因同一原因同时发生。 | **低**　预印本已有少量引用。作者的受控实验展示了逐项授权后的累计超支，真实业务对不可逆操作的定价仍待核实。<br>[预印本被引 7 次（2026-12-14，OpenAlex）](https://api.openalex.org/works/W7206180891?select=title,cited_by_count,doi) | 研究多个 Agent 共用授权额度时，检查逐次批准如何积累成整体风险。 | planned | the-irreversibility-budget |

<a id="section-2-9"></a>
<a id="tasks-2-9"></a>

#### 2.9 身份、授权与安全

沿一次工具调用追踪谁发起、获准访问什么资源，以及由哪个组件放行、拒绝或撤销权限。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T012 | P0 | <a id="work-shell"></a>OpenShell<br>[仓库](https://github.com/ai-openshell/openshell) | open-source | 身份与授权安全 | OpenShell 面向需要长期运行自主 Agent 的团队。管理员为每个环境规定文件、系统操作和网络访问范围，并在变更策略时检查新规则会放开什么。<br>项目将任务放进隔离环境，把部分访问限制交给内核执行，并提供变更前的规则检查。这样即使模型选择了范围之外的动作，实际访问仍需满足环境策略。具体保障取决于平台、配置及接入路径。 | **高**　NemoClaw 的发布记录注明所用 OpenShell 版本，可确认产品集成。仓库迁移后的关注数包含早期积累。<br>[NemoClaw 版本检查](https://docs.nvidia.com/nemoclaw/latest/reference/troubleshooting.html) · [openshell · 22,374 Star、2,214 Fork](https://github.com/ai-openshell/openshell) · [NVIDIA NemoClaw 发布记录](https://docs.nvidia.com/nemoclaw/user-guide/openclaw/release-notes/2026/9/14) | 已有下游按版本接入，可定位宿主真正执行策略的位置。先验证权限变更对正在运行的任务何时生效。 | planned | openshell |
| T054 | P0 | <a id="work-stop"></a>Stop Means Stop<br>[论文](https://arxiv.org/abs/2607.14166) | paper | 身份与授权安全 | 这项研究直接关系到人工接管。用户按下暂停、取消或等待超时后，最关心的是接下来是否还会发生写入，以及恢复时同一个动作会不会被执行两次。<br>作者比较多个框架的控制语义，跟踪已经排队或启动的动作，研究在真正写入前统一检查放行条件的办法。实验区分特意构造的并发情况和自然任务中实际出现这些情况的频率。在一组真实模型驱动的 1,200 次运行中，作者观察到 215 次控制失效。更接近日常用法的一组任务出现较少并发写入。 | **中**　论文已有学术引用，独立系统将其方法用于停止或取消验收的情况待核实。<br>[被引 9 次](https://api.openalex.org/works/W7169508870?select=title,cited_by_count,doi) | 人工接管是否生效必须看暂停后实际发生的写入。先用论文的观测方式定义验收，再比较桌面会话、虚拟机和界面反馈。 | planned | stop-means-stop |
| T046 | P1 | <a id="work-srt"></a>Anthropic Sandbox Runtime<br>[仓库](https://github.com/anthropics/sandbox-runtime) | open-source | 身份与授权安全 | Anthropic Sandbox Runtime 为常见命令行进程增加文件和网络边界，适合需要运行 Shell、脚本或本地工具的助手。目标是让用户在事先约定范围后减少重复确认。<br>macOS 与 Linux 分别使用宿主提供的隔离机制，并结合网络代理过滤外联。它可以包裹现有进程，开发者不必为每条命令准备完整虚拟机。文件规则、网络规则和用户授权仍要分别核实。 | **中**　Anthropic 确认 Claude Code 采用此运行时约束 Bash 工具。可核实的采用范围是这一条命令执行路径。<br>[sandbox-runtime · 7,470 Star、688 Fork](https://github.com/anthropics/sandbox-runtime) · [Anthropic 的工程说明](https://www.anthropic.com/research/claude-code-sandboxing) | Claude Code 的已部署路径可作命令级隔离对照。比较 Bash 工具与完整桌面受到哪些宿主限制。 | planned | anthropic-sandbox-runtime |
| T073 | P1 | <a id="work-security"></a>When the Agent Becomes the Kernel<br>[论文](https://arxiv.org/abs/2609.23700) | paper | 身份与授权安全 | 这篇综述研究一个根本问题。当助手能够读取私人信息并代表用户执行动作时，谁保证每次访问都符合授权？它适合用来梳理个人桌面、跨应用服务和专用 Agent 计算机共有的信任边界。<br>作者围绕每次访问是否都经过可信检查组织材料，指出两类特别难的语义判断。系统必须分辨外来内容是数据还是指令，还要判断一个形式上合法的动作是否符合本次委托。这两件事都不能只靠进程隔离解决。 | **低**　可确认少量学术引用，目前的传播主要围绕综述提出的风险分类。<br>[被引 2 次](https://api.openalex.org/works/W7214038069?select=title,cited_by_count,doi) | 用跨架构分类复核首轮权限路径。把至少一个风险对应到宿主执行检查或运行时检查。 | planned | when-the-agent-becomes-the-kernel |
| T075 | P1 | <a id="work-sourcecap"></a>LLM Agent Capabilities Should Follow Task Intent and Context Source<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_29.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 身份与授权安全 | IntentCap 解决不同信息来源混在一个模型上下文中的授权问题。用户可以决定把文件发给谁，文档正文可以提供内容，但正文自己不能扩大收件人范围。<br>方案把用户意图、工作流说明、工具参数定义和运行环境分别作为部分授权信息的来源。模型拟定短期许可，确定性的检查器核对每个字段由谁提供、后续范围有无扩大，再决定能否执行。 | **低**　预印本已有少量引用，跨业务接口采用参数级授权的成本仍待核实。<br>[预印本被引 4 次](https://api.openalex.org/works/W7213241428?select=title,cited_by_count,doi) | 将用户意图与文档来源分别纳入授权，能直接检验委派时权限如何收窄。先核对一个含外部数据的调用。 | planned | llm-agent-capabilities-should-follow-task-intent-and-context-source |
| T053 | P2 | <a id="work-secure"></a>Toward Securing AI Agents Like Operating Systems<br>[论文](https://arxiv.org/abs/2605.14932) | paper | 身份与授权安全 | 作者把长期个人助手视为需要管理多个主体和权限的系统，研究第三方技能、本地工具和外部输入如何改变用户原先理解的授权范围。<br>论文先从公开项目归纳共用架构，再沿输入、插件和资源访问路径分析风险，并对四个同类助手做案例研究。阅读时可把每项保护对应到具体组件，区分模型自行判断与系统强制检查。 | **低**　可见影响来自论文引用。研究范围限于作者选择的四个样本及其版本。<br>[被引 10 次](https://api.openalex.org/works/W7161309496?select=title,cited_by_count,doi) | 复用跨框架风险案例，检查同类问题是否在另一种宿主权限模型下仍然成立。 | planned | toward-securing-ai-agents-like-operating-systems |
| T074 | P2 | <a id="work-ak"></a>AgentKernel<br>[论文](https://arxiv.org/abs/2609.29647) | paper | 身份与授权安全 | AgentKernel 提出让身份、输入、记忆和工具执行都经过统一的可信边界。它关注跨组织委派和长期记忆场景，例如一个外部文档中的信息何时能进入记忆，又何时能影响后续操作。<br>设计把身份与委派、外来输入处理、带来源约束的记忆和动作检查分开。关键要求是实际操作必须经过策略执行点，Agent 自身不能随意改写这些限制。还要明确底层机制能强制保证哪些条件。 | **低**　已有少量论文引用。公开材料以架构和安全分析为主，第三方部署与运行开销未知。<br>[被引 3 次](https://api.openalex.org/works/W7214329609?select=title,cited_by_count,doi) | 覆盖整个生命周期的信任模型可用于安全专题。选一条输入到执行的路径核对实现范围。 | planned | agentkernel |
| T085 | P2 | <a id="work-iso"></a>Isolation in the Age of Agents<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_2.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 身份与授权安全 | 这篇论文研究不同工具是否值得分配同样强的隔离。读文件、运行编译器和长期浏览器会话对宿主的影响不同，全部放进相同环境可能造成额外开销或相互干扰。<br>作者提出风险期望指标 EoR，结合工具与共享内核状态的交互来估计干扰风险，再通过回放工具调用轨迹，比较不同运行时的排序与实际共置减速。 | **低**　一篇外部领域文章将本篇列作 Agent 隔离方向的实例，按题名和作者可与作者主页逐项对应。可见传播限于被外部点名介绍；未找到其他团队复用 EoR 指标或回放实验的记录。[领域文章](https://gravity.fast/blog/what-is-an-agent-operating-system/) · [第一作者的论文目录](https://anjali05.github.io/) | 当工具并发密度影响隔离选择时，复查 EoR 是否能预测共置减速，并单独评价访问控制。 | planned | isolation-in-the-age-of-agents |
| T086 | P2 | <a id="work-cap"></a>Securing Agentic AI with OS-Level Intent-Driven Capabilities<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_20.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 身份与授权安全 | 这篇愿景论文聚焦短期委派。用户可能只想让助手整理一份文档，而账户实际上可以访问整个工作目录。系统需要把本次目标转成更小的资源范围。<br>作者提出由用户意图推导任务专用的访问能力，再在操作系统边界约束实际请求。需要明确对象、允许的动作和持续时间。遇到含糊目标时，如何向用户补问、怎样安全缩小范围仍是设计难点。 | **低**　Silent Zero 的外部研究笔记专门分析了本篇如何从任务意图生成短期能力，以及系统调用边界的作用。该笔记标注使用了 LLM 辅助评阅，可作为有限的设计传播证据；尚未核实独立部署。[针对该论文的技术笔记](https://silentzero.ooo/wiki/sources/2026-lourenco-securing-agentic-ai.html) | 已有外部设计对照，适合与其他能力委托方案比较。重点检查具体任务如何缩小资源范围和授权期限。 | planned | securing-agentic-ai-with-os-level-intent-driven-capabilities |
| T097 | P2 | <a id="work-ms"></a>Microsoft Agent OS 模块<br>[模块](https://github.com/microsoft/agent-governance-toolkit/tree/main/agent-governance-python/agent-os) | open-source | 身份与授权安全 | Microsoft Agent Governance Toolkit 中的 Agent OS 模块面向已有 Agent 应用的开发者。它希望把组织的使用规则放到统一位置，在工具调用时检查，并留下允许或拒绝的依据。<br>框架适配器把动作交给策略组件，按规则决定是否继续，并收集相关记录。部署时最重要的是列出实际接入的工具路径，确认哪些请求经过适配器、哪些还需宿主或下游服务另行控制。 | **中**　12 月 14 日，PyPI Stats 显示模块包 agent-os-kernel 近一个月下载 13,703 次，近一周 2,379 次。仓库的 5.0 打包配置将此名称作为迁移到共享核心包的入口。计数可证明该包名的分发规模，其中可能含自动安装和迁移流量，独立部署数未知。[包级下载统计](https://pypistats.org/api/packages/agent-os-kernel/recent) · [发行包](https://pypi.org/project/agent-os-kernel/) · [模块打包配置](https://github.com/microsoft/agent-governance-toolkit/blob/main/agent-governance-python/agent-os/pyproject.toml) | 包级传播使其适合作为应用层治理对照。先确认所查版本，再沿一次工具调用核实适配器实际覆盖的边界。 | planned | microsoft-agent-os |
| T120 | P2 | <a id="work-middle"></a>The Agent in the Middle · Android AppFunctions<br>[论文与机构记录](https://dspace.networks.imdea.org/handle/20.500.12761/2072) | paper | 身份与授权安全 | 这项研究分析 Android AppFunctions。多个应用可以把操作交给系统助手发现和调用，用户一次请求就可能跨越原本互相隔离的应用，因此需要重新识别谁在代表谁访问数据。<br>作者把用户、助手执行端、操作系统和功能提供方分开建模，检查权限怎样沿调用传递、外部内容怎样影响选择，以及不同应用怎样确认副作用。研究结合实际应用部署与商用设备实验。 | **中**　论文披露了两家平台厂商的直接回应。Google 与作者讨论了缓解措施，Samsung 确认收件。可确认研究触达相关平台工程团队；公开材料未证实修复上线或采用规模。[作者披露说明与附录时间线](https://dspace.networks.imdea.org/bitstream/handle/20.500.12761/2072/appfunctions.pdf?sequence=1) | 已有商用设备实验及厂商反馈，可与 AOHP 对照系统级跨应用委托在真实平台上的授权边界。 | planned | the-agent-in-the-middle |
| T112 | P3 | <a id="work-grim"></a>Grimlock<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_23.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 身份与授权安全 | Grimlock 面向可以连接外部服务的高权限 Agent。它希望管理员即使不改动每个 Agent 的代码，也能统一检查通信策略，并在事后核对谁代表谁发出了请求。<br>设计将检查放在沙箱基础设施，通过 eBPF 将相关通信交给独立管理组件，并结合可验证通道信息关联连接与执行身份。评估时需区分可识别的连接、能判断的操作语义和可保留的证据。 | **低**　预印本记录显示 0 次被引，主机层审计在其他协议或部署形态上的覆盖待核实。<br>[预印本被引 0 次](https://api.openalex.org/works/W7162645896?select=title,cited_by_count,doi) | 跨主机通信的可信来源成为必要条件时，再核对身份与审计覆盖的协议范围。 | deferred | grimlock |
| T119 | P3 | <a id="work-execute"></a>Execute-Only Agents<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_21.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 身份与授权安全 | Execute-Only Agents 针对可脚本化的任务，研究如何让模型安排数据处理步骤，同时减少不可信原始内容对模型下一步决定的影响。<br>作者提出让规划模型只获得编写操作所需的最少信息，原始数据由执行路径处理。这样模型可以指示程序搬运或转换内容，而无需亲自读取每一段文本。确实要求模型理解全文的任务会遇到适用边界。 | **低**　研讨会公开了本篇演讲，12 月 14 日录像显示 26 次观看。可以确认有小范围传播；作者主页与会议论文为同一工作，尚缺外部实现或部署。[报告录像](https://www.youtube.com/watch?v=YrFoI7CLIgQ) · [作者存档稿](https://people.cs.vt.edu/djwillia/papers/agenticos26-xoa.pdf) | 适用范围集中在可脚本化任务。研究需要区分模型规划和原始数据执行时，再检查其能力边界。 | deferred | execute-only-agents |

<a id="section-2-10"></a>
<a id="tasks-2-10"></a>

#### 2.10 系统调用与通信接口

系统调用是程序请求内核服务的入口；本类也涵盖由运行时或应用提供的动作接口。阅读时要分清请求最终由内核、桌面还是应用执行。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T087 | P1 | <a id="work-rethink"></a>Rethinking OS Interfaces for LLM Agents<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_2026_paper_9.pdf) · [ASPLOS 2026 AgenticOS 研讨会](https://os-for-agent.github.io/asplos-2026.html) | paper | 系统调用与通信接口 | 论文提出声明式模型接口 DMI，让模型描述希望达到的界面状态，把定位菜单和操作控件交给执行层。比如把所有幻灯片背景改成蓝色，模型可以表达目标而无需逐次猜测鼠标位置。<br>作者将语义选择与界面导航分开，为应用建立导航图，执行层据图找到控制项并完成交互。建图需要工具支持和一定人工参与，应用界面变化后还要考虑维护。在 Word、PowerPoint 和 Excel 的 OSWorld-W 任务中，作者报告相对 UFO2 的成功率提高 29.6 个百分点、步骤减少 43.5%。 | **低**　12 月 14 日研讨会录像显示 80 次观看，能确认有限的公开传播。办公应用上的实验结果仍缺独立复现。<br>[报告录像](https://www.youtube.com/watch?v=RreZjjV8QI0) · [研讨会幻灯片](https://os-for-agent.github.io/slides/rethinking-os-interfaces-slides.pdf) | 已有任务级对照，可用于检验改造系统接口能否减少 GUI 操作。优先复查与 UFO2 的任务、应用和基线是否一致。 | planned | rethinking-os-interfaces-for-llm-agents |

<a id="section-2-11"></a>
<a id="tasks-2-11"></a>

#### 2.11 可观测性与系统验证

可观测性帮助解释一次执行中时间和资源花在哪里；系统验证检查某项约束在指定条件下是否成立。运行轨迹、性能测量和形式化证据各能回答不同的问题。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T088 | P2 | <a id="work-prof"></a>AgentPProf（研讨会议程写作 AgentProf）<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_27.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 可观测性与系统验证 | AgentPProf 关注多次运行中反复出现的成本热点。例如同一个任务偶尔很慢，开发者需要知道时间和 Token 长期花在搜索、推理、等待工具还是重试上。<br>作者用语义操作栈替代只跟踪程序函数的调用栈，把不同运行中功能相近的步骤归到一起，逐层分摊资源消耗。这样既能从总成本往下查，也能比较改动前后同一操作的开销。 | **低**　同项目的预印本记录显示被引为零；作者链接的 AgentSight 仓库提供了实现线索。<br>[同项目预印本被引 0 次（2026-12-14，OpenAlex）](https://api.openalex.org/works/W7213675650?select=title,cited_by_count,doi) · [AgentSight 仓库](https://github.com/eunomia-bpf/agentsight) | 语义操作栈用于多轮热点归因。只有调用成本无法从普通日志解释时，再接入对照。 | planned | agentpprof-agentprof |
| T121 | P3 | <a id="work-formal"></a>Formal Methods as the Harness for AIOS<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_3.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 可观测性与系统验证 | 论文提出 SpecOS，研究操作系统快速接受模型生成的功能或策略时，如何保持资源有界、权限不被扩大等必须成立的条件。模型能够很快改代码，传统人工审查可能跟不上。<br>设计把系统状态表达为关系，把操作表达为可组合的函数，分阶段分析单项操作可能产生的影响，再检查组合后的执行是否符合约束。证明始终依赖写明的规则和模型边界。 | **低**　外部项目 Silent Zero 为 SpecOS 建立了独立条目，具体梳理了两阶段检查和验证边界。页面注明使用 LLM 辅助评阅、依据为 1 篇原文。可确认有限的方案传播，尚缺独立工具实现或采用记录。[SpecOS 技术条目](https://silentzero.ooo/wiki/systems/specos.html) | 已有外部梳理，但目前可读的是设计方案。形成明确的系统规范或可运行验证工具后，再评价实际覆盖的性质。 | deferred | formal-methods-as-the-harness-for-aios |
| T122 | P3 | <a id="work-gpu"></a>Preserving GPU Profiling Accuracy under Concurrent GPU-Coding Agent Workloads<br>[研讨会论文](https://os-for-agent.github.io/papers/AgenticOS_SOSP_2026_paper_18.pdf) · [SOSP 2026 AgenticOS 研讨会](https://os-for-agent.github.io/) | paper | 可观测性与系统验证 | 多个编程 Agent 在同一块 GPU 上反复修改和测量程序时，其他任务的占用会让它们误判哪次修改更快。论文研究怎样同时保留并发效率与测量可信度。<br>PROFGUARD 在计时和性能分析接口识别需要完整保护的区间，协调 CPU 调度、GPU 执行和显存管理。关键测量期间独占相关资源，其余时间继续共享，避免为整条任务长期包下一块 GPU。 | **低**　截至 2026-12-14，Semantic Scholar 收录了 Yingyi Hao 等四位作者的这篇论文，记录为 0 次被引。外部项目 nanoLAOS 的调研清单以完整题名和上海交大署名列出本篇，可见传播限于文献提及。核查 IPADS 的成果与公开仓库后，仍未找到可归属的 PROFGUARD 源码，也未找到第三方复测并发条件下计时误差的结果。[论文引用记录](https://www.semanticscholar.org/paper/84832599e5d7fbef3842dde92e6406f832502108) · [nanoLAOS 文献清单](https://github.com/Yfredy/LAOS/blob/2bcada2c29c1f11086512348c048613057d5eb40/docs/research/agentos-landscape-2026-08.md#L131) · [IPADS 成果目录](https://ipads.sjtu.edu.cn/zh/publications/) · [实验室公开仓库](https://github.com/SJTU-IPADS) | 目前仅能从原稿核查计时保护机制。待出现可复用实现或独立测量数据，再评估多 Agent 共享 GPU 时的精度与并发代价。 | deferred | preserving-gpu-profiling-accuracy-under-concurrent-gpu-coding-agent-workloads |

<a id="section-2-12"></a>
<a id="tasks-2-12"></a>

#### 2.12 具身执行

具身执行把任务落实到机器人等实体设备的感知和动作上。系统需要协调硬件资源，并在动作进行中响应新指令。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T098 | P2 | <a id="work-phy"></a>PhyAgentOS<br>[论文](https://arxiv.org/abs/2607.16636) · [仓库](https://github.com/PhyAgentOS/PhyAgentOS-core) | paper | 具身执行 | PhyAgentOS 面向需要跨游戏、模拟器和真实机器人运行的具身任务。它把一次完整会话作为调度和验收单位，让规划、执行、结果确认和经验积累可以分开演进。<br>认知层与物理运行层通过带结构化字段的 Markdown 文件交换目标、环境、能力和执行状态。运行时负责兼容性预检、动作桥接、心跳与目标设备约束，形成可检查、可版本化的记录。 | **中**　学术引用和配套仓库关注均可归到本项目。模拟环境和实机上的时延与噪声条件不同。<br>[被引 26 次](https://api.openalex.org/works/W7169856271?select=title,cited_by_count,doi) · [PhyAgentOS-core · 3,039 Star、142 Fork](https://github.com/PhyAgentOS/PhyAgentOS-core) | 具身执行可以检验跨设备状态协议。在设备专题中复核模拟与实机的时延差异。 | planned | phyagentos |
| T102 | P3 | <a id="work-typego"></a>TypeGo<br>[论文](https://arxiv.org/abs/2607.05482) | paper | 具身执行 | TypeGo 研究机器人同时接收多个目标时怎样及时响应。例如机器人正在移动，用户临时要求改变方向，等待模型完成一整轮推理可能已经太迟。<br>不同时间尺度的规划循环与动作异步进行。技能内核协调身体部件由哪个任务使用，调度器能抢占、恢复或替换任务。部分自然语言规则可转成低延迟事件处理，后续动作也可在当前运动时提前规划。在基于 Unitree Go2 的 Kalos 原型上，作者报告相较逐步规划，所测任务的单步延迟降低了 50%。 | **低**　目前可确认少量学术引用，跨机器人及复杂环境的适用性仍待验证。<br>[被引 5 次](https://api.openalex.org/works/W7167712262?select=title,cited_by_count,doi) | 扩展到机器人实时控制时，再核对抢占、截止时间与动作连续性。 | deferred | typego |

<a id="together"></a>
<a id="tasks-3"></a>

### 三、面向人机协作的 Agent OS（16 项）

[3.1 共用一个系统](#tasks-3-1) · [3.2 分别使用独立系统](#tasks-3-2) · [3.3 共享工作空间](#tasks-3-3) · [3.4 任务委派与协同执行](#tasks-3-4) · [3.5 人工干预与控制权转移](#tasks-3-5) · [3.6 代理身份与信任](#tasks-3-6) · [3.7 跨系统状态与恢复](#tasks-3-7) · [3.8 一人多 Agent 与团队协作](#tasks-3-8) · [3.9 跨设备协作](#tasks-3-9)

<a id="section-3-1"></a>
<a id="tasks-3-1"></a>

#### 3.1 共用一个系统

人和 Agent 在同一套桌面系统或应用中操作。即使用不同显示器，窗口焦点、应用动作和账号也可能共享。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T004 | P0 | <a id="work-veda"></a>Veda<br>[仓库](https://github.com/vahmoh/Veda) | open-source | 共用一个系统 | Veda 把桌面和 Agent 设计在同一套系统里。人可以自己操作窗口，让助手在旁边帮忙，也可以切到以任务为主的界面，把屏幕交给助手。切回来时原窗口仍在。它适合回答人和 Agent 能否共享一份正在进行的工作。<br>按仓库设计，Rust 微内核管理能力和隔离，Linux 驱动在虚拟机内承担硬件支持。应用声明有明确参数的动作，Agent 和键鼠操作可以进入同一段应用代码。敏感动作由系统挂起，交给桌面外壳确认。 | **中**　共享桌面原型已有社区关注。公开材料来自作者，实际硬件覆盖、独立使用和授权保证仍待验证。<br>[Veda · 124 Star、17 Fork](https://github.com/vahmoh/Veda) | 共享应用动作是人和 Agent 在同一系统协作的直接样本。先沿一次敏感动作追踪确认、拒绝与回执，核实微内核和桌面实际承担的职责。 | planned | veda |
| T055 | P1 | <a id="work-spaceo"></a>SpaceO<br>[仓库](https://github.com/ParthJadhav/SpaceO) | open-source | 共用一个系统 | SpaceO 让一个或多个 Agent 在 Mac 的虚拟显示器上使用图形应用。人继续使用实体屏幕和键鼠，Agent 则能观察各自窗口、操作控件并检查结果。<br>项目用虚拟显示器保持窗口可绘制，通过系统辅助功能、截图和定向输入控制应用，并提供命令行和 MCP 接口。文档列出可能抢占焦点而受限的应用。 | **中**　虚拟显示器工具已有百余 Star。演示给出了操作路径，实际并行任务成功率待测。<br>[SpaceO · 138 Star、7 Fork](https://github.com/ParthJadhav/SpaceO) | 同类工具中有一定关注，虚拟显示器又提供独特对照。与独立图形会话比较焦点、剪贴板和账号是否共享。 | planned | spaceo |

<a id="section-3-2"></a>
<a id="tasks-3-2"></a>

#### 3.2 分别使用独立系统

Agent 有单独的操作环境，可以是一台虚拟机、独立图形会话或另一名本机用户的桌面。这几种安排对输入、文件和凭证的隔离程度不同。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T024 | P0 | <a id="work-core"></a>Mola Core<br>[仓库](https://github.com/obaid/mola-core) · [文档](https://mola.sh/docs/) | open-source | 分别使用独立系统 | Mola Core 是给 Agent 准备独立桌面计算机的本地引擎。它能创建和管理机器，让 Agent 执行命令、读写文件、查看屏幕和操作键鼠。人可以从浏览器进入这台虚拟机，自己的电脑仍可继续工作。<br>默认方案把 Arch Linux 与 Hyprland 组成的 Omarchy 桌面放进虚拟机，通过 REST 或 MCP 暴露操作。部分环境也支持 Ubuntu 镜像。主机提供计算资源，虚拟机保存桌面与应用状态。人使用的宿主系统无需安装 Omarchy。 | **中**　Mola Agent 直接复用引擎，属于同一开发者生态；尚无独立客户规模或 Omarchy 官方合作的证据。<br>[mola-core · 7 Star、0 Fork](https://github.com/obaid/mola-core) · [Mola Agent](#work-agent) | Omarchy 作为来宾镜像，把同一桌面用于宿主和分机的差异变成可查的工程问题。沿一次浏览器接管核对虚拟机中的输入、文件与登录状态。 | planned | mola-core |
| T025 | P0 | <a id="work-desk"></a>Agent Desktop<br>[仓库](https://github.com/FilipNowakowicz/agent-desktop) | open-source | 分别使用独立系统 | Agent Desktop 让 Agent 在独立的 Linux 图形会话里工作，人可以继续使用自己的桌面。Agent 可启动应用、查询窗口、截屏和发送输入，人也可以观察或接管。<br>项目用独立的 Wayland 显示连接、应用配置与输入路由组织无显示器会话，通过 CLI 或本地 MCP 服务控制。应用仍以宿主用户身份运行，可能访问相同的文件和网络。分开键鼠焦点并不会自动分开权限。 | **低**　独立 Linux 图形会话实现已有少量关注，第三方使用规模未知。<br>[agent-desktop · 5 Star、2 Fork](https://github.com/FilipNowakowicz/agent-desktop) | 公开传播较小，但它提供首轮缺少的独立图形会话基线。先核实同一宿主上输入、文件和凭证分别由谁共享。 | planned | agent-desktop |
| T056 | P2 | <a id="work-warm"></a>Warmwind OS<br>[设计说明](https://about.warmwind.com/warmwind-os-building-the-ai-operating-system-for-everyone/) · [架构说明](https://about.warmwind.com/we-built-an-operating-system-for-ai-but-is-it-really-one/) | product | 分别使用独立系统 | Warmwind OS 把运行在云端的计算机交给 Agent 操作。用户通过浏览器交代工作、观察软件界面和结果，适合研究一个持续工作的远端桌面如何承接日常事务。<br>按厂商架构说明，服务端使用定制 Linux 镜像，将自动化运行时与图形界面结合。Agent 能操作现成应用、填写表单和处理跨软件流程，用户设备主要承担远程入口。需另查凭证保存和人工接管的具体保证。 | **中**　厂商披露了测试期激活人数，KinetixOS 仓库将 Warmwind 列为设计灵感；底层实现和使用规模主要依据厂商说明。<br>[厂商披露测试期激活数百名用户（2026，未给精确人数）](https://about.warmwind.com/warmwind-launches-international-rollout-of-autonomous-ai-workers/) · [KinetixOS](#work-kin) | 已有云端桌面路线及设计借鉴，可用于托管产品专题。先核对服务端 Linux 与浏览器入口各自负责的步骤。 | planned | warmwind-os |
| T076 | P2 | <a id="work-sandbar"></a>Sandbar<br>[仓库](https://github.com/jdrolls/sandbar) | open-source | 分别使用独立系统 | Sandbar 为 Agent 准备可自托管的 Linux 图形桌面。用户在浏览器同一页看到聊天和实时屏幕，可以观察任务、介入输入，也可以通过接口管理多台环境。<br>每个环境把 Debian、XFCE、桌面串流和 Agent 放进 Docker 容器。管理服务负责创建、认证、转发与 MCP 接入。容器共享宿主内核，判断隔离范围时还需检查挂载、网络和会话凭证。 | **低**　仓库有少量关注，独立部署规模未知。<br>[sandbar · 8 Star、1 Fork](https://github.com/jdrolls/sandbar) | 容器桌面补充虚拟机方案。需要比较开销或人工接管延迟时核对同一任务的行为。 | planned | sandbar |
| T113 | P2 | <a id="work-macdesk"></a>Agent Desktop · macOS 账户方案<br>[仓库](https://github.com/kyle-meinhardt/agent-desktop) | open-source | 分别使用独立系统 | 这个 macOS 项目让 Codex 使用另一名本机用户的桌面，当前用户仍可正常工作。它与清单中的 Linux Agent Desktop 是两个独立仓库。<br>后端连接 macOS 的屏幕共享服务，将截图、点击、输入和快捷键等动作暴露给 MCP 客户端。人可用屏幕共享观察，也可以用只读预览查看。 | **低**　独立 macOS 账户方案仅有少量仓库关注，已公开的测试限于指定系统与硬件。<br>[agent-desktop · 1 Star、0 Fork](https://github.com/kyle-meinhardt/agent-desktop) | 独立 macOS 用户提供账号级隔离对照。核对第二账户的文件授权，以及两个桌面仍能接触哪些主机资源。 | planned | agent-desktop-macos |

<a id="section-3-3"></a>
<a id="tasks-3-3"></a>

#### 3.3 共享工作空间

看双方共同操作哪份文件、目录或任务产物。人和 Agent 即使在不同系统中运行，也可能同时写入挂载的同一份文档。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T077 | P1 | <a id="work-agent"></a>Mola Agent<br>[仓库](https://github.com/obaid/mola-agent) | open-source | 共享工作空间 | Mola Agent 是可直接研究人机交接的聊天应用。用户交代任务后，可在对话旁打开实时桌面，看到 Agent 正在操作什么，必要时亲自修改，再让 Agent 继续。文件结果、操作记录与审批请求都可以在任务过程中查看。<br>应用连接本地 Mola Core 或云端机器。模型负责选择动作，后端在真实桌面上执行，浏览器展示同一会话并接收人的输入。清空对话、换一台机器和保留已有文件是不同操作，适合检查会话与计算机如何绑定。 | **低**　文档和演示覆盖人工输入与交还；仓库快照中尚无 Star 或 Fork，实际用户数未知。<br>[mola-agent · 0 Star、0 Fork](https://github.com/obaid/mola-agent) | 它提供 Mola Core 的人工委派和交还入口。与引擎配套查一次审批及结果回读，避免仅从底层接口推断用户体验。 | planned | mola-agent |
| T089 | P1 | <a id="work-cowork"></a>Claude Cowork 的本地工作区与虚拟机<br>[架构说明](https://www.anthropic.com/research/how-we-contain-claude) | product | 共享工作空间 | 这里只研究 Claude Cowork 的工作区边界。用户选择本地目录，把文档整理等工作交给 Agent，仍可用自己的应用查看和修改文件。双方不必共用一块屏幕，仍然可能修改同一个对象。<br>Anthropic 说明了两代架构。早期把整个 Agent 放进本地虚拟机，后来将对话与决策循环移到虚拟机外，保留代码在虚拟机内执行。这样即使环境启动失败，助手仍能解释问题。 | **中**　除厂商的架构说明外，已有用户记录实际使用挂载目录处理草稿。证据归属工作区功能，功能级采用规模未知。<br>[用户在挂载目录中处理草稿的记录](https://simonwillison.net/2026/Jan/12/claude-cowork/) | 两代架构提供了天然对照。沿一次挂载目录中的改稿，核对谁能写入、代码在哪里执行，以及虚拟机启动失败后哪些操作还能继续。 | planned | claude-cowork-workspace |

<a id="section-3-4"></a>
<a id="tasks-3-4"></a>

#### 3.4 任务委派与协同执行

委派关心“下一步由谁负责”。人和 Agent 可以拆分任务、交换中间产物或调整分工，双方未必需要接管对方的界面。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T047 | P1 | <a id="work-cocoa"></a>Cocoa<br>[论文](https://arxiv.org/abs/2412.10999) · [CHI论文](https://doi.org/10.1145/3772318.3791673) · [作者全文](https://kevinpjk.github.io/assets/pdf/cocoa_chi_2026.pdf) | paper | 任务委派与协同执行 | Cocoa 面向研究等需要持续调整的长任务。用户与 Agent 共同维护可编辑的计划，可以把某一步交给对方，也可以自己做完部分工作后再安排余下步骤。<br>原型借鉴计算笔记本，将计划拆成可分派、可执行、能查看中间产物的步骤。规划和执行交替发生。这样，人可以改某一步的负责人或结果，无需把整段对话重新转述给 Agent。CHI 2026 论文报告了 16 人实验及 7 人参与的一周实地研究，场景限于研究工作。 | **中**　论文已有数十次引用，目标用户参加过实地研究，影响主要见于协作交互研究。<br>[被引 89 次](https://api.openalex.org/works/W4405469679?select=title,cited_by_count,doi) | 已有共同规划和执行的用户研究。借用逐步分工方法，检查桌面交接后谁负责下一步确认。 | planned | cocoa |

<a id="section-3-5"></a>
<a id="tasks-3-5"></a>

#### 3.5 人工干预与控制权转移

接管关心“现在谁能操作”。例如用户接手浏览器完成登录时，要分别看键鼠输入是否切换，以及 Agent 已排队的写入是否停止。

相关对象　[Stop Means Stop（停止后的在途写入）](#work-stop) · [Mola Core（虚拟机桌面接管）](#work-core) · [Simular Sai（多机桌面接管）](#work-sai)

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T057 | P1 | <a id="work-cleo"></a>CLEO · When to Hand Off, When to Work Together<br>[论文](https://arxiv.org/abs/2603.02050) · [演示](https://cleo.kixlab.org/) | paper | 人工干预与控制权转移 | CLEO 研究人与 Agent 同时在一份作品上工作时，用户何时愿意接手、何时愿意并行。人可能只想改一个细节，也可能已经完成整步工作。如果助手误解改动，继续执行就会覆盖人的成果。<br>研究原型跟踪用户在共享空间里的动作，并有选择地调整尚未完成的计划。可以据此区分三种交还情形，即人改了偏好、人已经完成某一步、人只是制作了一个候选副本。三种情形应该产生不同的后续动作。两项研究分别有 10 名和 12 名设计师参与，第二项分析了 255 轮交互。 | **中**　论文已有早期引用，目标用户参加过多轮设计任务研究。对其他行业任务的影响仍待观察。<br>[被引 5 次](https://api.openalex.org/works/W7133305776?select=title,cited_by_count,doi) | 研究记录了人主动改稿后的交互，可检验系统何时应重规划。将其与可观测的停止、恢复行为对照。 | planned | cleo |
| T123 | P1 | <a id="work-chatdelegate"></a>ChatGPT agent 的虚拟浏览器接管<br>[产品说明](https://openai.com/index/introducing-chatgpt-agent/) | product | 人工干预与控制权转移 | ChatGPT agent 在远端虚拟浏览器中处理多步任务。遇到登录、验证码或支付信息输入时，用户可以接手当前页面，完成操作后将浏览器交还给 Agent。<br>切换的是同一浏览器会话的输入权。已登录的网页在交还后可能继续使用同一账号，这使它适合研究人工输入与后续授权的边界。 | **中**　Android Authority 的实测记录了购物时交还浏览器完成验证码、登录与支付信息输入；另有多名用户报告，收到接管提示时可操作的浏览器界面已经消失。成功交接和失败反馈都能定位到该功能，功能级活跃用户总数未公开。[购物流程实测](https://www.androidauthority.com/chatgpt-agent-review-3583538/) · [接管失败的用户记录](https://www.reddit.com/r/ChatGPTPro/comments/1pvioiy/agent_mode_prompts_for_takeover_but_has_closed/) | 已有实际交接与失败案例，优先用于检验谁持有输入权、登录状态能否延续，以及接管界面消失时怎样恢复。 | planned | chatgpt-agent-virtual-browser |

<a id="section-3-6"></a>
<a id="tasks-3-6"></a>

#### 3.6 代理身份与信任

看 Agent 代表谁做事、哪份授权随任务传递，以及什么结果需要本人确认。多人或多 Agent 共写文件时，操作归属和最终批准权可能分属不同主体。

相关对象　[OpenShell（宿主策略）](#work-shell) · [IntentCap（任务与参数授权）](#work-sourcecap) · [Android AppFunctions（跨应用委托）](#work-middle)

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T078 | P1 | <a id="work-aegis"></a>Aegis OS · 工作区事务与授权<br>[论文](https://arxiv.org/abs/2611.08516) · [仓库](https://github.com/heurion-org/aegis-os) | paper | 代理身份与信任 | Aegis OS 服务于多个编程 Agent 在同一项目上并行工作的场景。它尝试把大量细碎确认合并到工作区变更的审核中，让人可以检查要保留什么、哪些修改互相冲突。<br>Rust 运行时为执行者准备隔离环境和写时复制的工作副本，结合受控外联、凭证处理与任务间通信。文件修改可以暂存，但已向远端发出的请求需要另行管理。适合把文件冲突、撤权和外部提交分开测试。作者结合受控实验和 52 个编程会话评估提示次数，结果依赖工具和策略。 | **低**　该论文记录和作者仓库均显示传播尚早。作者报告的提示次数变化取决于工具和策略。<br>[被引 0 次](https://api.openalex.org/works/W7225610364?select=title,cited_by_count,doi) · [aegis-os · 1 Star、0 Fork](https://github.com/heurion-org/aegis-os) | 事务工作区把授权与最终提交分开，可直接比较逐步审批和事后审核。先核对人工改稿冲突如何处理。 | planned | aegis-os-heurion |

<a id="section-3-7"></a>
<a id="tasks-3-7"></a>

#### 3.7 跨系统状态与恢复

这里串看多个子类共有的恢复问题：桌面、工作区或执行者切换后，哪些状态可以接续，哪些外部动作仍然有效。下列链接指向各工作的主分类。

关联对象　[Mola Core](#work-core) · [DeltaBox](#work-delta) · [Externalization Barriers](#work-barrier) · [Fly.io Sprites](#work-sprites) · [CLEO · When to Hand Off, When to Work Together](#work-cleo) · [TimeTravelContainer](#work-ttc) · [Modal Sandboxes](#work-modal)

<a id="section-3-8"></a>
<a id="tasks-3-8"></a>

#### 3.8 一人多 Agent 与团队协作

看一个人或团队同时协调多个 Agent 或多台工作机时，怎样安排任务、区分各自账号，并找到需要人工介入的会话。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T090 | P2 | <a id="work-sai"></a>Simular Sai · Screens<br>[多机操作](https://academy.simular.ai/guides/screens) · [接管说明](https://www.simular.ai/articles/human-in-the-loop-ai-agents) | product | 一人多 Agent 与团队协作 | Simular Sai 的 Screens 让一名用户把研究、工程等任务分派给不同计算机。需要判断或登录时，用户可以查看并接手对应桌面。<br>每台机器保留各自的桌面、会话和登录账号。指南涵盖云端计算机和自有 Mac，因此同一次委派可能涉及不同机器上的授权。 | **低**　OrchestriAI 的外部比较明确讨论了一人分派多台桌面、观察执行和接手操作，与 Screens 指南对应。可确认多机模式已有外部讨论；文章依据厂商公开材料，尚缺独立团队实际使用多台机器的记录或 Screens 用户数。Simular 的 2,150 万美元 A 轮属于公司。[多机模式比较](https://www.orchestriai.com/blog/simular-sai-fleet-computer-use-vs-openclaw-hermes) · [Screens 指南](https://academy.simular.ai/guides/screens) · [融资公告](https://www.simular.ai/articles/simular-raises-21-5m-to-build-autonomous-computer-agents) | 多机分派能检验授权是否随任务转移。选一次跨机交接，核对两端账号、接手后的输入权和撤权范围。 | planned | simular-sai-screens |
| T091 | P2 | <a id="work-cloud"></a>Mola Cloud<br>[产品](https://mola.sh/) · [文档](https://mola.sh/docs/) | product | 一人多 Agent 与团队协作 | Mola Cloud 为需要反复使用同一台计算机的 Agent 托管 Linux 桌面。用户可选择 Omarchy 或 Ubuntu，保留文件、已安装软件和登录状态，并通过实时界面观察或接手操作。<br>平台把计算资源和持久磁盘分开管理。机器停止后保留磁盘，再次启动时可以继续使用已有环境。接口供 Agent 控制，凭证服务处理保存的登录信息。磁盘恢复是否也恢复特定应用会话，需要按应用检查。 | **低**　可核实的使用来自同一产品线的 Mola Agent 云端连接。客户数、长期可用性和跨机协作效率缺少独立数据。 | 本地 Mola Core 已能说明独立桌面交接。需要评估云端磁盘、凭证和长期会话时，再查托管环境。 | planned | mola-cloud |

<a id="section-3-9"></a>
<a id="tasks-3-9"></a>

#### 3.9 跨设备协作

聚焦同一项工作怎样跨本机、其他设备或云端执行。例如从 Mac 读取讲义再生成演示文稿时，要能追踪文件在哪里读取、处理和写回。

| ID | 优先级 | 研究对象 | 计划调研视角 | 工作分类 | 工作简介 | 影响力及依据 | 优先级理由与下一步 | 状态 | 对象 ID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T124 | P2 | <a id="work-pcomputer"></a>Perplexity Personal Computer 的本地与云端协作<br>[产品说明](https://www.perplexity.ai/changelog/personal-computer-for-all-users-on-mac) | product | 跨设备协作 | Perplexity Personal Computer 把 Mac 上的文件、应用和 Comet 浏览器上下文连接到 Computer。用户可授权访问本地资料，结合网页整理简报，再将结果写回工作环境。<br>公开说明给出了本地连接和可选访问范围；底层调度、缓存和各处理步骤的位置仍缺直接材料。 | **中**　ZDNET 作者在 Mac 上实测 5 个任务，包括把自己授课用的 Word 讲义转换为 PowerPoint，以及从 OneDrive 选取文章生成双语材料。可确认有独立用户实际使用本地及连接服务的工作流；未披露活跃设备数或处理地点的逐步记录。[ZDNET 实测转载](https://tech.yahoo.com/ai/perplexity-ai/articles/gave-perplexitys-agentic-ai-5-171225957.html) · [Mac 版发布说明](https://www.perplexity.ai/changelog/personal-computer-for-all-users-on-mac) | 已有跨应用文件实测。沿一次讲义转换追踪本机读取、传输和写回，再检查断开 Mac 连接后任务能否继续。 | planned | perplexity-personal-computer |
