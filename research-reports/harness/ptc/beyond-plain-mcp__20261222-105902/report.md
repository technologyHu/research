---
kind: research
report_id: report-9bea6c67b0e1413f84174d37e36ad54e
title: Beyond Plain MCP：大型工具目录下免训练 Code Mode 与返回结构提示分析
theme: harness-ptc
target: beyond-plain-mcp
related_themes: []
perspectives:
- paper
categories:
- PTC 方法优化
- 效果分析
items:
- id: beyond-plain-mcp
  name: Beyond Plain MCP
status: complete
created_at: '2026-12-22T10:51:32+08:00'
updated_at: '2026-12-22T10:59:02+08:00'
created_by:
  github: null
  email: yangzequ1@huawei.com
updated_by:
  github: null
  email: yangzequ1@huawei.com
run_id: 20261222t025132z-3da313aa
workflow: full
research_digest: 9010219044f82c1fcb7941a401cd2168091ded51f191fdaf5ddb1d0bafa57582
---
# Beyond Plain MCP：大型工具目录下免训练 Code Mode 与返回结构提示分析

《Beyond Plain MCP: Do Decision Models and Code Mode Make Tool Use Cheaper and Faster?》（arXiv:2611.19123 v1，2026-11-14）研究了 MCP 网关在工具目录持续膨胀时的两种应对机制：Code Mode 与决策层路由器。按本主题计划范围，本报告**仅取免训练的原生 MCP（`A`）与无路由器 Code Mode（`C`）对照，以及 stub 返回结构提示（return-shape hints）消融**，明确排除微调 4B 路由器（`spark-s1-mcp-router-4b-r1`）、`B`/`D` 路由器配置及 `D-oracle` 的实验结果。

在预注册封存测试集（42 工具，119 实例，21 个模板家族）上，含返回结构提示的无路由器 Code Mode 相对原生 MCP 减少 69.5%–89.9% 的总 Token，并在 `Qwen3.8-27B`（`ΔU = +0.364`，家族 Holm `p = 0.0012`）与 `Nemotron-3-Nano`（`ΔU = +0.861`，家族 Holm `p = 0.0012`）上显著提高综合效用；工具扩至 2,000 个时，原生 MCP 因上下文溢出归零而 Code Mode 保持 90% 成功率。同样关键的是，**返回结构提示是一阶变量**：去掉提示后，`Gemma` 与 `Nemotron` 的 Code Mode 成功率在封存测试集上分别暴跌 22.7 和 39.5 个百分点，反输原生 MCP。本报告已精读 arXiv 全文并远程核验仓库冻结协议，研究完整度为**完整**（未本地运行模型或复算 traces）。

## 1. 研究对象、范围与版本

| 项目 | 核对结果 |
| --- | --- |
| 论文标题 | Beyond Plain MCP: Do Decision Models and Code Mode Make Tool Use Cheaper and Faster?（HTML 副标题：A Pre-Registered Study of Code Mode and Decision Layers in MCP Gateways） |
| 作者 | Abhishek Rai |
| 论文版本 | arXiv:2611.19123 v1，2026-11-14 03:15:59 UTC 提交；分类 `cs.SE`、`cs.AI`、`cs.CL`；16 页、11 表；CC BY 4.0 |
| 原文入口 | [arXiv abstract](https://arxiv.org/abs/2611.19123) · [arXiv HTML](https://arxiv.org/html/2611.19123) · DOI: `10.48550/arXiv.2611.19123` |
| 公开仓库与数据 | [GitHub `abhishek085/mcp-decision-layer`](https://github.com/abhishek085/mcp-decision-layer/blob/main/README.md)（Apache-2.0，冻结 tag `confirmatory-freeze-v1`） · [Hugging Face `abhishek085`](https://huggingface.co/abhishek085) |
| 视角与分类 | `paper`；工作分类：`PTC 方法优化`、`效果分析` |
| 纳入与排除范围 | **纳入**：`A`（原生 MCP）vs `C`（无路由器 Code Mode）、规模扩展（42/200/2,000 工具）、返回结构提示消融（Ext-1 与开发集表 9）。**排除**：微调 4B 路由器训练与评估（§6）、`B`/`D`/`D-oracle` 路由器对照（H2–H5）及路由器投毒实验（§7） |
| 本次验证范围 | 精读 arXiv HTML 全文（摘要、§1–§10、Artifacts、参考文献）；远程读取仓库 `main/README.md` 与 `confirmatory-freeze-v1/docs/PREREG.md`；复算表 2/6/8/11 的 Token 降幅及效用反推均值延迟。未本地克隆代码、未执行 `confirm_analysis.py` 或重跑模型 |

## 2. 研究问题、实验机制与无路由器配置

大型工具目录下，原生 MCP 对每个工具付出双重上下文成本：每轮提示都要携带全部工具 schema，每次调用结果又都要回传给模型进入下一轮（[§1](https://arxiv.org/html/2611.19123#S1)）。

### 2.1 与已有工作的关系

Cloudflare Code Mode 与 Anthropic 的 MCP 代码执行工程方案提出了将工具暴露为代码接口的思路；Patel et al.（2026，即 T006）在 BFCL v4 的无真实返回值环境对比了 JSON 与 PTC；Felendler et al.（2026）在 MCP-Bench 上报告了 Token 与延迟节省。本文在免训练范围内增加的核心控制变量是：**隔离并量化 Code Mode stub 中“返回结构提示（return-shape hints）”对不同能力模型的作用**，并在预注册封存测试集上做任务家族级聚类检验（[§2](https://arxiv.org/html/2611.19123#S2)）。

### 2.2 免训练 `A` 与 `C` 的执行过程

网关在同一套模拟 MCP 世界（12 个 server、42 个核心工具；规模臂从公开目录追加至多 1,958 个真实干扰工具，形成 42 / 200 / 2,000 三档）上切换开关（[§3.1–§3.2](https://arxiv.org/html/2611.19123#S3.SS1)）：

| 维度 | `A` 原生 MCP | `C` 无路由器 Code Mode（免训练） |
| --- | --- | --- |
| 暴露给模型的工具 | 全部工具 JSON schema（随目录线性膨胀） | 仅 2 个元工具：`search()` 与 `execute()` |
| 工具发现与调用 | 模型直接从全部 schema 中选工具并发 JSON 调用 | 模型先调用 `search()` 获取匹配工具的 Python stub，再写脚本调用 |
| 执行环境与上限 | 网关逐次转发调用 | `rlimit` 受限子进程沙箱（**非容器**），每任务最多 3 次 `execute()` |
| 返回进入上下文 | 每次工具调用的完整结果 | **仅最后一行输出**回到模型上下文 |
| 返回结构提示（`--stub-returns`） | 不适用（直接看到真实返回） | **有提示**：附加作者手写的字典键名、类型、`list`/`dict` 说明；**无提示**：仅写 `-> dict \| list` |

仓库 [`main/README.md`](https://github.com/abhishek085/mcp-decision-layer/blob/main/README.md) 给出的对应免训练运行参数为：`--cfg A C --salt dev|test --no-think --stub-returns`（每 cell `temperature=0`，思考关闭，串行并发 1，单次超时 900s 计为失败）。

三款被测开源量化模型均部署在单台 NVIDIA GB10（121 GB 统一内存）上：
- `Qwen3.8-27B`：`Vontra/Qwen3.8-27B-MLX-4bit`（4-bit，TensorFold）
- `Gemma-4-26B-A4B`：`nvidia/Gemma-4-26B-A4B-NVFP4`（NVFP4，vLLM）
- `Nemotron-3-Nano-30B-A3B`：`nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4`（NVFP4，vLLM）

主终点为综合效用：

$$U = \text{success} - \lambda_t \cdot \frac{\text{tokens}}{1000} - \lambda_\ell \cdot \text{latency}_s$$

其中主权重 $\lambda_t = 0.01$、$\lambda_\ell = 0.002$（在看到路由器结果前设定），成功率由模拟世界最终状态确定性验证，而非模型文本回答（[§3.3](https://arxiv.org/html/2611.19123#S3.SS3)）。

## 3. 实验分层与样本范围核对

依据论文 [§3.4](https://arxiv.org/html/2611.19123#S3.SS4) 与远程核对的冻结协议 [`docs/PREREG.md`](https://raw.githubusercontent.com/abhishek085/mcp-decision-layer/confirmatory-freeze-v1/docs/PREREG.md)（tag `confirmatory-freeze-v1`），必须将**预注册确认性测试、预指定扩展实验、探索性开发集**三层严格分开：

| 层级 | 冻结与提交时机 | 数据集与样本量 | 统计口径 | 涵盖的免训练实验 |
| --- | --- | --- | --- | --- |
| **确认性测试集** | 2026-10-29 写入，封存测试运行前冻结于 `confirmatory-freeze-v1` | `salt=test`，seeds 0–2，**119 实例**（41/38/40，仅来自 **21 个模板家族**） | 配对 bootstrap（10,000 次），Holm 12 项校正；正文另补**家族级聚类重采样**（更稳健） | 主比较 `A` vs `C`（表 2/3）、权重敏感性（表 7）；规模臂表 6（仅 `seed 0` 的 **10 任务**，作者标注描述性） |
| **预指定扩展（Ext-1）** | 核心确认性结果分析后、Ext-1 运行前写入同一文件 | **相同的 119 个测试实例**（21 家族） | 独立 3 模型 Holm 校正（**不在原 12 项家族内**），家族级重采样 | 返回结构提示消融：无提示 `C` vs 有提示 `C`（表 4） |
| **探索性开发集** | 2026-10-22 前半段 PREREG 在 pilot v1/v2 **之后**补写；harness 开发期变动 | `salt=dev`，seeds 0–2，**118–119 cells**（单次运行） | 仅探索性参考 | 开发集 `A` vs `C`（表 8）、开发集返回结构提示消融（表 9）、串行延迟（表 10，**39 任务** seed 0）、规模臂（表 11，**10 任务** seed 0） |

**样本量提示**：协议本身指出，要分辨 2 个百分点的非劣界值每臂约需 300 对样本，因此 119 实例下的“不显著”应理解为**结论未定（inconclusive）**，而非不存在差异。另有一组 `Ext-2`（seeds 3–5 新增 119 实例）仅运行 `C`/`D`/`D-oracle`（未运行 `A`），仅作参考记录：`C` 在这 119 个新实例上保持 `Qwen 1.000`、`Gemma 0.866`、`Nemotron 0.504`（[表 5](https://arxiv.org/html/2611.19123#S4.T5)）。

## 4. 原生 MCP（`A`）vs 无路由器 Code Mode（`C`）实验结果

### 4.1 预注册封存测试集主结果（42 工具，n = 119，含返回结构提示）

| 模型 | 配置 | 成功率 | Token / 任务（降幅） | 中位延迟 (s) | 效用 `U` | `ΔU`（`C−A`） | 实例 Holm p | 家族 Holm p |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Qwen3.8-27B` | `A` 原生 MCP | 0.857 | 26,602 | 4.9 | 0.576 | — | — | — |
| `Qwen3.8-27B` | `C` Code Mode | **0.992** | **4,362（−83.6%）** | **3.6** | **0.940** | **+0.364** [+0.251, +0.504] | **0.0012** | **0.0012** |
| `Gemma-4-26B-A4B` | `A` 原生 MCP | 0.866 | 16,779 | **5.7** | 0.680 | — | — | — |
| `Gemma-4-26B-A4B` | `C` Code Mode | 0.891 | **5,112（−69.5%）** | 6.4（均值 20.9） | 0.798 | +0.118 [−0.011, +0.244] | 0.43 | 1.00 |
| `Nemotron-3-Nano` | `A` 原生 MCP | 0.361 | 74,608 | 6.2 | −0.404 | — | — | — |
| `Nemotron-3-Nano` | `C` Code Mode | **0.555** | **7,553（−89.9%）** | **4.6** | **0.457** | **+0.861** [+0.674, +1.046] | **0.0012** | **0.0012** |

来源：[表 2](https://arxiv.org/html/2611.19123#S4.T2)、[表 3](https://arxiv.org/html/2611.19123#S4.T3)。`Gemma C` 表中显示中位延迟 6.4s，但由效用公式反推其均值延迟确为表注所说的 **20.9s**（含 1 次 890s 与 3 次 >60s 长尾运行）。权重敏感性（[表 7](https://arxiv.org/html/2611.19123#S4.T7)，5 组权重）：`Qwen` 与 `Nemotron` 的 `C−A` 在全部 5 组权重下均显著为正；`Gemma` 在高延迟权重（`λ_t=0.01, λ_l=0.02`）下因长尾运行反转至 `ΔU = −0.099`（不显著）。

### 4.2 按工具规模对比（`Qwen3.8-27B`，n = 10 串行，描述性）

| 数据集层级 | 工具数 | 配置 | 成功率 | Token / 任务（降幅） | 延迟 mean / med / p90 (s) |
| --- | ---: | --- | ---: | ---: | --- |
| 确认性规模臂（表 6，test seed 0） | 42 | `A` | 0.90 | 16,076 | 3.4 / 3.3 / 5.5 |
| 确认性规模臂（表 6） | 42 | `C` | **1.00** | **4,112（−74.4%）** | **3.3 / 3.0 / 4.9** |
| 确认性规模臂（表 6） | 200 | `A` | 0.80 | 148,047 | 20.5 / 30.2 / 33.1 |
| 确认性规模臂（表 6） | 200 | `C` | **1.00** | **7,766（−94.8%）** | **4.2 / 4.4 / 6.6** |
| 确认性规模臂（表 6） | 2,000 | `A` | 0.00（溢出） | — | — |
| 确认性规模臂（表 6） | 2,000 | `C` | **0.90** | **11,942** | **6.0 / 5.0 / 14.7** |
| 探索性规模臂（表 11，dev seed 0） | 42 | `A` | 0.90 | 87,460 | 9.8 / 4.8 / 60.6 |
| 探索性规模臂（表 11） | 42 | `C` | **1.00** | **4,677（−94.7%）** | **3.6 / 3.6 / 5.9** |
| 探索性规模臂（表 11） | 200 | `A` | 0.90 | 163,969 | 22.1 / 31.3 / 39.2 |
| 探索性规模臂（表 11） | 200 | `C` | 0.90 | **10,390（−93.7%）** | **5.6 / 4.9 / 10.0** |
| 探索性规模臂（表 11） | 2,000 | `A` | 0.00（溢出） | — | — |
| 探索性规模臂（表 11） | 2,000 | `C` | **0.90** | **14,255** | **6.3 / 5.0 / 11.3** |

来源：[表 6](https://arxiv.org/html/2611.19123#S4.T6)、[表 11](https://arxiv.org/html/2611.19123#S5.T11)。从 42 扩到 2,000 个工具（47.6×），`C` 的消耗几乎保持平坦（4.1K → 11.9K tokens，3.3s → 6.0s），而 `A` 在 200 工具时单轮 schema 就占约 47K tokens、到 2,000 工具彻底溢出。注意该规模臂**仅跑了 Qwen、每档仅 10 个任务**，作者明确将其归为描述性机制验证。

### 4.3 探索性开发集对照（表 8 与表 10）

| 指标 | 模型 | `A` 原生 MCP | `C` Code Mode | 变化 |
| --- | --- | ---: | ---: | --- |
| 表 8（`n=118–119`，单次） | `Qwen3.8-27B` | 0.832 / 30,649 tok | 0.975 / 4,474 tok | +14.3pp / −85.4%（`ΔU_tok=+0.405`） |
| 表 8（`n=118–119`，单次） | `Gemma-4-26B-A4B` | 0.831 / 15,282 tok | 0.864 / 4,255 tok | +3.3pp / −72.2%（`ΔU_tok=+0.144`） |
| 表 8（`n=118–119`，单次） | `Nemotron-3-Nano` | 0.412 / 80,936 tok | 0.504 / 8,187 tok | +9.2pp / −89.9% |
| 表 10 延迟（`n=39`，seed 0） | `Qwen3.8-27B` | 0.82 / med 5.0 / p90 15.6s | 0.97 / med 3.7 / p90 5.9s | 中位 −1.3s，p90 −9.7s |
| 表 10 延迟（`n=39`，seed 0） | `Gemma-4-26B-A4B` | 0.82 / med 5.8 / p90 21.0s | 0.79 / med 6.6 / p90 33.9s | 中位 +0.8s，p90 +12.9s |
| 表 10 延迟（`n=39`，seed 0） | `Nemotron-3-Nano` | 0.38 / med 6.4 / p90 22.9s | 0.56 / med 4.5 / p90 29.3s | 中位 −1.9s，p90 +6.4s |

来源：[表 8](https://arxiv.org/html/2611.19123#S5.T8)、[表 10](https://arxiv.org/html/2611.19123#S5.T10)。

## 5. 返回结构提示（Return-Shape Hints）实验与样本范围

这是本报告认为最值得工程关注的发现。两组实验分别在开发集和封存测试集上复现了同一规律：

| 样本范围与层级 | 模型 | 无提示 `C`（仅 `-> dict \| list`） | 有提示 `C` | 成功率变化 [95% CI] | Token 变化 | 效用 `ΔU` / Holm p | 对照 `A` 成功率 |
| --- | --- | ---: | ---: | --- | ---: | --- | ---: |
| **封存测试 Ext-1**（表 4，119 实例、21 家族） | `Qwen3.8-27B` | 0.975 | 0.992 | +1.7pp [−2.3, +8.0] | −1,598 | +0.035 / 0.20 | 0.857 |
| **封存测试 Ext-1**（表 4，119 实例、21 家族） | `Gemma-4-26B-A4B` | **0.664** | **0.891** | **+22.7pp** [+11.9, +36.1] | −4,372 | **+0.296 / 0.0003** | 0.866 |
| **封存测试 Ext-1**（表 4，119 实例、21 家族） | `Nemotron-3-Nano` | **0.160** | **0.555** | **+39.5pp** [+19.0, +57.1] | −6,104 | **+0.478 / 0.0003** | 0.361 |
| **探索开发集**（表 9，118–119 cells，单次） | `Qwen3.8-27B` | 0.950 | 0.975 | +2.5pp | −1.7K（6.2K→4.5K） | — | 0.832 |
| **探索开发集**（表 9，118–119 cells，单次） | `Gemma-4-26B-A4B` | **0.664** | **0.864** | **+20.0pp** | — | — | 0.831 |
| **探索开发集**（表 9，118–119 cells，单次） | `Nemotron-3-Nano` | **0.185** | **0.504** | **+31.9pp** | −6.0K（14.2K→8.2K） | — | 0.412 |

来源：[表 4](https://arxiv.org/html/2611.19123#S4.T4)、[表 9](https://arxiv.org/html/2611.19123#S5.T9)。

**结论反转的机制**：在没有返回结构提示时，`Gemma` 与 `Nemotron` 的 Code Mode **双双大幅输给原生 MCP**（测试集上 `0.664 < 0.866`、`0.160 < 0.361`）；加上返回结构提示后，两者均反超原生 MCP。强模型（`Qwen`）几乎不受影响（仅差 1.7pp）。这提醒我们：很多此前“Code Mode 在某模型上不行”的结论，测的可能不是模型的代码能力，而是 **stub 有没有说明工具返回了什么字段**。

## 6. 退化情形、局限性与复现条件

### 6.1 Code Mode（无路由器）退化或受限的情形

1. **缺少返回结构提示**：弱/中等模型（Gemma、Nemotron）写脚本时猜不对返回结构，成功率暴跌 20–40 个百分点并反输原生 MCP。
2. **脚本长尾延迟**：`Gemma` 在封存测试集上中位延迟高于原生 MCP（6.4s vs 5.7s），并出现 890s 极端长尾，均值拉高至 20.9s；开发集表 10 中 `Gemma C` 成功率（0.79）略低于 `A`（0.82）且 p90 达 33.9s（`A` 为 21.0s）。
3. **正文未展开单个脚本案例**：论文没有提供具体的失败脚本轨迹（如猜错键名导致 `KeyError` 的原文摘录），只能从汇总指标确认整体退化幅度。

### 6.2 主要局限与外部效度边界

- **合成环境与即时工具**：全部为 12 server 模拟世界、工具返回耗时 ~0ms，没有真实第三方 MCP 服务或外部基准；真实网络延迟本应更有利于脚本批处理，但本文未模拟。
- **模板聚类与样本量不足**：测试集 119 实例源自与开发集相同的 21 个模板家族（未测未见模板与改写表达），规模臂仅 10 任务；低于预注册估算的 300 对/臂。
- **手写提示的泛化未知**：返回结构提示由作者手写并在开发集上调过，尚未验证真实 MCP server 的 `outputSchema` 或从流量自动推断能还原多少收益。
- **模型、量化与运行时混杂**：三款模型分别用 4-bit MLX/TensorFold 与 NVFP4/vLLM，且全部关闭 thinking。
- **缺失缓存感知美元账单**：按 T008（Six Pitfalls）标准，本文只汇报总 Token 数，70%–90% Token 节省不能直接折算为 70%–90% 实付费用节省。
- **安全与隔离**：`execute()` 沙箱为 `rlimit` 子进程而非容器；论文披露使用 Claude Code 辅助执行实验和起草。

### 6.3 公开代码与复现条件

仓库 [`abhishek085/mcp-decision-layer`](https://github.com/abhishek085/mcp-decision-layer/blob/main/README.md)（Apache-2.0）包含 `worlds/`、`tasks/`、`gateway/`、`bench/` 与 `traces/confirmatory/`。离线重跑统计分析（`python bench/confirm_analysis.py traces/confirmatory`）无需模型；在线复跑免训练 `A` vs `C` 需部署上述三款量化权重并传入 `--cfg A C --salt test --no-think --stub-returns`。

## 7. 对本仓 Harness / PTC 方向的启发

即使完全剔除微调路由器，这篇论文也给本仓提供了三条可以直接落地的判断：

1. **把“返回结构提示”作为 PTC/Code Mode 的必配接口**：比起堆叠复杂路由器，在代码 stub 中明确返回字典键名、类型和列表/对象结构，收益更大（`Gemma` +22.7pp、`Nemotron` +39.5pp）、成本更低且完全免训练。接入 MCP server 时应优先透传 `outputSchema`；缺省时值得在网关层通过样本/流量推断补齐。
2. **超大工具目录下“搜索 + 代码执行”具有压倒性扩展性**：在 2,000 工具规模下，免训练 `search()` + `execute()` 把消耗压平到约 12K tokens，避免了原生 MCP 全量 schema 塞进上下文导致的溢出失败。
3. **补充实付成本与长尾超时护栏**：本文验证了 Token 降幅和状态成功率，但仍需补齐缓存感知账单（T008 口径）和针对 `Gemma` 这类极端长尾运行（890s）的超时与重试策略。

## 8. 主要来源

- [Beyond Plain MCP（arXiv abstract，v1）](https://arxiv.org/abs/2611.19123)：作者、提交时间、分类与仓库链接。
- [Beyond Plain MCP（arXiv HTML 全文，v1）](https://arxiv.org/html/2611.19123)：§1–§10、表 1–表 11、Artifacts（仅提取免训练 `A`/`C` 与返回结构提示部分）。
- [`abhishek085/mcp-decision-layer` `README.md`](https://github.com/abhishek085/mcp-decision-layer/blob/main/README.md)：目录布局、CLI 开关与复现命令。
- [`docs/PREREG.md`（tag `confirmatory-freeze-v1`）](https://raw.githubusercontent.com/abhishek085/mcp-decision-layer/confirmatory-freeze-v1/docs/PREREG.md)：冻结配置、确认性协议与探索性边界核验。
