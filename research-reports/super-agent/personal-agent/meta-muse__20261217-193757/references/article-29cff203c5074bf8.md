# 我们如何为 Muse 构建安全机制

Source: https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse

Accessed (UTC): 2026-11-11

[Muse 博客](https://muse.ai/blog)

![](<https://muse.ai/_next/image?url=%2F_next%2Fstatic%2Fmedia%2Fhero_video_poster.2il2882-5yxe5.jpg&w=3840&q=75&dpl=dpl_ENvPqZMrBSsth7d1f7URMRsjic4d>)

# 我们如何为 Muse 构建安全机制

**Tarek Sheasha**

2026年9月8日

今天，我们发布了个人智能体 Muse。自 2026 年初起，我们就一直在研发并内部试用 Muse。刚开始使用时，我们就看见了真正的个人超级智能的雏形：一款懂你的智能体，能够切实执行任务、在后台工作、启动大量子智能体、自主构建工具，还可以进行自我迭代。

这是我们首次将收件箱、日历和框架交给一款软件让其无人值守运行，而这并非总是按计划运行。要让这项技术为所有人服务，需要仔细设计和工程化，以便更安全地运行。因此，这个项目的工作大部分集中在了这一点上。这篇文章详细解释了我们的方法。

We trained our model with a specific focus on the areas that are critical for an agent like this: zero-shot tool calling using CLIs and skills, long context, long-trajectory instruction following with inherent awareness of prompt injection, and multi-agent coordination.

No matter how strong the model is at the core, any agent like this will still make mistakes, and it will sometimes be attacked via the data it reads. So we designed the system to assume the agent may be under attack and limit the potential damage — the harness runs in its own isolated cell, it doesn’t see real credentials, and every interaction with the outside world runs through a Sentinel which the agent can’t override. Muse can and will still make mistakes, but we expect they’ll be much less frequent and cause much less damage due to the safety systems we’ve built in.

We’ve hardened Muse based on extensive dogfooding, agentic red teaming, and against issues found in real adversarial scenarios by security researchers in our private bug bounty program. Today, we’re opening the Muse bug bounty program to anyone to responsibly disclose issues. The program awards up to $300,000 for valid reports, including up to $130,000 for successful prompt injection attempts that affect one user.

通过深入探讨 Muse 的底层运行方式，我们希望让你了解在实践中，你可以如何信任它，以及你可以信任它的程度。以下内容介绍了系统发布时的情况。当然，我们会继续关注不断变化的威胁环境，并根据需要进行更新。

## The Lay of the Land

### 你云电脑中的智能体

You and your Muse share your own dedicated computer in the cloud. This is where your Muse lives and where all data and credentials for any service you connect are securely stored. Each Virtual Machine(VM) is an isolated linux box with a browser and enough storage, CPU, and memory to do real work — like compiling code the agent writes, developing custom skills and handling concurrent sub-agents and crons.

### 你的电脑，你的数据

你的专用虚拟机是记录你在 Muse 中所输入内容的系统。如需进行推理和遥测（如下所述），Muse 会从虚拟机发送有限的数据。

### 客户

Muse 客户端（iOS 和 Android 应用、网页用户界面）通过安全传输层直接连接到你的虚拟机。

### 连接器

Muse is most useful when you connect it to your email and other systems like your car or your home. We’ve built an initial set of connectors to third-party systems and to other Meta apps like Instagram and Facebook. For each connector, we worked closely with the service provider to integrate their API, and we’ve written and iterated on SKILLs — detailed instructions to Muse — on how to get the most out of each connector. Muse can also write its own custom connectors for other services you care about if they have their own APIs or CLIs.

## Muse 安全虚拟机

虚拟机的架构经过精心设计，通过 Linux 隔离原语将你和 Muse 的操作与我们内置的所有功能隔离开来，以确保你的安全。正确的思维模型是：一个盒子上有两个独立的安全域，而不是一个拥有 root 权限的大语言模型 (LLM) 驱动智能体。

![Muse 系统架构，展示了用户控制选项、隔离运行单元、主机端安全和凭证服务、Sentinel，以及与外部服务的连接。](../assets/article-29cff203c5074bf8-image-d873b7cda1920b9c.png)

Hatch[1 个](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse#hatch-name-footnote)守护进程（核心智能体运行框架）以及包含你的工作空间和文件的文件系统、Muse 代表你执行的所有二进制文件和工具都在`systemd-nspawn`运行时容器中运行。运行时单元中的 root 用户将录映射到无特权的主机用户，因此运行时单元 root 不是主机 root。单元有自己的根文件系统（包括完整的 debian 镜像），独立于存储你的其他敏感数据的主机文件系统。它还可以获得虚拟网络接口、过滤系统调用（例如没有`io_uring`）和有限的内核功能（例如没有`CAP_SYS_PTRACE`和`CAP_NET_ADMIN`）。

Security-sensitive services exist outside the runtime cell. This split is important as the runtime cell is expected to process untrusted data. These run as separate systemd units:

* `hatch-safety`运行一组独立的模型和分类技术，检查核心模型推理的请求和响应。这些技术对于控制前沿风险和识别其他威胁（例如提示注入尝试）至关重要。在运行时单元之外运行这些技术意味着攻击者无法禁用这些保护措施。
* `privsep`工作人员使用严格限定范围的权限执行内置连接器代码，防止连接凭证超出代理程序的访问范围。
* `hatch-authd` is responsible for credential storage (including OAuth tokens for third-party services you choose to connect – these are stored in your VM, not in centralized Meta infrastructure) and for credential surrogation so your main agent never sees sensitive credentials.
* Sentinel 是连接器操作和网络出站的唯一权限授权系统。
* All durable application state is stored in a postgres database separate from the runtime cell and from the credential store.
* 用于推理和遥测的代理会向外部基础设施开放受限路径。

运行单元与虚拟机内其他服务之间的所有通信，均通过包含 SO\_PEERCRED 和对等方 ACL 的 Unix 域套接字进行。该机制提供经内核身份验证的最小权限进程间通信，不存在可窃取的密钥。

## 内置“哨兵”

Sentinel 是独立于你 Muse 的主机端智能体。它是唯一的权限管控主体，负责批准通过连接器对第三方服务执行操作，以及所有网络出站流量。Muse 发起操作请求，但只有 Sentinel 能授予执行操作的权限。

### 连接器

When Muse wants to take action via a connector, the relevant connector tool is invoked in the runtime cell. That submits a request to Sentinel describing the connector, which method is to be invoked, the class of action, its scope, and context of what the user asked for from which Sentinel generates a user-visible purpose for the request. Sentinel evaluates the connector policy, which has been set by the user, and decides whether the action should be **允许、拒绝** or to **询问** the user.

### 网络出站

每个具体的网络请求在出站时都受到 Sentinel 的监控。运行时流量通过配置了 Linux 网络控制选项（userns、veth 边界和 eBPF 筛选条件）的转发代理服务器，发送给 Sentinel。Sentinel 可以在第 4 层和第 7 层评估目标位置：主机名、解析后的最终目标 IP 地址、端口、协议、HTTP 方法、路径和实际的解码请求。SSRF 限制条件可防止明显公开的主机名在 DNS 查询后解析私密基础设施。

Sentinel 还会为任何需要私密或授权口令的请求执行实时凭证插入。对于所有这类请求，运行时单元或工作程序中的代码只能看到由 authd 制作的“代理”口令。具体网络请求获得授权后，Sentinel 会在网络边界将所有代理口令替换为从 authd 获取的真实凭证。代理程序永远看不到真实口令，这意味着任何试图通过提示注入或其他方式强迫代理程序透露实际的私密信息都是徒劳。

To balance the signal-to-noise ratio of user approvals, Muse uses kernel-level data flow tracking, which we call “tainted egress.” Each tool execution process starts in a clean state and becomes tainted if it reads user data. Clean network requests that already qualify for a narrowly bounded auto allow policy — and which also pass other checks on the outbound URL — can be allowed through without bothering the user. Taint information is used to determine suitable user approval for requests. Tainted or unverifiable processes lose auto-allow and fall back to the normal approval flow. The implementation uses eBPF `cgroup` programs for network interception and process attribution, plus eBPF programs attached to Linux Security Module hooks we added for taint propagation.

## 人工审核

当 Sentinel 的决定结果为**询问**用户时，Sentinel 会创建一条待批准项，同时暂停执行流程。Sentinel 会直接将该请求发送到 Muse 客户端，描述待批准的具体操作。用户会直接在客户端用户界面内（而非在与 Muse 的对话中）看到对话框，并且用户的回答会直接传回 Sentinel，Sentinel 会根据用户的决定采取操作。Sentinel 随后会更新其权威批准状态，并允许操作继续或视情况拒绝操作。

通过人工干预系统授予的权限是严格的功能，而非对话建议。这些权限与特定的连接器/目标位置和使用案例相关联。Muse 支持获取一次性、会话范围、任务范围、有时限或永久权限。Sentinel 决定为用户提供哪些权限类型供其选择，并确保后续调用与授予的范围完全一致。

重点不是向用户询问一切。只读、之前允许的或可证明低风险的操作可以继续进行，不会受到干扰。目标是在需要同意时制造阻碍，同时让日常操作自由流畅。随着我们获得更多真实用户的使用经验，我们期望逐步调整这种平衡。

## 最小权限

我们应用最小权限原则的一种做法是，绝不向模型展示 API 密钥。这个模型不需要看到 API 密钥，因此它不会看到，也就是说这些密钥不会意外地通过一些其他途径泄露。Muse 会尽可能应用这一原则，例如：

许多服务支持读写操作。用户往往更愿意向其智能体授予数据读取权限（例如，“读取我的日历，为我标记冲突”），而在授予写入权限（例如，“为我安排新会议”）之前，会倾向于花时间了解系统的实际运行情况。在基础服务支持的情况下，Muse 会分离读取和写入权限。Muse 还提供精细的控制选项，让用户能控制智能体可代表其执行的具体操作，而不仅限于通常作为 OAuth 范围公开的粗略分组（例如，如果你在 Gmail 端向 Muse 授予 Gmail 读取权限 OAuth 范围，你可以移除通常随附的 Gmail 设置访问权限）。系统在连接器、流程、凭证和请求层级添加了更精细的控制选项。

很多和 Muse 同类的智能体的标准做法是为第三方服务设置基于 CLI 的连接器，且这些连接器与运行框架在相同的环境中运行。这么做的一个风险是，智能体可能会被诱导通过提示注入更改工具代码，从而利用这些 CLI 有权访问的服务凭证执行恶意操作。Muse 通过以下方式提高了保护程度：在运行时单元外运行内置连接器的逻辑，并利用`privsep`设置范围严格受限的凭证访问权限。

内置连接器有在运行时单元内运行的 CLI (命令行界面），仅负责解析参数、打开调用方已有访问权限的任何文件，并通过 Unix 套接字传递类型化参数和文件描述符。随后由经 systemd 沙箱隔离的工作进程执行该工具的业务逻辑。

每个工作节点都有其`cgroup`，并且拥有明确的凭证白名单。某个日历工作节点不能仅通过更改请求参数来向 authd 索要邮件凭证。

* Privsep decides where credential capable code executes
* `已验证身份`可决定已验证的调用方可以接收哪些凭证材料
* Sentinel 决定所请求的操作是否可执行

浏览器采用相似的设计模式。CDP 访问权限位于运行时单元外的代理程序中，浏览器智能体获得的是范围更窄且受到控制的接口。

For built-in connectors, we also thought carefully about how to give Muse safer access given how deeply these services fit into your life. Think about your primary email inbox: You probably receive a lot of one-time token passcodes there. And your email account can likely be used to reset your passwords across most other accounts you use on the web by clicking on “forgot password” links. Connecting your email to Muse should not allow the agent or someone else coercing the agent to represent you across other sites. So Muse’s email connector filters out one-time tokens, password reset links, and login magic links via both deterministic filters and a classifier model.

## 深度防御

Like any AI system, Muse will sometimes make mistakes. It also needs to act in adversarial environments. We apply the concept of defense in depth to limit the impact of problems at any one layer of the stack. The approach we’ve taken to reduce the risk of harm via prompt injection is a good example.

Simon Willison coined the term “the lethal trifecta” to describe the pre-conditions for prompt injection back in June 2025, and this problem has been an obsession for us.

> 三位一体的致命功能包括：
>
> * 访问你的私密数据 — 这是工具最常见的目的之一！
> * 接触不受信任的内容 — 任何让你的大语言模型 (LLM) 可以获取由恶意攻击者控制的文字（或图片）的机制。
> * 外部通信功能可被用来窃取你的数据（我通常把这称为“数据外泄”）。
>
> 如果你的智能体同时具备这三个特点，攻击者就能轻松诱骗它访问你的私密数据，并把数据发送给攻击者。
>
> – [Simon Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)

我们采取深度防御方法防止提示注入带来伤害：

* 模型级训练 — 我们的模型经过训练，能够识别并抵御提示注入攻击。我们开发了一套严格的评估工具，可追踪模型级别上此指标随时间变化的表现。Muse Spark 1.3 在这方面的能力接近最先进。
* Harness level protections — When data enters the model’s context from any external source, it’s labeled as untrusted input. This, together with the model capability to follow developer instructions more strongly, means that the core capability of the model to understand which instructions to follow and which to ignore is amplified in the presence of potentially harmful data.
* An ensemble of multiple prompt injection detection classifiers which have been trained to detect prompt injection attempts found in real-life data sets, as well as our own scaled agentic red-teaming run on all external data entering model context via files and tool calls. These run in parallel with each other and enable firm action to be taken when attempts to manipulate agent action are found. By training this system independently from the model, we can achieve a significantly higher accuracy for the system overall.
* 对上述将数据移出虚拟机的操作进行的人工审核

Beneath the agent, we have defense in depth too: deterministic boundaries apply even if Muse is persuaded to behave badly. The runtime cell limits system access, privsep restricts which code can see which credentials, authd applies ACLs, and Sentinel evaluates every action and all network egress.

## 浏览器

Muse has a real up-to-date Chromium based browser running behind a virtualization layer. Users can see what Muse is doing in the browser and take over at any time. Prompt injection/steering of the model via data it observes on the web whether in text or images is another important attack vector where we apply additional protections above and beyond those mentioned above.

* 用户最常想要的其中一项功能就是在浏览器中登录网站。与 Muse 处理 API 口令的方式相似，但使用不同的自定义用户界面，更好地与密码管理工具集成，我们在客户端提供自定义用户界面来捕获你的账号和密码，将其直接发送到`authd`，并存储在 Muse VM 运行时单元外的安全凭证存储空间中。你输入的内容会直接进入安全存储，不对你的主要代理可见，但在需要时会注入浏览器窗口。
* Muse Spark 1.3 模型尤其擅长利用网页浏览器实现用户目标。Muse 使用特殊的浏览器子代理来完成每项任务，例如读取页面、遍历网站、填写表单等。此子代理有关于内容哪些部分可能具有对抗性的类似特定于网络的指示。
* 浏览器由管理 Chrome 开发者工具协议连接的独立代理程序管理。驱动浏览器的子智能体会看到页面的无障碍树快照，而非原始 DOM。（这也意味着它无法从凭证存储库读取输入的凭证，也无法手动回溯读取 DOM。）它无法在页面上下文内运行 javascript，没有脚本执行指令，无法在浏览器进程中执行代码，且 Chrome 开发者工具处于禁用状态。当用户接管浏览器时，或在安全凭证存储组件填写表单时，智能体将暂停，完全无法执行任何操作。
* 此外，我们还实施了一系列分类技术，在 Muse 与浏览器协同工作时额外增加一层独立的安全保护。根据检测到的威胁，这些分类技术会屏蔽操作或提示用户查看即将发生的情况。这些分类技术会查找：
  + 通过浏览器传输与当前任务无关的个人数据。
  + 网页 DOM 中存在提示注入尝试。
  + 存在通过网页上的图片/影音内容尝试注入提示的行为。
  + 存在通过浏览器下载文件来尝试注入提示的行为。
  + 试图提交高风险表单。
* 最后，Meta 拥有现成的系统，可检测并拦截用户可能通过我们旗下应用中的帖子或广告跳转到的恶意网站。我们可以在用户的虚拟机中匹配该清单，从而阻止浏览器导航至已知有害的网站。

### 购买量

Using Muse to buy stuff is one of the most popular browser use cases. Since mistakes here can cost users real money, we treat it especially carefully. If you shop on a website where your payment credentials are already on file, we’ve built detection that you’re on a checkout page into the browser and prompt for a human in the loop approval with the exact details of the purchase every time. For sites where you haven’t shopped before, Muse contains a wallet where payment credentials can be stored compliantly. At launch, we’ve partnered with Stripe Link, and Shop Pay is coming soon. When making a payment, a single-use card number is issued, and that’s what gets passed through to the merchant’s website, rather than your regular credit card. We present a human in the loop approval for every one of these events. The credential is tied to that particular merchant, a particular dollar amount, and only valid for a limited period of time. This way, even if it were stolen via prompt injection or some other attack, it would not be particularly useful to the attacker.

## Bug Bounties

We gain confidence in the system by continuous agentic red teaming, which has also helped us assemble a very difficult set of evals we can use for offline assessment of our protections. In addition, we’ve worked with external security researchers via a bug bounty program throughout the year. Today, we’re opening this [bug bounty program](https://bugbounty.meta.com) to anyone who responsibly discloses issues. The program awards up to $300,000 for valid reports, based on demonstrated impact, including successful prompt injection attempts.

## 即将推出：Muse 保密虚拟机

我们打造 Muse 的目标是默认将其设为谨慎管理你的个人信息，并在日常体验中提供透明度和控制选项。目前的 Muse 架构会将每位用户的数据相互隔离并保持安全。它通过操作政策限制 Meta 员工访问你的数据，但在支持、保护或运行服务所必需时，Meta 仍可访问数据。

我们认为，用户还应能为个人智能体选择完全私密模式，在这种模式下，甚至 Meta 或其他任何服务提供商都无法查看用户信息或授予信息访问权限。

因此，我们大力投资开发 Muse 保密虚拟机，并计划今年晚些时候推出这项功能。Muse 保密虚拟机旨在通过加密和可验证方式防止 Meta 访问你的虚拟机中的数据。我们已经与一小群可信测试人员使用这个系统，并且已经开始向外部审计师提供这个系统的设计和源代码。我们正在征集审计师的反馈意见，一旦发布，将对系统进行持续审计，任何人都可以查看和检查。专家将能够确认 Meta 无法访问保密虚拟机环境中的数据。我们也欢迎安全和隐私专家联系我们，以便提前访问这款产品的这一版本。他们的参与和监督将使这款产品更强大。

## 我们的数据相关政策

我们知道，将你最敏感的数据连接到 Muse 是一项表达信任的操作。我们在设计 Muse 时考虑到了这一点。你放入虚拟机的所有文件以及 Muse 代表你生成或使用的所有内容都存储在虚拟机中。你可以自由检查、编辑和下载这些文件，包括 Muse 关于你的记忆。这包括你所连接任何第三方服务的凭证和身份验证令牌 — 它们存储在你虚拟机的独立隔离容器中，而不是其他 Meta 服务中。你的虚拟机数据会持续备份，以便你在出现问题时恢复数据。

Muse 不会与 Meta 广告系统分享你的对话或虚拟机中的数据。也就是说，在一些合法的情况下，你使用 Muse 的方式会影响你看到的广告。Muse 浏览互联网时，会显示为你的动态。因此，如果你让 Muse 在服装设计师的网站购买衬衫，该设计师可能会利用你的访问记录，在 Instagram 上向你展示广告。同样地，如果 Muse 为你预订餐厅，或帮助你在 Facebook Marketplace 上寻找优质商品，这也可能会间接影响你看到的广告。

推理数据、你和 Muse 之间的来回对话、工具调用以及由此产生的子智能体交接（即“轨迹”）都是非常有用的数据，可用于训练大语言模型核心的新检查点。为保护用户隐私，这些轨迹在用于训练前会被清理，以便移除关键的个人身份识别信息。我们认为这是一个很好的默认设置：每位 Muse 用户都能获得更好的个人智能体，因为我们所有人都在使用这一产品，帮助模型理解人类生活的复杂性。如果你完全不希望自己的数据用于模型训练，可以在 Muse 设置中通过简单的开关来选择退出。

## 结论

Muse isn’t immune to attack. Prompt injection remains an open problem in the industry — and Muse will sometimes make mistakes. We’ve designed the system to bound the impact when things go wrong and help the user stay in control without being overwhelmed.

有两件事对我们帮助最大。如果你是安全研究人员，或是喜欢尝试挖掘漏洞，Bug Bounty 计划今日开启。针对成功的提示注入攻击，我们会支付赏金 — 我们并非认为这类漏洞无法被发现，而是这项安全最佳实践能帮助我们以最快的速度优化 Muse 在真实世界的表现。如果你是隐私领域专家，愿意帮助我们改进 Muse 保密虚拟机，欢迎联系我们。我们希望在面向市场推出这一产品的过程中，与少数专家密切合作，由他们为我们的工作开展咨询和评审流程。

1. Hatch 是我们在代码库中为 Muse 设置的内部名称。[↩](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse#hatch-name-footnote-reference)
