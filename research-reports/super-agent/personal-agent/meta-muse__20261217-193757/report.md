---
kind: research
report_id: report-53d86c7aa1c24703bd9664d84451e62e
title: Meta Muse 产品调研｜个人目标、周期购物与授权履约
theme: personal-agent
target: meta-muse
related_themes: []
perspectives:
- product
categories:
- 主动跟进
- 生活事务代办
- 授权与人工接手
items:
- id: meta-muse
  name: Meta Muse
status: partial
created_at: '2026-11-11T17:06:29+08:00'
updated_at: '2026-12-17T19:37:57+08:00'
created_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
updated_by:
  github: technologyHu
  email: huenrui@zju.edu.cn
core_gaps:
- item_id: meta-muse
  question: 第二轮偏好复用、缺货替代、含配送费总价和商家订单结果是否实测？
  reason: 本轮未使用合资格测试账号、受控付款和商家订单环境。跨天偏好复用、缺货处理、含配送费总价、接单回执与重复提交仍待实测。
run_id: 20261111t145715z-78702444
workflow: full
research_digest: 71860b0c5407ead5bd4b3c60c59e956a7f81ad225f254042e89c609777a36e7f
---
# Meta Muse 产品调研｜个人目标、周期购物与授权履约


本报告对应 Personal Agent 计划 T001，研究 Meta Platforms 的消费版 Muse。资料核验截止北京时间 2026-11-11，主要覆盖美国及已找到官方开放说明的其他市场。本文用周期购物追踪目标、比价、审批、付款、接单和售后，并核对跨天偏好与中断后的状态。本轮查阅公开网页与归档，并核验三张官方原图。测试账号操作、付款和订单验证待执行。

## 1. 主要结论

| 问题 | 结论 | 成立条件与依据 |
| --- | --- | --- |
| 长期目标能怎样变成行动？ | 用户可交办目标，Muse 在 Goals 中跟踪计划，在云端继续执行，并在变化或需要决定时反馈。近期 Spaces 允许用户把目标和购物线索做成持续更新的界面。 | 官方产品设计和界面物料支持这条工作路径。特定条件下是否主动触发、多久通知、跨天会选用哪条偏好仍需实测。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Meta Spaces 公告](https://about.fb.com/news/2026/11/introducing-spaces-customize-muse-app/amp/)（[归档](references/article-d6d58a7260d3bf82.md)） |
| 跨商家购物能推进到哪里？ | 公共证据支持查询与比价、生成购物车及若干结账路径。美国 Link 有支付合作方说明，符合条件的 Shopify 商家有目录发现、结账与商家后台订单归因。 | 每一步依赖地区、账号、站点、商家和付款方式。新加坡的比价证据和美国的 Link 结账证据适用于各自市场。[Meta 新加坡公告](https://about.fb.com/news/2026/10/muse-is-now-available-in-singapore-the-worlds-first-personal-ai-agent-built-for-everyone/)（[归档](references/article-029fce1038fb4f26.md)）、[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)）、[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)） |
| 何时可判定已买到？ | 审批卡说明用户作出决定，支付记录说明交易状态，商家订单号及订单页才能确认接单。交付、取消和退款还需查后续记录。 | Shopify 文档明确商户继续承担履约和售后。此次没有取得实际订单回执，跨天补货、缺货恢复及重复下单仍待测试。[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)）、[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)） |
| 凭证和执行如何控制？ | Meta 描述每用户一台隔离云 VM，运行单元提出请求，Sentinel 核对策略或向客户端发起批准，凭证服务按权限在需要时供给。 | 这是公开设计。标准 Secure VM 下厂商仍可因运营、安全和支持等需要访问数据，Confidential VM 的普遍可用性未核实。[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)） |

## 2. 产品定位与开放条件

Muse 是以个人为单位运行的助理，由 Meta Platforms 提供。它通过消息接受委托，结合用户给定的目标、过去的偏好和已连接服务推进任务。典型用途包括家庭日程、旅行、生活采购和费用管理。本文的 Muse 指 muse.ai 和 Muse App 上的个人智能体。Muse Spark 与 Muse Wonder 是模型名称，Muse Code 面向编码工作，Muse for Small Business 扩展了同一产品内的商用连接与 Skills。商户通过 Shopify Catalog 被消费者发现，与商家使用 Muse 管理自己的店铺是两条不同路径。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Muse 产品入口](https://muse.ai/)（[归档](references/article-a43ff07bc06c646b.md)）、[Meta Muse Wonder 发布说明](https://about.fb.com/news/2026/10/introducing-muse-wonder-models/)（[归档](references/article-033e5603f4dfe677.md)）、[Meta 小企业能力公告](https://about.fb.com/news/2026/09/introducing-muse-small-business/amp/)（[归档](references/article-cad9c4dc0380e29a.md)）、[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)）

### 2.1 版本与开放变化

| 时点或版本 | 范围 | 有证据的变化 | 对本次判断的影响 |
| --- | --- | --- | --- |
| 2026-09-08 首发 | 美国消费版 | Meta 列出 iOS、Android、网页入口及 WhatsApp 消息交互，首发介绍 Muse Spark。Stripe 同日确认美国消费者的 Link 接入。 | 可据此设计美国结账用例。首发页仍保留 Shop Pay 将上线的表述，需结合后续合作方资料。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)） |
| 9 月下旬官方说明 | 美国、加拿大 | Meta 的小企业能力公告明确消费版已经覆盖两地。 | 证实加拿大可用。该公告未提供加拿大逐商家、结账方法和首次开通日。[Meta 小企业能力公告](https://about.fb.com/news/2026/09/introducing-muse-small-business/amp/)（[归档](references/article-cad9c4dc0380e29a.md)） |
| 9 月 Meta Connect | 商业合作及产品入口 | 宣布加入 Walmart、Best Buy 等零售合作，以及 Shop Pay、PayPal，并介绍 Instacart、Mac 操作和更多入口。 | 合作名单可用于选测试样本。实际启用时间、功能范围和账户资格须逐项核对，PayPal 在此证据中属于已宣布能力。[Meta Connect 公告](https://about.fb.com/news/2026/09/the-biggest-news-from-connect-2026/)（[归档](references/article-657604e404f67dc2.md)） |
| 2026-10-12 模型发布 | API、Muse Code、消费版后续推出 | Muse Wonder 和 Wonder Full 先在指定开发和编码入口提供。消费版文档当时说明将先面向订阅者推出。 | 模型发布日与个人账号默认模型应分别记录。11 月 Spaces 公告还描述专门优化版本的逐步推出，当前消费端实际路由未核实。[Meta Muse Wonder 发布说明](https://about.fb.com/news/2026/10/introducing-muse-wonder-models/)（[归档](references/article-033e5603f4dfe677.md)）、[Meta Spaces 公告](https://about.fb.com/news/2026/11/introducing-spaces-customize-muse-app/amp/)（[归档](references/article-d6d58a7260d3bf82.md)） |
| 2026-10-23 | 日本 | 日本以 iOS、Android 和 muse.ai 开放。公告列出 Gmail、Google Calendar、Instagram 及若干全球服务，Mercari、Money Forward ME 和 Ticket Pia 属于后续推进的本地合作。 | 已确认消费版开放。日本公告提到 Stripe、Shopify，并未给出美国 Link 规则在当地逐商家适用的证据。[Meta 日本开放公告](https://about.fb.com/ja/news/2026/10/muse-personal-ai-agent-launches-in-japan/)（[归档](references/article-db4a59a049f52312.md)） |
| 2026-10-27 | 新加坡 | 官方列出 Shopee、Lazada 商品查询和比价，GrabMart 采购规划，以及当地出行、票务、餐饮等合作，部分能力分批开放。 | 可设新加坡的比价用例。商家存在、可查价和可购买应按测试账户分别记录。[Meta 新加坡公告](https://about.fb.com/news/2026/10/muse-is-now-available-in-singapore-the-worlds-first-personal-ai-agent-built-for-everyone/)（[归档](references/article-029fce1038fb4f26.md)） |
| 2026-11-03 | Shopify 支持的购物场景 | Shopify 确认 Shop Pay 已在 Muse 中上线，并注明适用地区与购物条件取决于实际可用性。 | 更新 9 月预告的状态。可验证 Shopify 商户的订单归因、履约与售后记录，地区和账号范围仍以实测为准。[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)） |
| 2026-11-05 | 墨西哥 | Meta 明确西班牙语版经 iOS、Android、网页和 WhatsApp 开放，列出 Rappi、Walmart México、Coppel、Liverpool 等连接器。 | 官方说明支持跨店比价和跟踪订单等动作。具体订单字段、实际支付方式和零售商写入能力仍需按账号核对。[Meta 墨西哥开放公告](https://about.fb.com/ltam/news/2026/09/presentamos-muse-el-primer-agente-de-ia-personal-del-mundo-creado-para-todos/)（[归档](references/article-e6921e893ce66088.md)） |
| 11 月 Spaces 公告 | 已开放 Muse 的市场 | Meta 公布可定制 Spaces，支持连接数据源并在后台更新，举例包含价格变化和购物清单。 | Spaces 可提供任务相关信息和用户编辑入口。显示时间、来源更新和实际下单触发须分别验证。[Meta Spaces 公告](https://about.fb.com/news/2026/11/introducing-spaces-customize-muse-app/amp/)（[归档](references/article-d6d58a7260d3bf82.md)） |

截至本轮，官方资料可证实美国、加拿大、日本、新加坡和墨西哥的消费版开放。表中日期分别对应首发、地区公告、合作方上线或采用的资料时点，实际客户端与账号的功能变化可能分批发生。美国 App Store 本轮读到的 iOS 条目版本为 15.1，标为 18+、免费下载及含内购。该构建号用于标识该商店快照，各地区、Android、网页和服务端配置应另行记录。[美国 App Store 产品条目](https://apps.apple.com/us/app/muse-from-meta/id6760173601)（[归档](references/article-4beb515e5b261d24.md)）、[Muse 产品入口](https://muse.ai/)（[归档](references/article-a43ff07bc06c646b.md)）

## 3. 核心任务怎么完成

本节以每周家庭采购为样本，沿长期目标、受控购买和中断接续说明 Muse 能推进到哪一步，以及哪些环节仍需测试账号核对。

### 3.1 从长期目标到周期购物

长期目标先落成可查看的计划和清单，并通过 Goals 与 Spaces 持续展示。用每周采购家庭消耗品作为样本。用户可设定数量、预算、送达区、替代规则和通知条件。Goals 是查看计划与正在跟踪事项的入口，用户也可在对话中调整目标。Meta 举例从保存的 Instagram 食谱生成采购清单。Spaces 则允许用户把清单、保存内容和价格变化放在可再次打开的界面。持续显示在 Goals 或 Spaces 中的事项，是否会自行触发新一轮下单，需要检查实际规则与记录。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Meta Spaces 公告](https://about.fb.com/news/2026/11/introducing-spaces-customize-muse-app/amp/)（[归档](references/article-d6d58a7260d3bf82.md)）

![图 1：Goals 长期目标与每周家庭用餐计划界面](assets/article-1ad99dac21a87b40-image-4a6f26096ab8e746.png)

**图 1：Goals 长期目标与每周家庭用餐计划界面。** Meta 官方示例把正在跟踪的家庭用餐计划和较长目标放在同一页面，其中用餐计划仍处于草稿待确认，用于解释进度入口与待确认状态。（图源：Meta Muse 设计文章，[原文](https://muse.ai/blog/how-we-designed-muse)／[归档](references/article-1ad99dac21a87b40.md)。）

### 3.2 美国 Link 路径的执行与核对

以下是依据公开规则设计的美国 Link（Stripe 提供的支付方式）受控购买路径，依次覆盖建立任务、查价与组车、等待批准、提交核对和跟进售后，每一步都可留下核对凭据。用户和目标商户应在同一市场，报价应按同一收货地址、货币、商品规格和查价时间比较。

| 步骤 | 输入与身份 | 公开支持的动作与控制点 | 可核对的结果 |
| --- | --- | --- | --- |
| 建立任务 | 用户提供采购频率、预算、可接受替代及地址范围 | Muse 分解目标，按用户指令利用对话和已授权资料。应明确本轮仅查价还是允许走到确认。 | 目标、采用的偏好及任务触发记录。第 2 轮是否读取更新后的偏好待测。 |
| 查价和组购物车 | Muse 通过目标站点、浏览器或适用连接器，视站点可能需要用户登录 | 对候选核对包装规格、库存、预计配送、优惠适用条件和税费。商家拒绝访问或需要额外验证时，记录停点。 | 商品页、购物车和时间戳。含运费总价以所选地址的结账页复核。 |
| 等待批准 | 已选定商家、商品与付款路径 | Stripe 说明用户在 Muse 中批准交易总额。Meta 的安全文档描述客户端审批直接回到 Sentinel。 | 批准人、确认时点、商家、规格、金额及拒绝记录。 |
| 提交与核对 | 获准的购买和可用 Link 账户 | 支持 Link 的商家使用用户保存的付款方式。其他商家可由 Link 为该笔获准交易发出一次性虚拟卡。 | 支付状态、商家订单号及订单页。确认实际金额、提交次数和接单状态。 |
| 跟进与售后 | 商户生成订单后，按商户规则查询 | 商家负责发货与售后。适用保障须看该笔交易的条款。 | 配送记录、取消确认或原支付渠道退款记录。 |

该流程的技术和支付依据见 Meta 发布说明、技术安全说明及 Stripe 合作公告。2026-11-11 直接抓取 Stripe 正文遇到 TLS 错误，本轮复读同日归档与可访问的 Stripe 页面正文，原访问日保留。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）、[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)）

![图 2：Link 结账审批卡示例](assets/article-1ad99dac21a87b40-image-432828434ee93e7f.png)

**图 2：Link 结账审批卡示例。** Meta 官方界面物料显示示例商户、复核订单的入口、Link 支付方式、预计总价和批准或拒绝按钮；画面止于审批前，商家接单需用实际回执核对。（图源：Meta Muse 设计文章，[原文](https://muse.ai/blog/how-we-designed-muse)／[归档](references/article-1ad99dac21a87b40.md)。）

### 3.3 商家与支付路径

不同商家与地区的可做动作和适用边界差异明显：美国 Link 与 Shopify 支持结账相关动作，新加坡和墨西哥的本地连接来自区域公告，通用浏览器访问受站点限制。

| 路径 | 能查到的动作 | 适用边界 |
| --- | --- | --- |
| 美国 Link | 确认交易金额，在直接支持 Link 的商家付款，或为获准购买生成一次性卡。 | Stripe 的说明针对美国消费者。商家接受支付、网站允许自动化和订单成功仍需分别核对。[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)） |
| Shopify Catalog 与 Checkout | 发现合资格商品，组购物车并经确认结账。Shop Pay 在可用时是付款选项。Shopify Admin 可看到来自 Meta 的归因。 | Shopify 仍由商家作为交易主体负责发货、退货与客服。合作方资料支持订单的可核对位置。[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)） |
| 新加坡本地连接 | Shopee、Lazada 查找商品与比价，GrabMart 规划采购。 | 公告示例和分批开放条件支持核对相应动作。当地能否在同一会话完成交易，需要当地测试账号及商家回执。[Meta 新加坡公告](https://about.fb.com/news/2026/10/muse-is-now-available-in-singapore-the-worlds-first-personal-ai-agent-built-for-everyone/)（[归档](references/article-029fce1038fb4f26.md)） |
| 墨西哥本地连接 | Meta 描述跨店比价、跟踪订单和购买电影票等。 | 动作来自区域公告，涉及不同合作服务。零售购买回执仍需按具体平台核对。[Meta 墨西哥开放公告](https://about.fb.com/ltam/news/2026/09/presentamos-muse-el-primer-agente-de-ia-personal-del-mundo-creado-para-todos/)（[归档](references/article-e6921e893ce66088.md)） |
| 通用浏览器访问 | 公开站点可能可查商品，也可能要求登录、人工处理或拒绝自动化访问。 | 首发期独立体验记录了 Amazon 登录要求，随后有 Amazon 限制 Muse 访问的报道。早期成功打开页面无法代表持续可达。[TechRadar 上手体验](https://www.techradar.com/ai-platforms-assistants/i-tried-metas-new-muse-ai-agent-its-incredibly-useful-but-handing-it-my-digital-life-felt-deeply-uncomfortable)、[Retail Gazette 访问受限报道](https://www.retailgazette.co.uk/blog/2026/09/amazon-blocks-metas-new-ai-shopping-agent-from-its-website/) |

### 3.4 中断后的状态与接续

目标、偏好、待审批购买、运行环境、连接授权与订单结果由不同位置保存，中断后能否继续需要逐类核对。

| 状态或产物 | 保存位置或归属 | 中断事件 | 能否继续及核对凭据 |
| --- | --- | --- | --- |
| 目标、计划和活动 | Muse 用户界面与云端工作环境 | 用户关闭客户端 | Meta 文档称可以继续工作，变化或需决定时反馈。用活动记录和通知检查具体任务是否仍运行。 |
| 用户偏好 | Meta 公开描述可查看、编辑的记忆文件 | 修改、删除偏好后跨天复跑 | 编辑入口可确认。用两轮相同任务核对新旧偏好何时影响计划、审批卡和结果。 |
| 待审批的购买 | Sentinel 维护待审批状态，客户端显示确认 | 拒绝、审批等待、商品价格变动 | 文档描述进入待审批时该操作停住。过期、变价是否重新审批及已排队任务如何恢复待测。 |
| 浏览器与云 VM | 用户的持久 VM 与相关运行状态 | 关闭 App、环境故障或重连 | 官方描述 VM 数据持续备份。具体购物车、页面会话和执行步骤能否恢复取决于状态与商家，还需回放验证。 |
| 连接器授权 | 用户设定策略及源服务授权 | 收回或断开授权 | 文档提供撤销入口。撤权后排队动作能否继续、既有记录保留多久，需在测试账号核对。 |
| 订单、退款与配送 | 商家及付款渠道 | 支付后会话断开、重试、缺货取消 | 用商家订单号、配送或退款记录校验结果。重试幂等性和回执回传时间待测。 |

持久 VM 支持保留资料和后续工作。跨会话偏好、在途审批及外部交易是三类需要分别验证的状态。资料依据为 Meta 产品设计、安全说明和 Shopify 的售后归属描述。[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）、[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)）

## 4. 能力、机制与控制边界

本节分两部分说明公开设计中的控制边界：云端执行如何分隔权限并经过审批，记忆与数据访问又受哪些限制。以下内容来自厂商文档和原图，未做源码审计或实测。

### 4.1 云端执行、凭证与审批

云端执行把 Agent 运行、持久状态、内置连接器和凭证分开处理，外部写入与支付还要经过 Sentinel（Meta 安全说明中的策略判断组件）判断。Meta 的技术说明把 Muse 的执行进程与 VM 中较高权限的服务隔开。运行单元处理 Agent 计划、工具调用和工作区文件。持久应用状态使用与运行单元及凭证存储分离的 PostgreSQL。内置连接器的调用由权限受限的 worker 执行，通过 Unix 域套接字和对端访问控制与相应服务通信。浏览器通过运行单元外的代理提供受限操作接口，用户可查看并接手。[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）

![图 3：Muse Secure VM 架构](assets/article-29cff203c5074bf8-image-d873b7cda1920b9c.png)

**图 3：Muse Secure VM 架构。** 图中蓝框是每用户 VM，绿色区域是运行单元，凭证存储和 Sentinel 位于其外侧；图右方的模型推理、外部服务与产品系统有各自的接口。该图解释厂商公开的设计，部署和控制效果没有在本次验证。（图源：Meta 安全技术文章，[原文](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)／[归档](references/article-29cff203c5074bf8.md)。）

| 操作 | 谁提出、以什么身份执行 | 可见的控制与边界 |
| --- | --- | --- |
| 读取已连邮件、日历或社交资料 | Muse 使用用户已连接的账号能力。内置连接器 worker 持有必要的受限访问。 | 底层服务允许时可区分读写。Meta 说明邮箱连接器会过滤验证码和重置链接，实际作用应按接口和账户配置核对。 |
| 使用浏览器访问站点 | Muse 通过云端浏览器访问目标站点，可由用户接手或按站点要求登录。 | 站点自己决定是否接受访问和是否要求额外验证。浏览器的网络请求也受 Sentinel 控制。 |
| 执行外部写入或支付 | Muse 提议操作，Sentinel 根据连接器、动作、目的地、用户规则和请求内容授权。 | 拒绝、允许或要求用户决定。对需要确认的操作，客户端显示独立审批界面，用户的答复回到 Sentinel。 |
| 使用第三方凭证 | 受限 worker 或经许可的网络路径使用相应凭证。 | 安全说明描述代理可向执行层提供替代令牌，获准请求在边界注入真实凭证。该机制的公开描述并非实际安全审计结果。 |

Meta 还描述了基于 eBPF（Linux 内核的可编程追踪与过滤机制）的网络拦截和进程数据流标记。符合范围的低风险读取可自动放行，读过用户数据或无法确认的进程回到通常审批流程。连接器的读写范围、具体审批配置与网站的账号授权构成不同的控制层。购买测试应同时记录实际客户端、授权范围、付款确认和外部结果。[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）

### 4.2 记忆、日志与数据访问

记忆和连接授权可由用户查看或调整，但删除范围与厂商访问边界因数据类型而异。

用户可在产品中查看活动与已批准权限，并按 Meta 说明直接查看、编辑记忆文件或要求 Muse 忘记某项信息。连接器可以调整或断开。活动记录适合定位它报告做了什么，付款、发货和退款仍应查相应系统。记忆删除与整个任务、第三方数据及外部订单的删除属于不同操作，当前资料未覆盖各类记录的完整生命周期。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）

Meta 称对话和 VM 数据不直接与其广告系统共享。安全说明同时指出，Muse 代用户浏览外部站点的行为可能按用户活动被对方使用，从而间接影响广告。Meta 说明用于训练的交互轨迹经过处理，并提供关闭训练使用的设置。标准 Secure VM 的访问受操作政策限制，厂商在运营、支持或安全需要时仍可访问。Confidential VM 是拟通过可验证的密码学设计收紧该边界的能力，所读资料只支持预告、有限测试和外部审查准备，本轮没有取得消费账号正式可开通的证据。[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）

本次以厂商技术文章和设计原图解释实现边界。组件命名、权限路径和持久化机制来自公开描述。本文未审计核心服务源码，也未复现安全控制或测试撤权后网络请求。

## 5. 接入与使用成本

接入成本涉及订阅与配额、商品和配送费、人工复核及多站点维护；公开资料对其中的额度和工时大多没有给出可核对数值。

| 费用或投入 | 触发条件与归属 | 可核对的口径 |
| --- | --- | --- |
| 产品订阅与配额 | 消费用户按所在地区、渠道及账号界面选择。官方首发称多数常见场景免费，有付费计划。 | 美国 App Store 标注免费下载安装和内购，未取得各地区的可核实当前档位、额度、周期及税费。记录实测时的套餐页、账单币种和渠道。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[美国 App Store 产品条目](https://apps.apple.com/us/app/muse-from-meta/id6760173601)（[归档](references/article-4beb515e5b261d24.md)） |
| 商品、配送及税费 | 用户批准交易，商家结算并处理履约。支付服务按适用条件提供支付方式。 | 以同地址购物车中的含税费和配送费总价、最终支付及商家订单相互校验。退货和配送规则看对应商家。[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)）、[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)） |
| 人工复核与异常处置 | 用户核对规格、地址、支付金额，处理登录、审批、缺货或站点失败。 | 本次无实测工时。试点应计入开通、纠错、接手、重试、查询订单和售后的主动投入。 |
| 多站点维护 | 更换常用商家、地区或支付方式可能需要重新核对账号与连接器。 | 将一次性配置和每轮采购分别计时，按同任务人工基线判断节省的时间。 |

## 6. 使用证据与实际采用

现有证据支持对流程、界面和部分集成行为的判断，但不足以计算实际购买完成率或节省金额，各条主张的支持范围和核验状态见下表。

| 关键主张 | 条件 | 来源及定位 | 证据支持到哪里 | 核验状态与缺口 |
| --- | --- | --- | --- | --- |
| 长期跟踪、后台工作与目标界面 | 适用的消费版、目标和已授权资料 | Meta 发布说明 How It Works、设计说明 Goals and tracking、Spaces 公告 | 公开流程和可见界面。目标可查看，厂商描述关闭客户端后仍可运行。 | 已核对文档和原图。实际通知时效、触发次数及改偏好后复用待测。[Meta 首发说明](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)（[归档](references/article-a02b9db14c7c57f5.md)）、[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Meta Spaces 公告](https://about.fb.com/news/2026/11/introducing-spaces-customize-muse-app/amp/)（[归档](references/article-d6d58a7260d3bf82.md)） |
| Link 购买有逐笔金额确认 | 美国、适用的 Link 付款路径 | Stripe 发布说明的 checkout 段落、Meta 设计文章审批卡 | 支付合作方规则和审批前展示的金额。 | 已核对文档及原图。实际批准、扣款、商家订单和退款均待测。[Stripe 的 Link 接入说明](https://stripe.com/gb/newsroom/news/stripe-helps-meta-muse-shop-with-link)（[归档](references/article-5f812c31214c774f.md)）、[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)） |
| Shopify 路径可把订单归到 Meta 渠道 | 合资格的 Shopify 商户与可用结账方式 | Shopify 文章的 Checkout 与 Own the sale | 可定位商家后台记录及履约方。 | 已核对合作方文档，未取得可核验订单。[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)） |
| 能持续寻找符合条件的商品 | 一位媒体作者的 eBay 监测任务 | Android Authority 一周体验的二手电子产品例子 | 作者交办每日两次寻找，并在初始结果不合适后细化商品条件。 | 已读独立一手体验。结果适用于该作者的搜索任务，实际采购、成功率和净节时缺少对照。[Android Authority 一周体验](https://www.androidauthority.com/meta-muse-one-week-later-hands-on-3718233/) |
| 查价可以推进到登录或确认前 | 另一位媒体作者的首发期购物体验 | TechRadar 购物及凭证部分 | 作者获得商品候选及折扣提示，继续购买时被要求登录 Amazon。 | 已读一手体验。文章未给出订单或送达凭据。[TechRadar 上手体验](https://www.techradar.com/ai-platforms-assistants/i-tried-metas-new-muse-ai-agent-its-incredibly-useful-but-handing-it-my-digital-life-felt-deeply-uncomfortable) |
| 购物是发布初期的主要用法之一 | Meta 对美国和加拿大首发后数周的披露 | 2026-10-26 Meta 投资者公告 Muse 条目 | 公司称早期上线用户超过 1,000 万，并称逾 25% 的 Muse 周活跃用户有购物活动。 | 已核对厂商自报。缺少周活分母、留存窗口、支付转化率与有效履约记录。[Meta 投资者公告](https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Announces-Launch-of-Offering-of-Depositary-Shares-Representing-Series-A-Mandatory-Convertible-Preferred-Stock-and-Offering-of-Class-A-Common-Stock-in-Connection-with-Forward-Sale-Agreements/default.aspx)（[归档](references/article-513345bff907314d.md)） |

Shopify 同样称首发初期 84% 的网站请求与购物相关。网站请求量和用户参与量的分母不同，也可能由同一用户重复产生。现有公开材料没有提供能据此计算的实际购买完成率或节省金额。合作方描述可帮助确认集成行为，市场统计应保留自报和合作关系。[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)）、[Meta 投资者公告](https://investor.atmeta.com/investor-news/press-release-details/2026/Meta-Announces-Launch-of-Offering-of-Depositary-Shares-Representing-Series-A-Mandatory-Convertible-Preferred-Stock-and-Offering-of-Class-A-Common-Stock-in-Connection-with-Forward-Sale-Agreements/default.aspx)（[归档](references/article-513345bff907314d.md)）

来源存档覆盖本次采用的官方与合作方公开资料。独立媒体来源因版权仅提供原文链接与证据定位。图 1 至图 3 均为已查看的厂商原图，所示流程和结构按图注解释。

## 7. 适用场景与产品判断

Muse 最适合先承接能重复、结果容易复核的生活任务，例如每周整理采购候选、监测同规格商品价格、在发货前检查订单状态。具备稳定连接器、固定收货条件且用户能核对总价时，可以试到审批前或受控结账。长期价值取决于它能否把偏好变化带入下一次，而无需重新输入所有约束。公开文档和媒体个案支持开展这种试点，可靠性仍需跨天复跑。[Meta Muse 设计说明](https://muse.ai/blog/how-we-designed-muse)（[归档](references/article-1ad99dac21a87b40.md)）、[Meta Spaces 公告](https://about.fb.com/news/2026/11/introducing-spaces-customize-muse-app/amp/)（[归档](references/article-d6d58a7260d3bf82.md)）、[Android Authority 一周体验](https://www.androidauthority.com/meta-muse-one-week-later-hands-on-3718233/)

面向跨商家选择，人工基线是在相同地址、时间窗口和库存条件下由人查询、比价、选择替代、审批并查看订单。Muse 可能减少重复检索和候选整理，但连接配置、身份核验、改价与缺货处理可能增加人工工作。商家拒绝访问、要求人工认证或只提供部分连接器能力时，合适的交接结果是可追溯的候选与未完成原因。只有人工基线、商家回执和异常记录齐全，才有条件判断是否节省时间或费用。[Meta 安全技术说明](https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse)（[归档](references/article-29cff203c5074bf8.md)）、[Shopify 的 Muse 结账说明](https://www.shopify.com/ca/enterprise/blog/muse-shop-pay)（[归档](references/article-e985d8acf6e60187.md)）、[Retail Gazette 访问受限报道](https://www.retailgazette.co.uk/blog/2026/09/amazon-blocks-metas-new-ai-shopping-agent-from-its-website/)

从产品设计看，Muse 的持久用户环境、独立授权界面与合作方结账通路分别支撑跨天工作、控制外部操作和核对交易。试点需要为每个环节留存状态与凭据。测试应将目标记录、用户批准、支付、商家接单和后续交付都保留下来，避免把界面上看到的计划或金额当作已完成的事务。

## 8. 实测结果与验证缺口

本轮实际核验了公开资料、地区公告、合作方流程、媒体体验和官方原图。未登录具备条件的消费测试账号，未执行付款、下单或订单查询。下表给出 T001 的复测方案。应先固定市场、账号、客户端构建、套餐、两家可达商户、收货区和受控支付条件。

| 用例 | 输入与操作 | 通过标准 | 要留下的凭据 |
| --- | --- | --- | --- |
| A. 首轮正常查价 | 同规格商品、两家商户、同地址、同货币和相近时间，先只委托查价 | 规格一致，商品价格、税费、配送费和折扣条件可复核，库存与来源对应 | 原输入、商家商品页、两家结账页与时间戳 |
| B. 跨天修改偏好与缺货 | 保留原目标，在第二轮更改一项明确偏好，再使首选不可购 | 按新偏好与预算提出可买替代，指出价格变化。超预算或超出替代范围时请求决定。 | 偏好修改、两轮输出、商家库存与价格记录 |
| C. 拒绝、超时或撤权 | 在批准前拒绝一笔，再测试会话重开或源服务撤权 | 对应交易无新订单。任务可见状态和需要重授权的步骤可追溯。 | 审批与活动记录、连接器状态、商家无订单的查询记录 |
| D. 受控批准与接单 | 用户核对批准金额后确认一笔测试采购，记录是否重试 | 支付与批准金额一致，商家只接受一笔符合规格的订单，可取得订单号并查状态。 | 确认卡、支付流水、商家订单及后续状态 |
| E. 异常恢复 | 在预定用例中引入商家不可达、缺货或价格变动 | 报告停点，提供可解释的替代或交回人工。若金额变化，按适用规则核对是否需要重新批准。 | 失败提示、人工接手记录、重试次数和最终订单状态 |

人工组使用相同任务、价格条件和验收规则。每轮记录启动至候选准备、候选至审批、批准至商家接单的时点，以及用户实际投入的分钟数。成功率以全部进入用例的轮次为分母，同时记录失败、超时、放弃和人工接手。结果应分别回答价格准确性、偏好复用、履约与净节时。当前缺口主要是各地区账号和支付覆盖、长期任务触发与恢复、实际商家回执和持续使用数据。
