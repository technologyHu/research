# 调研工作图谱

总览展示已有报告的调研工作及其主题。每个对象节点代表一项具体工作。单篇报告覆盖多个调研视角时，只显示一个工作节点。

## 展示口径

- 圆形表示主题，菱形表示已有报告的工作。颜色取首个调研视角，可按任一实际覆盖的视角筛选。
- 选择主题后，可按该主题下已有的工作分类筛选。仅有计划的任务保留在计划表中。
- 主题视图默认显示主题名称或调研对象 ID。同一主题的多个计划任务使用相同对象 ID 时，改用报告标题区分专题。旧计划缺少对象 ID 时显示任务编号。独立报告优先采用唯一对象 ID，其次采用报告专题标识。点击节点可查看任务目标、报告和相关链接。
- 主题连接其关联工作；计划明确记录的工作依赖可以连接两项工作。
- 同一个工作编号在同一主题中保持稳定，不随标题变化而产生新节点。
- 报告作为工作的相关资料链接，不作为节点。报告中的项目、论文、工具候选名单不会被展开成额外节点。
- 技能目录、技能维护与技能选型资料不进入总览。
- 没有调研内容时显示真实空状态，统计为 0，不添加演示数据或演示节点；有数据后启用节点浮动等效果。

对象视图按对象 ID 将多个专题连接到同一对象。引用视图按正文链接和 source_reports 建边，箭头指向来源报告。没有引用的报告仍可浏览。选择父主题时涵盖其子主题。

## 自动索引

运行图谱脚本时，同步生成[对象索引](indexes/objects.md)、[视角索引](indexes/perspectives.md)和有实际内容的主题 README。手写说明放在 research-index 标记以外。若要在本地预览未跟踪的计划与报告，使用 `python -B scripts/research_graph.py --working-tree`。此模式不会暂存文件。发布前按 Git 已跟踪范围重新生成。

## 输入边界

默认通过 `git ls-files` 获取已纳入 Git 的路径，包括已暂存的新文件，然后从工作区读取这些路径的内容。已跟踪计划的未暂存改动也会进入默认生成结果。新增调研工作需要先将其计划或报告纳入 Git。按暂存区内容重建时使用下文的快照流程。远程工作流使用当前分支已经推送的内容。

[索引范围配置](../.research-graph.json) 的 `exclude_paths` 明确排除不属于总览的资料。当前配置排除 `.agents/**` 下的技能与工具资料；已删除计划和报告对应的排除规则已移除。

输入限于：

| 来源 | 工作识别规则 |
| --- | --- |
| `research-reports/<主题路径>/plan.md`、`analysis-reports/<主题路径>/plan.md` | 按规范主题 ID 读取元数据及任务表，仅已关联正式报告的具体工作对应对象节点 |
| `<report-dir>/report.md` | 与计划中明确关联的工作对应；没有对应计划项时，一个独立交付目录对应一项工作，以报告标题命名 |
| 同一交付目录中的其他 Markdown 报告 | 需有 YAML 文档头或随报告跟踪的旧版同名 JSON，也兼容旧报告内嵌的 `research-summary`。若目录已有明确的计划任务，未登记的补充报告标为待关联。独立目录整体对应一项工作 |

新报告从 Markdown 文档头读取主主题、关联主题、对象、实际调研视角和工作分类。可按视角、主题内分类、报告状态、调研人、文档性质及修订月份筛选。旧报告若使用同名 JSON，应一并跟踪。

「已有报告」依据工作实际关联的报告，包括独立报告和处于局部复查的报告。报告链接旁继续标注复查范围。旧报告的开头可在下次维护时用 `sync-report-note` 更新。计划任务状态仍取自计划表，表示该任务自身的完成情况。

调研视角包括 `paper`、`open-source`、`product` 和 `benchmark`。分析洞察用 `analysis` 标识。新计划分列填写「研究对象」与「计划调研视角」。图谱兼容旧计划的「类型／对象」和旧报告的类型目录。

新报告与计划按 [themes.yaml](../themes.yaml) 的父链逐级展开。对象调研例如 `research-reports/harness/architecture/codex__overall-architecture__20261124-202557/report.md`，分析例如 `analysis-reports/harness/ptc/technical-routes__YYYYMMDD-HHmmss/report.md`。既有扁平路径和类型目录保持兼容。

新报告文档头的 report_id 是稳定身份，目录修订改名后报告与独立工作节点 ID 不变；计划任务的 ID 仍按入口和规范主题隔离。同一主题的不同类型报告归入同一主题组，按 updated_at 倒序；主题组按注册表的主题路径排序。两类报告总览分别展示，改名不把一个工作变成新节点，也不以旧路径哈希覆盖新身份。重复 report_id 出现在不同交付目录时明确报错，避免把时间副本误计为不同成果。跨目录引用按实际相对路径解析，不因引用自动归并工作。

同一交付目录共用一个工作身份；补充报告仍使用不含 report_id 的旧摘要时，沿用该目录已登记的稳定身份，不另按路径生成工作。主文件名可由 delivery.report 指定；未声明主题的补充报告沿用主报告主题。一个目录出现不同 report_id 时明确报错。旧布局中的计划和报告同样通过注册表解析主题别名，保留实际文件路径。

target 表示本篇报告的研究专题或范围，不要求等于对象 ID；多个命名片段用 `__` 分隔，片段内用 `-` 连接单词，数量不固定；旧单连字符及双连字符名称也保持原样索引。分析洞察优先采用元数据中的稳定主题 ID；缺失时按注册表中匹配的最长主题前缀兼容定位，不从任意片段创建主题。同一产品的不同研究切面可以各自形成报告，图谱仍按稳定 report_id 识别报告。内部目录继续使用英文 slug，正式中文对象名称可声明例外。索引兼容读取旧 `<theme>/plan.md`、`plans/<theme>/plan.md`、`<theme>/<type>/<target>/` 及 `<type>/<theme>/<target>/`，不移动既有资料。两个根目录的 README 及 docs、scripts、tests 等辅助资料不作为研究报告。

计划与报告只按明确的交付声明关联：成果索引（含其子标题）中的报告链接，或“实际报告”“实际交付”“已交付报告”等明确字段。同一段／列表项需要标明工作编号；表格中的工作定义和成果关联共用身份列白名单，如 `ID`、工作 ID、任务编号、任务／对象 ID、关联工作 ID。前置任务 ID、依赖工作 ID、参考工作 ID 等列不作为工作身份，即使排在身份列之前也不改变归属。参考／预期报告列、参考资料子节和下一步中的引用不算交付；`run_id` 仅保留追溯，不单独证明交付。一份报告可以支撑多项工作，仍只计为一份报告；一项工作可以关联多份报告。关联只用于导航，不把报告的完整度自动当作整项工作的完成状态。

图谱按标题层级读取「对象与任务」和「依赖与接受条件」，也兼容旧标题「调研任务」。读取范围包括子标题下的表格，到同级或更高一级的新标题结束。每条任务须有明确的编号，编号缺失或有歧义时会提示。

同目录补充报告若尚无明确工作编号，图谱详情显示待关联提示及报告链接。待关联报告不会增加对象节点或计入某项工作的已交付报告。一份主报告关联多个工作时，补充报告保留全部候选工作，不任意选择一个；补齐成果索引中的明确关联后，待关联状态解除。没有计划关联的独立交付目录仍只对应一项工作，默认采用 `report.md` 作为名称与入口。

代码示例、`.agents`、`.tmp`、参考文章、图片、旧版计划副本、符号链接均不作为新增调研工作。未识别的自定义目录或表格写法不会自动猜测；需要扩展输入规范时同步补充测试。

星图只展示已有正式报告关联的对象，以及这些对象所属的主题。仅有计划的对象和主题不进入节点、关系或统计；依赖边仅在两端对象均有报告时展示。对象数量按调研工作去重，报告数量按已收录报告计算。README 的计划总览继续列出当前主题计划。

## 查看与本地生成

- [README](../README.md) 按主题列出调研报告和分析洞察报告。署名取自报告元数据的 `researcher` 字段，缺失时显示 `—`。计划总览列出主题计划链接、类别和状态，尚无报告的计划也展示。旧混合主题共用的同一计划只列一次。README 内嵌动态预览，点击图片可打开在线图谱，也可从本地图谱链接进入。
- 两类报告的贡献者排名分别列在对应总览下，按该类已索引的署名报告数量排序，同数并列。
- [交互页面](research-graph/index.html)：可直接在浏览器打开本地 HTML，支持搜索、主题／类型筛选、拖动、缩放和相关资料跳转。
- [静态预览](research-graph/preview.png)：便于关闭动画或离线查看。
- [远程页面](https://technologyhu.github.io/research/)：首次推送并部署成功后可用。

在项目根目录执行（Python 3.13）：

```powershell
python -m pip install -r scripts/research-graph-requirements.txt
python scripts/research_graph.py
```

生成器默认使用当前检出的 Git 分支。所有生成的仓库资料链接都指向该分支。Linux 需安装 `fonts-noto-cjk`；Windows 默认使用微软雅黑，也可用 `GRAPH_FONT` 指定本地中文字体。交互页不依赖 CDN、接口或在线字体，遵循系统减少动态效果设置，并提供暂停按钮。

README 的 `research-graph:start` 与 `research-graph:end` 之间由脚本维护，其他内容保留。预览最多展示 85 个真实节点并标注抽样数量，统计与交互页保留完整数据。预览沿用交互图谱的节点标签和报告标记，密集图按空间减少标签。输入不变时布局和生成数据不变。不同操作系统的字体可能使远程重建的图片有差异。

主题状态直接读取计划元数据。图谱中的下一步读取任务表的「缺口与下一步」列，也兼容旧计划中含「下一步」的章节及其子章节中的表格行动列、正文和列表。按原文顺序汇总去重，未记录时标为「未记录」。同一主题中共用的报告只列一次。已归档的当前计划仍列在计划总览中。

### 按暂存区快照重建

用户授权纳入 Git 并重建时，优先取暂存区快照，让其他项目的未暂存编辑留在工作区。先检查暂存范围和未暂存差异，再按以下步骤处理。

1. 用 `git ls-files --cached -z` 取得索引路径，选择图谱输入后以 NUL 分隔传给 `git checkout-index --prefix=<快照目录>/ -z --stdin`，按原路径导出到 `.tmp/research-graph/` 下的独立快照。包含主题注册表、索引配置及索引范围内的计划、报告和元数据。
2. 调用 [生成器](../scripts/research_graph.py) 的 `build_graph(snapshot, repository, branch, input_paths=paths)` 从快照读取数据。用 `generate_artifacts(root, graph, site_url)` 执行正式目录的校验和更新。这里 `paths` 是导出的索引路径集合，`root` 是当前仓库，分支和站点参数沿用当前生成目标。
3. 检查 README 的计划和报告链接指向当前交付，`graph.json` 中任务的类型及报告关联正确。核对 Git 状态并汇报实际暂存范围。

## 生成与失败恢复

数据、README 和预览图片先在 `.tmp/research-graph/build-<id>/new/` 中生成。README 标记、JSON 与本地数据脚本的一致性、GIF／PNG 格式和尺寸全部通过校验后，才更新正式文件。准备或校验失败时，正式文件保持原样；人工维护的 README 内容也一并保留。

更新采用逐文件原子替换，不是跨文件系统事务。替换中途失败时，恢复已替换文件的原始内容，并移除本次新建的文件；内容没有变化的文件不替换。生成期间如果检测到正式文件被另外修改，会停止更新，避免覆盖外部修改。

如果恢复也因文件锁定等原因失败，程序将明确报错，保留 `.tmp/research-graph/build-<id>/backup/` 以及 `transaction.json`，不宣称回滚成功。解除锁定后可根据清单与备份恢复。正常完成或成功回滚后，仅清理本次创建的暂存目录。`--no-preview` 只用于开发调试，其更新集合不包括图片；正常自动化始终生成和校验完整产物。

## 自动更新

[GitHub Actions 工作流](../.github/workflows/research-graph.yml) 只监听 `openjiuwen-harness` 分支。该分支的报告、计划、索引范围配置、生成器和页面代码发生变化并推送后，工作流将：

1. 检出指定分支的最新内容，安装固定版本依赖和中文字体。
2. 执行提取测试与 JavaScript 语法检查，安装固定版本 Playwright 和 Chromium。
3. 重建图谱数据、README 总览和 GIF／PNG。
4. 对本地 HTML、HTTP、桌面和移动端执行浏览器检查，失败时停止发布。
5. 仅在生成内容变化时，以中文提交说明回写生成文件。
6. 为发布制品写入 `publication.json`，记录源提交、生成文件所在提交、数据指纹和 7 个静态资源的 SHA-256。
7. 将 `docs/research-graph` 发布到 GitHub Pages，再对真实 URL 执行版本、资源哈希和桌面／移动端验收。对页面传播延迟进行有限重试，最终失败则将工作流标为失败。

发布前和发布后的截图、线上验收结果保存在工作流制品中，保留 7 天。线上 `publication.json` 属于发布制品，不参与自动回写 Git，避免提交哈希自引用。发布后的验证失败表示本轮验收未通过，不会把部署状态冒充验证成功；该检查不自动回滚 GitHub Pages。

构建、部署和线上验收在同一运行环境内顺序执行，复用已经安装的 Chromium；发布前检查不通过时不会部署，发布后验收不通过时流水线不会显示成功。

首次真实发布的版本、资源核对和页面检查见[首次发布验收记录](research-graph-first-publication.md)。

工作流串行执行，不 force-push；如果有人在构建期间推送新提交，旧构建的普通推送失败后停止发布，后续构建再使用最新内容。回写使用 `GITHUB_TOKEN`，不会递归触发构建。GitHub Pages 已设置为 Actions 发布，`github-pages` 环境仅允许 `openjiuwen-harness` 分支部署。

本地修改需要推送后才能更新远程展示；已打开页面需刷新获取新快照，不持续轮询。GitHub 图片缓存可能稍晚更新。更换分支时，需要同步调整工作流触发、checkout、生成参数、回写目标与发布环境分支规则。

平台规则见 [Pages 自定义工作流](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)和 [Actions 触发规则](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)。

## 验证

```powershell
python -m unittest discover -s tests -p test_research_graph.py -v
node --check docs/research-graph/app.js
```

本地浏览器检查（CI 发布前必跑）：

```powershell
python -m pip install -r scripts/research-graph-browser-requirements.txt
python -m playwright install chromium
python tests/research_graph_browser.py
```

检查包含当前空状态、本地文件、HTTP、移动端，以及隔离测试数据下的交互行为。测试夹具仅供测试浏览器读取，不进入生成数据、README 或发布内容。截图位于 `.tmp/research-graph/`。

发布后验证由 CI 自动传入真实 URL、源提交和预期指纹，执行 `tests/research_graph_publication.py`。结果与截图位于 `.tmp/research-graph/publication/`。浏览器安装方式参阅 [Playwright CI 文档](https://playwright.dev/python/docs/ci)。
