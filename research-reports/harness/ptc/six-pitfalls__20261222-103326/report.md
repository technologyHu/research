---
kind: research
report_id: report-de45df4265f54e23a273757277462a82
title: Six Pitfalls in Measuring the Cost of Coding Agents：六类成本计量偏差与成本结论反转分析
theme: harness-ptc
target: six-pitfalls
related_themes: []
perspectives:
- paper
categories:
- 效果分析
items:
- id: six-pitfalls
  name: Six Pitfalls in Measuring the Cost of Coding Agents
status: complete
created_at: '2026-12-22T09:58:41+08:00'
updated_at: '2026-12-22T10:33:26+08:00'
created_by:
  github: null
  email: yangzequ1@huawei.com
updated_by:
  github: null
  email: yangzequ1@huawei.com
run_id: 20261222t015841z-7c687c0f
workflow: full
research_digest: 6649e3bbaf78570c3713aceac7c205a4a4c84fc4458217702d651bfc6d543f18
---
# Six Pitfalls in Measuring the Cost of Coding Agents：六类成本计量偏差与成本结论反转分析

《Six Pitfalls in Measuring the Cost of Coding Agents: Evidence from a Cross-provider Study of Code Mode》（arXiv:2612.15434 v1，2026-12-09）用 5 家供应商、6 个模型、10 个 Agent 臂（以 DeepSeek Harness 的 `dsh:ptc` 对 `dsh:native` 为核心对照，外加 4 个开源 harness）和两套任务集（8,520 个计划单元格），检验了常规编程 Agent 成本计量做法的可靠性。

研究结论两层分明。第一，关于 Code Mode（PTC）本身，修正六类偏差后结论因模型和任务集而异：Batch 1 上没有模型显著更便宜；Tasks-b 上只有 DeepSeek（−21.8%，反平衡重跑 −16.8%）和 `gpt-6-luna`（−16.6%，反平衡重跑 −19.0%）稳健省钱；Claude Haiku 4.5 在 Batch 1 上既更贵又更不可靠。第二，关于计量方法本身，忽略缓存、选错断点、容忍漏报、固定顺序、脱离成功率看成本或只测单套任务集，每一项都足以改变效应量级甚至直接翻转正负号。本报告已精读论文全文并远程核验公开仓库 `Max6617/agent-cost-pitfalls@v1.0` 的清单与三份分析 JSON，研究完整度为**完整**（未在本地克隆执行 Node 校验脚本或重跑模型）。

## 1. 研究对象、版本与验证范围

| 项目 | 核对结果 |
| --- | --- |
| 论文标题 | Six Pitfalls in Measuring the Cost of Coding Agents: Evidence from a Cross-provider Study of Code Mode |
| 作者与归属 | Max Reischl、Alexander Feurer（独立研究者，维也纳） |
| 论文版本 | arXiv:2612.15434 v1，2026-12-09 18:33:26 UTC 提交；分类 `cs.SE`；23 页、4 图；CC BY 4.0 |
| 原文与归档 | [arXiv abstract](https://arxiv.org/abs/2612.15434) · [arXiv HTML](https://arxiv.org/html/2612.15434) · DOI: `10.48550/arXiv.2612.15434` |
| 公开代码与产物 | [GitHub `Max6617/agent-cost-pitfalls`（tag `v1.0`，MIT）](https://github.com/Max6617/agent-cost-pitfalls/blob/v1.0/README.md) · Zenodo `doi:10.5281/zenodo.24039669` |
| 视角与分类 | `paper`；工作分类：`效果分析` |
| 本次验证范围 | 精读 arXiv HTML 全文（摘要、§1–§13、附录 A–F、表 1–表 14）；远程读取并核对仓库 `README.md`、`artifact/MANIFEST.json`、`quality-guard-2026-10-10.json`、`anthropic-cost-bracket-2026-10-10.json` 与 `rerun-compare-2026-10-11.json`；脚本复算表 4/5/8/12 与单元格计数。未本地运行 `node tools/artifact.mjs --verify` 或调用模型重跑，未视觉查看论文四张原图（图 1–图 4 仅保留原文入口） |

## 2. 研究问题与实验设计

Agent 基准现在常在准确率旁边报告美元成本，但通常用 Token 数乘以单一厂商标价，忽视提示缓存，只跑一套任务、一次运行和固定顺序。作者在研究 Code Mode（让模型写脚本调工具）相对原生逐次工具调用的真实成本时，通过在每个 harness 和供应商之间架设 HTTP 计量网关，量化了这些简化做法带来的系统偏差（[§1](https://arxiv.org/html/2612.15434#S1)）。

### 2.1 与已有工作的关系

作者明确说明，网关计费与提示缓存重要这两点已有先例（如 Cost-of-Pass、Claw-SWE-Bench v1、`arXiv:2608.01347`、`arXiv:2610.34817`）。本文的增量在于把六项常见计量选择放到同一项跨厂商、带预注册（含 23 次书面修订）及交错反平衡重跑的受控实验中，直接测出每项选择会多大程度改变或翻转成本结论，并公开锁定 126 个文件校验和的分析产物（[§1–§2](https://arxiv.org/html/2612.15434#S2)）。

### 2.2 网关计量协议、模型价卡与缓存机制

所有 harness 只持有编码了 `runId` 的合成凭据，通过统一 HTTP 网关访问供应商。网关替换真实密钥、锁定模型、记录每一次请求改写并保存供应商返回的 usage block（含缓存拆分）。单次运行按如下公式计算账单成本（[§3.4](https://arxiv.org/html/2612.15434#S3.SS4)）：

```text
cost_billed = fresh * p_miss + created * p_write + hit * p_hit + output * p_out
cost_cold   = (fresh + created + hit) * p_miss + output * p_out
```

在 62 次运行的 Anthropic 开发 pilot 上，网关计算值 `$35.5718` 与账户余额实际扣减 `$35.58` 相差 `0.023%`（该 pilot 原始日志不在校验和清单内）。在后续 Haiku 单独反平衡重跑中，网关记录 `$20.60` 与账户余额扣减 `$20.61`（`$57.90 → $37.29`）吻合到美分（[§3.4](https://arxiv.org/html/2612.15434#S3.SS4)、[附录 D](https://arxiv.org/html/2612.15434#A4)）。

| 模型 | 供应商 | miss | hit | output | out:in | 缓存折扣 | 缓存机制 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| DeepSeek V4.1 Flash | DeepSeek | 0.15 | 0.003 | 0.60 | 4.00 | 50× | 自动缓存 |
| GLM-5.3-Flash | Z.ai | 0.15 | 0.03 | 0.50 | 3.33 | 5× | 自动缓存 |
| Qwen3.8-Flash | Alibaba Cloud | 0.15 | 0.016 | 0.47 | 3.13 | 9.4× | 最后一个 tool 注入断点 |
| gpt-6-luna | OpenAI | 0.10 | 0.01 | 0.50 | 5.00 | 10× | 自动缓存（Responses API 忽略配置断点） |
| Claude Haiku 4.5 | Anthropic | 1.00 | 0.10 | 5.00 | 5.00 | 10× | 静态断点 + top-level cache 字段 |
| Claude Sonnet 5.5 | Anthropic | 2.00 | 0.20 | 10.00 | 5.00 | 10× | 静态断点 + top-level cache 字段 |

单位：USD / 百万 tokens；来源：[表 1](https://arxiv.org/html/2612.15434#S3.T1)。10 个实验臂包含 DeepSeek Harness（DSH `0.1.7-rc.2`）的 6 种配置（`native` 24 个 schema、`ptc` 1 个 `run_code` + TypeScript SDK，交叉上下文裁剪与简洁提示）和 4 个外部开源 harness（OpenCode `1.18.30`、Cline `3.0.65`、OpenHands `1.16.0`、Goose `1.52.0`，按各自默认配置运行，[§3.1](https://arxiv.org/html/2612.15434#S3.SS1)）。

### 2.3 两套任务集与样本量核对

| 任务集 | 任务与分层 | 计划单元格 | 实际分析与缺失情况 | 判分与防篡改 |
| --- | --- | ---: | --- | --- |
| Batch 1 | 31 任务（5 分层 + smoke） | 3,720（6×31×10×2） | 3,719（按预注册剔除 Qwen 失败重试 1 条与 luna 1 条；`MANIFEST` 确认 `qwen-full` 含 621 记录 / 620 cell） | 测试位于工作区内，Agent 可修改测试（luna 改了 81/619 次、Haiku 5、GLM 2、Qwen 1；DeepSeek 缺 `hasFixtureField` 字段） |
| Tasks-b | 40 任务（4×10 分层，已知 Batch 1 后设计） | 4,800（6×40×10×2） | luna 缺 1 cell；Haiku 因 Anthropic 月度额度耗尽仅跑完前 18 任务 353 cell（缺 447 cell） | 隐藏测试集判分，Agent 无法篡改评分（但 luna 仍修改了 56.9% 的可见测试） |
| 反平衡重跑 | 仅 DSH 核心对（`native` vs `ptc`） | 1,260 核心对 + 124 交错 A/A | 合计 1,384 cell（正文 §6.1 写“1,260 cells in all”，指不含 A/A 的核心对计数） | 同原套件判分，每矩阵双臂各占一半先手 block |

来源：[§3.3](https://arxiv.org/html/2612.15434#S3.SS3)、[§6.1](https://arxiv.org/html/2612.15434#S6.SS1)、[§7.1](https://arxiv.org/html/2612.15434#S7.SS1)、[附录 D](https://arxiv.org/html/2612.15434#A4) 及远程核对的 [`artifact/MANIFEST.json`](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/artifact/MANIFEST.json)。统计采用按任务配对聚类的 percentile bootstrap（`B=200,000`），配对检验用 sign-flip permutation（成本）与 exact McNemar（求解率），家族内做 Holm 校正（[§3.4](https://arxiv.org/html/2612.15434#S3.SS4)）。

## 3. 六类成本计量偏差与控制办法

| # | 偏差名称 | 核心问题与量化证据 | 表 10 控制办法 |
| ---: | --- | --- | --- |
| 1 | Token 量不等于成本（计价） | 缓存折扣达 5×–50×。忽略缓存按 `cost_cold` 计价时，Batch 1 六个模型中有 3 个（DeepSeek、luna、Sonnet）的 PTC 效应点估计正负号翻转；Haiku 涨幅从 +18.67% 放大到 +53.84%（表 3） | 直接按供应商 usage block（含缓存拆分）计价，并列报告 `billed` 与 `cold` 成本 |
| 2 | 缓存配置属于实验处理（计价） | Anthropic 静态断点放在 tool list 末尾时，PTC 仅 1 个 tool 低于 Haiku 4,096 token 阈值，命中率 0.0%（native 27.6%），62 次总价 `$34.96`；改用 top-level cache 字段后双臂命中均 99.9%，降至 `$10.42`（便宜 3.35×，表 4） | 披露每组缓存机制、断点位置与最小可缓存长度；不向自管断点的客户端重复注入 |
| 3 | 计费字段缺失且计量器静默失效（计价） | Anthropic OpenAI-compatible 端点漏报缓存拆分，Batch 1 有 6,669 次请求、128.14M 输入 tokens 无拆分；研究工具默认按 miss 计价报出 `$266.87`，远超实际账单 `$144.33`（表 5）。开发期还发生 3 次同类静默故障（见 §5.3） | 与外部账户账单对账；遇未知模型或缺失拆分直接报错而非填默认值；缺失时报告上下界区间 |
| 4 | 执行顺序携带成本（实验设计） | 同一臂跨 10 个执行 slot 平均成本波动 1.75–3.82×。共享排列下 GLM Batch 1 看似省钱 −20.75%，顺序校正后变为 null（−8.92%），反平衡重跑翻转至 +15.4%（表 6、表 7） | 每矩阵独立随机化顺序；双臂对照平衡先后手；记录 slot 并在分析前检查顺序效应 |
| 5 | 脱离质量看成本会误导（结果指标） | Haiku Batch 1 PTC 按任务贵 +53.84%，因求解数少（46 vs 60 of 62，McNemar `p=0.0013`），按成功任务飙至 **+100.66%**；Tasks-b 上 +6.21%/task 放大到 **+62.43%/solved**（17 vs 26）；Batch 1 也有 agent 修改测试的问题（表 8、表 12） | 检验两组是否解出相同任务；并列报告每任务成本、每成功任务成本和双方均解出子集对比；用 Agent 不可编辑的隐藏测试判分 |
| 6 | 单套任务集与单次运行不够（统计推断） | 交错 A/A（字节完全相同的 62 对请求）差异 −5.3%，置信区间半宽 **11.6%**（分辨 ±5% 约需 170 个配对任务、±3% 约需 470 个）；Tasks-b 上预注册复现标准 R1 仅 0/4 通过、R2 失败；`B=5,000` 的 Sonnet 显著结论在 `B=200,000` 下消失（表 9、§8.1） | 用交错 A/A 测噪声下限并确定样本量；bootstrap 次数足够大以消除种子敏感性；宣称方向前在第二套任务集复现 |

来源：[§5–§8](https://arxiv.org/html/2612.15434#S5)、[§10 表 10](https://arxiv.org/html/2612.15434#S10.T10)。

## 4. 同一组公开数据下的对照：每次任务 vs 每个成功任务成本

以下美元数字均直接从官方仓库 `v1.0` 的 [`analysis/quality-guard-2026-10-10.json`](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/analysis/quality-guard-2026-10-10.json) 读取并核对（均采用网关实付口径 `cost_billed`、表 1 定价；DSH 核心对均具备完整缓存拆分，无 Anthropic 外部端点漏报问题；失败任务费用保留在分子中，**每次任务成本**分母为总 cell 数，**每个成功任务成本**分母为通过测试的 cell 数）：

| 任务集 | 模型 | Native 成功 | PTC 成功 | 每任务：Native → PTC（相对差） | 每成功任务：Native → PTC（相对差） | 双方均解出对比（95% CI） | McNemar p |
| --- | --- | ---: | ---: | --- | --- | --- | ---: |
| Batch 1 | DeepSeek V4.1 Flash | 62/62 | 62/62 | $0.00934 → $0.00935（+0.13%） | $0.00934 → $0.00935（+0.13%） | +0.13% [−8.90, +9.76] | 1.00 |
| Batch 1 | GLM-5.3-Flash | 61/62 | 62/62 | $0.00902 → $0.00715（−20.75%） | $0.00916 → $0.00715（−22.03%） | −16.03% [−30.47, −2.20] | 1.00 |
| Batch 1 | Qwen3.8-Flash | 62/62 | 61/62 | $0.01599 → $0.02090（+30.67%） | $0.01599 → $0.02124（+32.81%） | +32.32% [+12.55, +54.99] | 1.00 |
| Batch 1 | `gpt-6-luna` | 60/62 | 61/62 | $0.00632 → $0.00639（**+1.20%**） | $0.00653 → $0.00650（**−0.46%**） | −3.68% [−13.32, +5.54] | 1.00 |
| Batch 1 | Claude Sonnet 5.5 | 62/62 | 62/62 | $0.07772 → $0.08511（+9.51%） | $0.07772 → $0.08511（+9.51%） | +9.51% [−0.08, +18.01] | 1.00 |
| Batch 1 | Claude Haiku 4.5 | 60/62 | 46/62 | $0.11971 → $0.18416（**+53.84%**） | $0.12370 → $0.24821（**+100.66%**） | **+67.77%** [+36.67, +99.66] | **0.0013** |
| Tasks-b | DeepSeek V4.1 Flash | 74/80 | 77/80 | $0.02579 → $0.02018（**−21.76%**） | $0.02788 → $0.02096（**−24.81%**） | **−22.64%** [−39.77, −9.19] | 0.25 |
| Tasks-b | GLM-5.3-Flash | 72/80 | 74/80 | $0.02509 → $0.02255（−10.14%） | $0.02788 → $0.02438（−12.57%） | −13.87% [−32.60, +0.82] | 0.77 |
| Tasks-b | Qwen3.8-Flash | 75/80 | 78/80 | $0.04454 → $0.04710（+5.75%） | $0.04750 → $0.04830（+1.68%） | +7.41% [−1.36, +16.29] | 0.38 |
| Tasks-b | `gpt-6-luna` | 74/80 | 77/80 | $0.01361 → $0.01135（**−16.58%**） | $0.01471 → $0.01179（**−19.83%**） | **−18.01%** [−25.14, −10.61] | 0.38 |
| Tasks-b | Claude Sonnet 5.5 | 78/80 | 77/80 | $0.13633 → $0.13561（**−0.53%**） | $0.13983 → $0.14089（**+0.76%**） | −0.54% [−8.20, +6.18] | 1.00 |
| Tasks-b | Claude Haiku 4.5 | 26/36 | 17/36 | $0.28511 → $0.30281（**+6.21%**） | $0.39477 → $0.64124（**+62.43%**） | +8.52% [−11.27, +27.22] | **0.0117** |

注：双方均解出对比与 McNemar p 取自[表 8](https://arxiv.org/html/2612.15434#S7.T8)，美分成本取自 `quality-guard-2026-10-10.json`（复算核对与论文[表 12](https://arxiv.org/html/2612.15434#A3.T12) 完全一致）。

**三个关键读法**：
- **失败任务不是 Haiku 涨价的唯一来源**：Batch 1 上即便只看双方都解出的 44 个 cell，PTC 仍然贵 **+67.77%**；而在 Tasks-b 上双方均解出的 16 个 cell 上差异收窄到 +8.52%（区间跨零），说明 Haiku 在 Tasks-b 的 +62.43% 每成功任务惩罚几乎全来自通过率暴跌（47.2% vs 72.2%）。
- **微小的成功率差也会翻动符号**：Batch 1 的 `gpt-6-luna` 按每任务贵 +1.20%，按每成功任务变成便宜 −0.46%；Tasks-b 的 Sonnet 5.5 按每任务便宜 −0.53%，按每成功任务变成贵 +0.76%。
- **两套任务集全 10 臂汇总账单**（Batch 1，[表 5](https://arxiv.org/html/2612.15434#S5.T5)）：四个有完整拆分的低价模型总费用分别为 `gpt-6-luna` `$3.89`（95.2%）、GLM `$4.88`（99.5%）、DeepSeek `$4.95`（99.8%）、Qwen `$12.44`（97.6%）；Anthropic 因 4 个外部 harness 缺失拆分，只能给出与账单 `$144.33` 对账后的区间（Sonnet `$50.03–$79.56`，Haiku `$64.77–$94.30`）。

## 5. 成本结论反转案例追踪

论文的核心价值在于把抽象的“计量有误差”落实到真实发生的反转链路。下面追踪最典型的五条链路。

### 5.1 缓存计价导致的符号反转（Pitfall 1，表 3）

| 模型 | 按 `cost_billed`（实际缓存计价） | 按 `cost_cold`（全按 miss 计价） | 同号？ |
| --- | ---: | ---: | --- |
| Qwen3.8-Flash | +30.67% | +20.98% | 是 |
| GLM-5.3-Flash | −20.75% | −20.55% | 是 |
| `gpt-6-luna` | **+1.20%** | **−21.17%** | **否（翻转）** |
| DeepSeek V4.1 Flash | **+0.13%** | **−9.76%** | **否（翻转）** |
| Claude Haiku 4.5 | +53.84% | +18.67% | 是（差近 3 倍） |
| Claude Sonnet 5.5 | **+9.51%** | **−15.11%** | **否（翻转）** |

原因很直观：Agent 循环每一轮都重发大部分历史上下文。PTC 减少输入 Token 总量，但在 10×–50× 的缓存折扣下，省掉的大多是极便宜的缓存命中输入，而 PTC 多生成的输出 Token 必须全价计费。忽略缓存的 Token 估算会把“少输多出”错判为显著省钱。

### 5.2 缓存断点位置造成的假性倍增（Pitfall 2，表 4）

在 Haiku 4.5 的 31 任务开发 A/B 中（单种子，仅改变缓存声明方式）：
- 静态断点放在 tool list 末尾时，native 有 24 个工具 schema 越过 4,096 token 最小缓存阈值，命中率 `27.6%`（`$0.38580/run`，合计 `$11.96`）；PTC 只暴露 1 个工具，前缀低于阈值，命中率 **`0.0%`**（`$0.74186/run`，合计 `$23.00`），PTC 看起来贵 `+92.3%`，62 次总花费 `$34.96`。
- 增加 top-level cache 字段后，双臂命中率均升至 `99.9%`，PTC 降至 `$0.21593/run`（合计 `$6.69`），native 降至 `$0.12026/run`（合计 `$3.73`），62 次总花费骤降至 `$10.42`（便宜 **3.35×**），PTC 相对涨幅仍为 `+79.5%`。

这同样解释了 Qwen 上的混杂：网关把断点打在最后一个工具上，而 PTC 正好重写了工具块，因此 Qwen 的缓存保留率下降（`0.674` vs `0.743`，−0.065）无法与断点位置彻底剥离。

### 5.3 兼容端点漏报与计量器静默回退（Pitfall 3，表 5 + artifact JSON）

远程核对 [`anthropic-cost-bracket-2026-10-10.json`](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/analysis/anthropic-cost-bracket-2026-10-10.json) 确认：在 Batch 1 的两张 Anthropic 矩阵中，4 个外部 harness 通过 OpenAI-compatible 端点发出的请求全部缺失缓存拆分：
- Haiku：`4,575 / 13,679` 次请求，`87,317,372` 输入 tokens 无拆分（上界 `$143.35` / 下界 `$64.77`）；
- Sonnet：`2,094 / 4,684` 次请求，`40,824,480` 输入 tokens 无拆分（上界 `$123.52` / 下界 `$50.03`）；
- 合计 **`6,669` 次请求、`128,141,852` 输入 tokens（128.1M）**。

研究团队自己的两个统计脚本分别往相反方向填补空缺：一个按 `$0` 算，自带成本面板则按 miss 全价报出 **`$266.87`**（`$143.35 + $123.52`），几乎是账户实际账单增量 **`$144.33`** 的两倍。反推隐含缓存命中仅约 `19%`（对比 DSH 臂的 `93%`）。开发记录还记下另外 3 次静默故障（均无报错，只输出看似合理的错误数字）：
1. Anthropic 模型名连字符与价表点号不匹配，回退成 DeepSeek 价卡，把 `$35.5718` 报成 `$5.1523`（**低估 6.90×**）；
2. 从第三方博客抄错 DeepSeek 价卡（`out:in` 错成 `2.00` 而非 `4.00`，缓存折扣错成 `5×` 而非 `50×`），直接翻转了当时数据下的主假设方向；
3. 正则表达式误切 `runId`，将 632 条记录计为 `$0`。

### 5.4 执行顺序与漂移导致的 GLM 反转（Pitfall 4，表 6、表 7）

在原始共享顺序下，GLM-5.3-Flash 在 Batch 1 上看似显著省钱（−20.75%，`[−44.30, −2.79]`）。经槽位校正后（表 6），log 尺度变为 `−8.92% [−19.97, +1.80]`、additive 尺度变为 `−17.27% [−42.55, +0.41]`，均不再显著。反平衡重跑（表 7）进一步把 GLM Batch 1 **翻转到 `+15.4% [+1.0, +32.9]`**。作者保持克制：由于两次采集窗口之间 native 臂本身也漂移了 `−8.1%` 到 `+8.0%`，且 9 行重跑中只有 Haiku 的顺序效应区间排除零（`−49.0% [−97.1, −3.2]`），GLM 的反转更像是“非负结果 + 跨窗口漂移/噪声”而非新证实的 PTC 惩罚。

| 任务集 | 模型 | 原原始值 | 原顺序校正(log) | 反平衡重跑 [95% CI] | 更接近 | 顺序效应 [95% CI] |
| --- | --- | ---: | ---: | --- | --- | --- |
| Batch 1 | DeepSeek V4.1 Flash | +0.1 | −0.8 | +0.9 [−10.0, +12.7] | raw | +6.2 [−9.2, +22.2] |
| Batch 1 | GLM-5.3-Flash | **−20.8** | −8.9 | **+15.4 [+1.0, +32.9]** | adjusted | −10.8 [−49.4, +22.4] |
| Batch 1 | Qwen3.8-Flash | +30.7 | +35.3 | +33.1 [+23.3, +42.5] | adjusted | −4.8 [−32.7, +20.4] |
| Batch 1 | `gpt-6-luna` | +1.2 | +6.7 | −2.1 [−13.5, +8.6] | raw | −2.5 [−25.7, +19.9] |
| Batch 1 | Claude Haiku 4.5 | +53.8 | +66.1 | +78.4 [+56.9, +102.3] | (adjusted) | **−49.0 [−97.1, −3.2]** |
| Tasks-b | DeepSeek V4.1 Flash | −21.8 | −17.0 | **−16.8 [−29.8, −6.3]** | adjusted | −15.8 [−38.8, +2.9] |
| Tasks-b | GLM-5.3-Flash | −10.1 | −6.2 | −3.8 [−16.4, +9.3] | adjusted | +1.0 [−16.1, +18.4] |
| Tasks-b | Qwen3.8-Flash | +5.7 | +7.0 | +12.9 [+0.6, +28.2] | adjusted | +18.0 [−9.6, +53.0] |
| Tasks-b | `gpt-6-luna` | −16.6 | −16.2 | **−19.0 [−29.0, −9.4]** | raw | −0.4 [−20.0, +19.0] |

来源：[表 7](https://arxiv.org/html/2612.15434#S6.T7)。预注册判定规则要求重跑结果在至少 5/8 行（Haiku 不计入 8 行）更接近校正估计值，结果恰为 **5/8**，勉强过线。

### 5.5 两套任务集复现失败与“少请求≠省钱”（Pitfall 6、§9）

预注册的 Tasks-b 复现标准 R1（要求 4 家供应商保持 Batch 1 原始分类）结果为 **0/4**，R2（至少一家正、一家负）失败：
- Qwen3.8-Flash：`positive → null`（`[−3.93, +15.01]`）；
- GLM-5.3-Flash：`negative → null`（`[−21.12, +0.14]`）；
- `gpt-6-luna`：`null → negative`（`[−24.35, −8.55]`）；
- DeepSeek V4.1 Flash：`null → negative`（`[−37.46, −9.38]`）。

同时，论文证实 PTC 确实减少模型请求数（H3 通过：Batch 1 少 `+2.228` 次/run，Tasks-b 少 `+8.378` 次/run），但**请求数减少并不能预测账单省钱**：Batch 1 上请求数减少最多的两个模型，账单成本效应均落在 null。跨模型看 harness 成本排名的 Spearman 中位相关系数在 Batch 1 为 `0.238`、在 Tasks-b 仅为 `0.024`，且模型内部相邻排名的 harness 有 `74%`（Batch 1）与 `61%`（Tasks-b）在统计上无法区分。

## 6. 公开实现与可复现性

论文的产物透明度明显高于同类基准工作：官方仓库 [`Max6617/agent-cost-pitfalls`](https://github.com/Max6617/agent-cost-pitfalls/blob/v1.0/README.md)（tag `v1.0`，单快照 commit，无 root `package.json`，纯 Node ESM 脚本，记录 Node `v24.19.0`）包含网关、采集器、分析脚本（`tools/*.mjs`）、运行记录（`results/`）、分析输出（`analysis/`）及 `artifact/MANIFEST.json`（锁定 **100 个输入 + 26 个输出 = 126 个文件**校验和）。

- **离线复算**：无需 API key，按 README 运行 `node tools/artifact.mjs --verify` 可检查 126 文件哈希。注意 README 提示：若重跑 5 个早期 scope-1 文件（2026-10-03/04），因现代码改用 `B=200,000`（旧文件用 `B=5,000`），置信区间会轻微变化；核对论文数字应直接使用已提交的 2026-10-09/10/11 JSON 文件。
- **在线重采限制**：供应商缓存策略与定价随时间变动、账户配额限制，且 62-run Anthropic pilot、表 4 缓存 A/B 与 3 起开发故障记录的原始日志未纳入校验和清单；另有早期 7 模型面板于 2026-10-02 损毁丢失（`MANIFEST.json` 的 `notReproducible` 明列）。

## 7. 局限性与证据边界

1. **单 harness 承担核心对照**：Code Mode 仅在 DSH `0.1.7-rc.2` 中测试，且条件由作者自行编写，对 4 个采用默认配置的外部 harness 存在不对称。
2. **模型、供应商与缓存机制混杂**：4 家供应商各仅 1 个模型，只有 Anthropic 内部能分离模型与供应商（而 Haiku 与 Sonnet 调整后仍相差 49 个百分点）。
3. **预注册名义冻结减弱**：书面预注册累计修订 23 次（v1–v3 指向错误 freeze commit、v4 在 tag 后改文、amendment 21–23 晚于最后 tag）；只有反平衡重跑计划及其预测在采集前未做修改。
4. **统计效能不足与非随机子集**：交错 A/A 噪声下限（11.6% 半宽）仅在 DeepSeek 测得，现有 31–40 个任务远低于分辨 ±5% 所需的约 170 个配对任务；Haiku 在 Tasks-b 上仅完成先跑的 18 个非随机任务（353/800 cell）。
5. **局部记录缺陷**：DeepSeek 缺少改测试监控字段（`hasFixtureField=0`）；§6.1 写反平衡重跑“1,260 cells in all”，实际 1,260 不含 124 条交错 A/A（总计 1,384）；共享顺序仍影响 Sonnet 与全部外部 harness 臂。
6. **LLM 辅助声明**：作者在 [§11](https://arxiv.org/html/2612.15434#S11) 披露大量使用 LLM 辅助搭建实验基建并重写论文正文，作者自行审阅并对全部数字和引用负责。

## 8. 对本仓 Harness / PTC 方向的启发

将本文与本主题此前两篇报告对照：T001（I-PTC）主要汇报原始 Token、去前缀轨迹 Token 与模拟调用量，T006（The Bitter Lesson of Tool Calling）的 `N≈26` Token 交叉点未说明模型、缓存与单独计费口径。本文补齐了两者缺少的成本计量方法论。对后续调研（T002/T003/T007/T004/T005）和自有 harness 评测的具体判断如下：

1. **只看 Token 或请求数的省钱结论一律视为未验证**：判断任何 PTC/Code Mode 或编译复用方案是否真的更省钱，必须同时核对缓存折扣、输出占比和实付账单（或至少并列给出 `billed` 与 `cold`）。
2. **检查兼容网关与计费脚本的“静默默认值”**：任何通过 OpenAI-compatible 兼容层调用 Anthropic 等多供应商模型的评测，必须确认是否返回缓存拆分；计费工具遇未知模型名或缺失字段应直接失败，绝不能静默填 0 或按 miss 全价兜底。
3. **把缓存断点设计视为 harness 一等变量**：PTC 将多个工具折叠为一个 `run_code`/TypeScript SDK 工具后，很容易跌破厂商最小缓存前缀阈值，或刚好破坏放在工具块末尾的断点。评估 PTC 与 native 时，必须显式检查并对齐双臂的缓存命中率。
4. **评估成本必须绑定“成功且未作弊”的判分**：用隐藏测试防篡改，并列报告每任务成本与每成功任务成本；在样本量只有几十题时，保持对单套任务集小幅省钱结论（< 10%–12%）的审慎态度，避免把噪声当收益。

## 9. 主要来源

- [Six Pitfalls in Measuring the Cost of Coding Agents（arXiv abstract，v1）](https://arxiv.org/abs/2612.15434)：题名、作者、提交时间、DOI 与仓库链接。
- [Six Pitfalls in Measuring the Cost of Coding Agents（arXiv HTML 全文，v1）](https://arxiv.org/html/2612.15434)：§1–§13、表 1–表 14、附录 A–F。
- [Max6617/agent-cost-pitfalls `README.md`（tag `v1.0`）](https://github.com/Max6617/agent-cost-pitfalls/blob/v1.0/README.md)：仓库结构、Node 版本、复现命令与限制说明。
- [`artifact/MANIFEST.json`（tag `v1.0`）](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/artifact/MANIFEST.json)：126 文件校验和、`hasFixtureField`、`testsEdited` 与损毁记录核验。
- [`analysis/quality-guard-2026-10-10.json`（tag `v1.0`）](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/analysis/quality-guard-2026-10-10.json)：每次任务与每个成功任务美元成本对照数据。
- [`analysis/anthropic-cost-bracket-2026-10-10.json`（tag `v1.0`）](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/analysis/anthropic-cost-bracket-2026-10-10.json)：6,669 次请求、128.14M 缺失拆分输入 tokens 与 `$144.33` 账单区间核验。
- [`analysis/rerun-compare-2026-10-11.json`（tag `v1.0`）](https://raw.githubusercontent.com/Max6617/agent-cost-pitfalls/v1.0/analysis/rerun-compare-2026-10-11.json)：反平衡重跑与交错 A/A 结果核验。
