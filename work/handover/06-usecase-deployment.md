# 交接清单：工作包 ⑥ 画图：补用例图和部署图

工作包 ⑥ 没做、留给后面工作包的事，一条一行，写明出处；归哪个工作包看所在的小节。

路径缩写：`fig/` 是 `skills/doc-figures/`，`out/` 是 `skills/doc-output/`，`bid/` 是 `ref/bid-technical-proposal/`，`spd/` 是 `ref/software-project-docs/`，`sub/` 是 `ref/subsystem-design/`。“任务书”指工作包 ⑥ 的任务书。

任务书“已经定下的”各条和下面标“主会话定”的，是主会话做的决定，用户还没看过；用户看过有不同意见时照用户的改。

## ⑧ 投标技术方案

- 总体章的本地、云上部署图原来是手写的白底黑线 SVG，节点画成立体盒子（`bid/references/diagrams-and-visio.md:10、116`）。现在可以用 `deployment` 种类画（`fig/references/deployment.md`）：运行节点是平面直角框，不画立体盒子（任务书“已经定下的”第 3 条）。线型的意思与投标的规定一致：实线是在线的网络连接，虚线是不经网络的交换（离线介质、导出文件），虚线框只圈外部节点。投标那条规定里只属于投标的部分（云上区分交付组件与复用云组件、镜像仓库不画 Dockerfile）留在投标的规定里，文件名前缀 `deploy-` 照旧。
- `deployment` 的运行节点相套时只能是设备里放执行环境（执行环境里放设备、设备里放设备、执行环境里放执行环境都报错），所以最多两层（主会话定）。云上部署图要画“云平台 › 集群 › 节点 › 容器”这样三层以上时画不出：可以把最外层写进图注或外部边界的名称，或拆成两张图；真要放开，改 `fig/scripts/lib/grid-figures.mjs` 的 `checkDeploymentGroups`（`runtimeOf` 那一段）、deployment.md 和 `tests/doc-figures/run.mjs` 第十节的 deployment-env-in-env 等几例，引擎的网格本身不限层数。
- 分系统的“用组件图的分组画部署图”（`sub/references/figure-definition.md:294`）不再用，部署图一律用 `deployment` 种类。

## ⑨ 软件项目文档

- 选图表里“需求规格说明 | 功能组成 | 包图式的功能分解”（`spd/references/diagrams.md:31、106-120`）不搬：功能组成用组成图画（`fig/references/composition.md`），任务书“已经定下的”第 7 条。⑨ 写选图表时把这一行改成组成图。
- 用例图、部署图新画的一律用 `usecase`、`deployment` 种类（`fig/references/usecase.md`、`deployment.md`），`spd/references/diagrams.md:26、30、33、50-56、99-104` 的 Mermaid 写法不搬；旧文档里已有的 Mermaid 用例图、部署图不重画，照样能转 Visio（AGENTS.md 原则 7）。旧写法里“参与者在右侧更清楚时用 `direction RL`”在新引擎里是把参与者放在边界右侧的列。
- 组件图的虚线是“依赖或间接的关系，如导出的文件、只读的查询”（`fig/references/component.md:48`），部署图的虚线是“不经网络的间接交换”（`fig/references/deployment.md`“画什么”）。同一件事（如经网络的只读查询）在组件图里可以是虚线，在部署图里是实线；deployment.md 写了两种图各按各的规定。component.md 的“一份文档里虚线的意思统一”不把部署图算在内（主会话定）：两种图各按各的规定，component.md 那一句不改。
- 用例图的用例数上限 12 个是定义检查里的错误（超出不生成），不是“需留意”（主会话定）；其余图的节点数上限都是“需留意”。
- 旧部署图样例里的“工作台界面”（`spd/assets/examples/deployment.html`）是项目词，`tests/doc-figures/fixtures/deployment-old-sample.json` 为了逐项对照照抄了它（保留旧样例的名称，主会话定）；技能里没有。

## 以后扩引擎时（归谁未定）

- 类图的操作、状态图的复合状态这次没做（任务书“已经定下的”第 7 条；`work/handover/01-doc-figures.md:69`）。
- 上色没做（任务书“已经定下的”第 8 条；AGENTS.md“还没定的”第 3 条）：look.md 的颜色说法没动，用例图、部署图的脚本也只出黑白。
- 参与者的人形在 Visio 里是一个椭圆加三条线，连到参与者的线不粘连（`out/references/visio.md` 第 3 节；照这个做法，主会话定）。以后要让人形成为一个整体形状、线能粘上，照 `out/references/static-svg.md` 第 9 节一起改约定、`check_static_svg.py`、`svg_to_vsdx.py`、`vsdx_writer.py`、`check_vsdx.py`（圆柱的 `g[data-shape="cylinder"]` 是先例），再改 `fig/scripts/export-html-to-svg.mjs` 的人形分支。
- 部署图运行节点框左上角的构造型和名称、外部边界的名称，在 Visio 里是单独的文字框，不是框的顶部标题（转换脚本只把居中的字并进方框）；组件图的分组框标题也是这样。要并进框里，改转换脚本的顶部标题规则，同时改 `out/references/static-svg.md` 第 8 节。
- 按箭头宽度排连接点、一侧排不下就报错、直线够不着轮廓就改走折线（`fig/scripts/lib/grid-engine.mjs` 的 strict_ports），只对用例图、部署图开。给活动图、状态图、类图、组件图也开时，现有样例的 HTML、PNG、静态 SVG 逐字节不变（工作包 ⑥ 返工时试过），但挤在一侧的定义会从“照画、箭头压在一起”变成报错（如 `tests/doc-figures/fixtures/counterexamples/component-four-dashed.json` 的四个开口箭头相距 8 像素）。开不开等用户定；开的话在 `fig/scripts/lib/grid-figures.mjs` 的 `LAYOUT_OPTION_MAP` 里加，并改 uml.md“排版规则”里那一条的适用范围。
- 自检的三项（线端落在轮廓上、箭头互相压住、线和标签进了无关的框，`fig/scripts/render-figures.mjs` 的 `inspectDeclaredEdges`）靠 HTML 上写明的线端（`data-from`、`data-head-of` 等），只有用例图、部署图写。给别的五种图也写会改掉它们的 HTML，与原样例不再逐字节相同，所以这次没写；它们的压平按符号自己的几笔认箭头，不靠这些标注。
