# 画图：现有规定、脚本与样例清点

本文件清点 `ref/` 里与画图有关的规定、脚本和样例，供设计共用技能“画图”时用。

## 写法与缩写

- 事实都带出处，写成“文件:行号”。
- 判断单独成句，前面标“判断：”。
- “运行验证：”是在系统临时目录里实际运行脚本看到的结果。输入取自 `ref/` 的样例，输出没有留在仓库里。
- 没有查到的写“没有查到”，并写明查过哪里。
- 路径缩写：
  - `bid/` 是 `ref/bid-technical-proposal/`
  - `sub/` 是 `ref/subsystem-design/`
  - `layer/` 是 `ref/layer-diagram/`
  - `spd/` 是 `ref/software-project-docs/`
  - `um/` 是 `ref/user-manual/`
- “HTML+CSS 引擎”指 `sub/scripts/` 下的 `gen-figure.mjs`、`render-figures.mjs` 和 `lib/` 里的七个文件。`bid/scripts/figure/` 里有一份副本，差别见第 3 节。
- “导出脚本”指 `bid/scripts/visio/export-html-to-svg.mjs`，即转 Visio 的第 1 步。
- `AGENTS.md` 的行号按清点时的版本（76 行）。

## 1 图的种类

`AGENTS.md:26` 把手册的截图标注算作画图里的一类图。下表每种图一行。

| 图 | 出图脚本 | 定义格式 | 规定在哪 | 自检 | 样例 | 用到的技能 |
|---|---|---|---|---|---|---|
| 层次框图 | `layer/scripts/gen-layers.mjs`；副本 `bid/scripts/figure/gen-layers.mjs` | JSON：图、层、分区、原子框、数据源、层间说明、侧栏（`layer/references/rules.md:98-136`） | `layer/SKILL.md`、`layer/references/rules.md` 全篇；`bid/references/diagrams-and-visio.md:61-69`；`sub/SKILL.md:55-63` | 生成时查数量、字数、标记词（`layer/scripts/gen-layers.mjs:288-334`）；出图后 `check-layers.mjs` 用浏览器查溢出、换行、对齐（`layer/scripts/check-layers.mjs:72-120`） | 只有规则里的定义例子（`layer/references/rules.md:102-124`）；没有成品样例，查过 `layer/` 和 `bid/assets/examples/` | layer-diagram；投标总体章、分系统章（`bid/references/diagrams-and-visio.md:10-11`）；分系统设计第 2 步调用 layer-diagram（`sub/SKILL.md:57`） |
| 纵向组成图（功能组成图、模块组成图） | `bid/scripts/figure/gen-composition.mjs` | JSON：`root`、`modules`（`bid/references/diagrams-and-visio.md:88-90`；`gen-composition.mjs:249-351`） | `bid/references/diagrams-and-visio.md:10-11、18、71-90`；`bid/references/chapter-overall-and-perf.md:24` | 脚本自己开浏览器量几何（`gen-composition.mjs:1460-1587`） | `bid/assets/examples/composition-example.json` | 投标 |
| 时序图 | HTML+CSS 引擎（`gen-figure.mjs` 加 `lib/sequence-figure.mjs`）；软件文档用 Mermaid `sequenceDiagram`，由 `spd/scripts/render.mjs` 出图 | JSON `type: sequence`（`sub/references/figure-definition.md:90-137`）；Mermaid 文本（`spd/references/diagrams.md:78-82`） | `sub/references/figures.md:21-26`；`bid/references/diagrams-and-visio.md:18、21`；`bid/references/chapter-subsystem.md:53-57`；`spd/references/diagrams.md:35、78-82` | 定义检查（`sub/scripts/lib/sequence-figure.mjs:45-146`）；`sub/scripts/render-figures.mjs:56-153`；Mermaid 只有尺寸告警（`spd/scripts/render.mjs:44-50`）和英文检查（`spd/scripts/check-diagram-text.mjs`） | `sub/assets/examples/sequence-version-publish.*`；`bid/assets/examples/sequence-version-publish.json`（与分系统的不同）；`spd/assets/examples/sequence.html` | 分系统设计；投标（需求章禁用，`bid/references/diagrams-and-visio.md:9`）；软件文档设计方案（`spd/references/diagrams.md:35`） |
| 活动图（含投标的跨服务协同活动图） | HTML+CSS 引擎（`lib/grid-figures.mjs`、`lib/grid-engine.mjs`）；Mermaid `flowchart` | JSON `type: activity`（`sub/references/figure-definition.md:162-194`）；Mermaid 文本（`spd/references/diagrams.md:58-64`） | `sub/references/figures.md:28-32`；`bid/references/diagrams-and-visio.md:19、23、25-30`；`bid/references/chapter-overall-and-perf.md:23`；`spd/references/diagrams.md:58-64` | 定义检查（`sub/scripts/lib/grid-figures.mjs:55-276`）；投标副本多一项菱形检查（`bid/scripts/figure/lib/grid-figures.mjs:72-145`）；`render-figures.mjs` | `sub/assets/examples/activity-version-publish.*`；`bid/assets/examples/activity-version-publish.json`（与分系统的不同）；`spd/assets/examples/activity.html` | 三个文档技能；投标质保、售后章只写“按需配流程图”，没说用哪种图（`bid/references/diagrams-and-visio.md:12`） |
| 状态图 | HTML+CSS 引擎；Mermaid `stateDiagram-v2` | JSON `type: state`（`sub/references/figure-definition.md:196-224`）；Mermaid 文本 | `sub/references/figures.md:34-38`；`bid/references/diagrams-and-visio.md:22`；`spd/references/diagrams.md:84-90` | 同活动图，没有菱形检查 | `sub/assets/examples/state-form-version.*`；`bid/assets/examples/state-form-version.json`（与分系统的相同）；`spd/assets/examples/state.html` | 三个文档技能 |
| 类图（含概念数据关系图、元模型类图、概念类图） | HTML+CSS 引擎；Mermaid `classDiagram` | JSON `type: class`（`sub/references/figure-definition.md:226-255`）；Mermaid 文本 | `sub/references/figures.md:40-44`；`bid/references/diagrams-and-visio.md:10-11`；`spd/references/diagrams.md:29、34、66-76` | 同活动图 | `sub/assets/examples/class-version-model.*`；`bid/assets/examples/class-version-model.json`（相同）；`spd/assets/examples/class.html` | 三个文档技能 |
| 组件图（含服务交互关系图、上下文图、内部结构图、需求章的定位图与边界图） | HTML+CSS 引擎；Mermaid `flowchart` | JSON `type: component`（`sub/references/figure-definition.md:257-294`）；Mermaid 文本 | `sub/references/figures.md:15、46-50`；`bid/references/diagrams-and-visio.md:9、11`；`bid/references/chapter-subsystem.md:9`；`spd/references/diagrams.md:32、92-97` | 同活动图；投标另查构造型不能写中文（`bid/scripts/assembly/check_bid.py:452-455`） | `sub/assets/examples/component-version-arch.*`；`bid/assets/examples/component-version-arch.json`（与分系统的不同）；`spd/assets/examples/component.html` | 三个文档技能 |
| 用例图 | 只有 Mermaid `usecase-beta`；HTML+CSS 引擎没有（网格图只有四种，`sub/scripts/lib/grid-figures.mjs:12`） | Mermaid 文本（`spd/references/diagrams.md:50-56`） | `spd/references/diagrams.md:26、50-56` | `spd/scripts/render.mjs` 尺寸告警；`spd/scripts/check-diagram-text.mjs` | `spd/assets/examples/usecase.html` | 软件文档（需求规格说明） |
| 部署图（含投标的部署架构图） | 三种做法：软件文档用 Mermaid `flowchart`；分系统设计用组件图的分组（`sub/references/figure-definition.md:294`）；投标的部署架构图是“纯白底黑线 SVG”（`bid/references/diagrams-and-visio.md:10`），没有生成脚本，查过 `bid/scripts/` | Mermaid 文本；JSON `type: component`；投标没有定义格式 | `spd/references/diagrams.md:30、33、99-104`；`sub/references/figures.md:15`；`bid/references/diagrams-and-visio.md:10、116`；`bid/references/chapter-overall-and-perf.md:26-33` | Mermaid 同用例图；分系统同组件图；投标部署图只过全书的图片检查（`bid/scripts/assembly/check_bid.py:437-445`） | `spd/assets/examples/deployment.html`；分系统组件图样例里有 «device» 分组（`sub/assets/examples/component-version-arch.json:15-17`）；投标没有样例 | 三个文档技能 |
| 功能分解图（包图式） | Mermaid `flowchart` | Mermaid 文本（`spd/references/diagrams.md:110-118`） | `spd/references/diagrams.md:31、106-120` | 同用例图 | 没有样例文件，`spd/references/diagrams.md:106` 写明没有单独的示例 | 软件文档（需求规格说明） |
| 界面原型图 | 没有专用脚本；清单里要记“脚本与参数”（`sub/references/prototype.md:46`） | 没有 | `sub/references/prototype.md` 全篇；`bid/references/chapter-subsystem.md:47-51`；`bid/SKILL.md:77、83` | 只查文件名和图名：`ui-` 前缀免查同名图源（`bid/scripts/assembly/check_bid.py:443-445、590`）；图名以“（原型）”结尾（`sub/scripts/check-doc.py:23`） | 没有 | 投标、分系统设计 |
| 甘特图 | `bid/scripts/schedule/gen_gantt.mjs`；另有检查脚本 `bid/scripts/schedule/check_schedule.py` | JSON `schedule-data.json`（`bid/references/chapter-schedule.md:97-104`） | `bid/references/chapter-schedule.md`；`bid/references/diagrams-and-visio.md:12` | 脚本里查禁词与几何（`gen_gantt.mjs:914-926、973-1062`）；`check_schedule.py` | `bid/assets/examples/schedule-example.json` | 投标 |
| 手册标注截图 | `um/scripts/shot.mjs`（函数库，由写作者自己写的截图脚本调用） | 没有定义文件；写作者写 Playwright 脚本（`um/scripts/shot.mjs:9-19`；`um/references/brief-template.md:86`） | `um/SKILL.md:64-79`；`um/references/brief-template.md:69-87` | 没有自检脚本；靠 Read 看图（`um/references/brief-template.md:85`）；合稿脚本查图片与图题（`um/scripts/assemble.mjs:64-76`） | 没有 | 用户手册 |
| 安全与扩展图 | 没有查到 | 没有查到 | 只在 `bid/references/diagrams-and-visio.md:10` 列为总体章的一种图，没说用哪种图画；查过 `bid/references/` | 没有查到 | 没有 | 投标 |

判断：
- 判断：部署图一个名字底下有三种做法，是合并时最需要先定的一种图。
- 判断：用例图、功能分解图现在只有 Mermaid 写法。`AGENTS.md:40` 只点名引擎要补用例图和部署图，功能分解图要不要补没有说。
- 判断：界面原型图和手册截图都没有定义文件。原型图连调用的脚本都没有，怎样截只在 `prototype.md` 里用文字讲。

## 2 同一种图在各技能里的规定差异

共 34 条。每条写清哪里说法不同，不评对错。

### 层次框图

1. 名字是否加粗。层次框图版的原子框、圆柱、侧栏框是常规字重（`layer/scripts/gen-layers.mjs:231、237、247`）。投标副本这三处是 `font-weight: 700`（`bid/scripts/figure/gen-layers.mjs:231、237、247`）。导出脚本转 Visio 时把这三类文字一律加粗（导出脚本:676-698、731-743），`bid/references/diagrams-and-visio.md:117` 也这样写。
2. 怎样画出来。层次框图技能规定七步，有子代理和审计（`layer/SKILL.md:18-96`）。投标只给两条命令（`bid/SKILL.md:157-158`；`bid/references/diagrams-and-visio.md:61-69`），并说没有提供层次框图时直接用脚本画（`bid/SKILL.md:66`）。投标副本的文件头指向 `../references/rules.md`（`bid/scripts/figure/gen-layers.mjs:7`），这个文件在投标技能里不存在。
3. 原子框字数。规则写 6 到 10 个字（`layer/references/rules.md:83`；`layer/references/brief-inventory.md:38`）。脚本按 5 到 10 检查（`layer/scripts/gen-layers.mjs:28`）。放宽图宽时规则让改成 5 到 13（`layer/references/rules.md:131`）。
4. 贯通各层的功能。层次框图叫“侧栏”，排在左侧或右侧（`layer/references/rules.md:25、132-135`）。投标总体章写“底部核心模型库、横向管控纵栏”（`bid/references/chapter-overall-and-perf.md:22`）。
5. 正文怎样说图的结构。分系统设计让正文先交代“功能分为三层、七个分区、十五个功能框”（`sub/references/describe.md:29`）。投标禁止写“由 3 层、7 个区域、15 个框、4 个库组成”（`bid/references/chapter-subsystem.md:23`），禁用“分区”“功能框”“原子框”（`bid/references/chapter-subsystem.md:10`；`bid/scripts/assembly/check_bid.py:46`）。
6. 一个文件放几张图。层次框图技能一个定义可以放多张图，生成一个页面（`layer/references/rules.md:130`；`layer/scripts/gen-layers.mjs:252-274`）。分系统设计要求每张层次框图单独一个 HTML，PNG 与它同名（`sub/SKILL.md:59`）。投标要求配好单图 `.html` 供转 Visio（`bid/references/diagrams-and-visio.md:69`）。

### UML 各图共有的

7. 名称是否粗体。分系统设计规定“名称用粗体”（`sub/references/figures.md:56`）。分系统的脚本没有给动作、状态、时序参与者的名称加粗（`sub/scripts/lib/grid-figures.mjs:284、288`；`sub/scripts/lib/sequence-figure.mjs:149`）。投标副本这三处加粗（`bid/scripts/figure/lib/grid-figures.mjs:360、364`；`bid/scripts/figure/lib/sequence-figure.mjs:149`）。导出脚本对五种 UML 图的主文字一律加粗（导出脚本:204-205、377）。
8. 构造型。分系统设计用 «actor»、«system»、«service»、«component»、«external»（`sub/references/figures.md:58`）。投标列八个，多 «artifact»、«device»、«execution environment»，禁用中文构造型（`bid/references/diagrams-and-visio.md:24`；`bid/scripts/assembly/check_bid.py:452-455`）。软件文档在 Mermaid 里写 «component»、«system»、«actor»、«device»、«execution environment»、«package»（`spd/references/diagrams.md:43-46`）。
9. 英文放行词表。HTML+CSS 引擎放行 33 个词（`sub/scripts/render-figures.mjs:34-37`）。软件文档放行 56 个词，另放行 XQ 开头的词（`spd/scripts/check-diagram-text.mjs:13-19、52`）。两表共有 22 个，详见第 7 节。
10. 字体。HTML+CSS 引擎、层次框图、组成图、甘特图都用 PingFang SC、Hiragino Sans GB、Microsoft YaHei、Noto Sans CJK SC（`sub/scripts/lib/html-kit.mjs:9`；`layer/scripts/gen-layers.mjs:207`；`bid/scripts/figure/gen-composition.mjs:36-37`；`bid/scripts/schedule/gen_gantt.mjs:861`）。软件文档用 PingFang SC、Microsoft YaHei、SimSun（`spd/assets/diagram.js:10`；`spd/references/diagrams.md:11`）。截图标注用 PingFang SC、Microsoft YaHei（`um/scripts/shot.mjs:160`）。转成 Visio 后一律微软雅黑（`bid/references/diagrams-and-visio.md:117`；`spd/references/diagrams.md:152`）。
11. 连线走法。HTML+CSS 引擎画正交折线（`sub/scripts/lib/grid-engine.mjs:1-11`）。Mermaid 主题设成曲线（`spd/assets/diagram.js:35`），转 Visio 时曲线改成折线（`spd/references/diagrams.md:151`）。
12. 尺寸上限。分系统和投标：宽不超过 1100，宽高比不超过 2.2，按正文宽 620 折算的高不超过 850（`sub/references/figures.md:73`；`sub/references/figure-definition.md:300`；`bid/references/diagrams-and-visio.md:18`）。组成图宽可到 2400（`bid/references/diagrams-and-visio.md:18`）。软件文档宜在 1100 以内、最宽约 1500，没有高度上限（`spd/references/diagrams.md:128`；`spd/scripts/render.mjs:14-15`）。层次框图缺省宽 1080，可放宽到 1185（`layer/references/rules.md:131`）。`render-figures.mjs` 只查宽和宽高比（`sub/scripts/render-figures.mjs:28-31、144-145`），折算高由投标的 `check_bid.py` 查（`bid/scripts/assembly/check_bid.py:439-442`）。
13. 一张图几个节点。分系统设计规定不超过 12 个框（`sub/references/figures.md:63`）。分系统的脚本按图分：活动 18、状态 14、类 12、组件 16（`sub/scripts/lib/grid-figures.mjs:36`；`sub/references/figure-definition.md:302-305`）。投标规定核心节点 7～14 个（`bid/references/diagrams-and-visio.md:18`）。软件文档规定用例或类约 12 个（`spd/references/diagrams.md:126`）。
14. 每行字数。分系统和投标每行不超过 12 字（`sub/references/figure-definition.md:306`；`sub/scripts/lib/grid-figures.mjs:37`；`bid/references/diagrams-and-visio.md:18`）。软件文档的用例椭圆每行约 9 字，其他约 12 字（`spd/references/diagrams.md:127`）。
15. 文件命名。分系统用 arch-、seq-、state-、flow-、data- 前缀（`sub/references/figures.md:94`）。投标按章定前缀，如 pos-、bnd-、layers-、comp-、deploy-、plan-gantt-（`bid/references/diagrams-and-visio.md:9-12`）。软件文档用“文档前缀-章节号-英文短名”（`spd/references/diagrams.md:17`）。手册用“章节号-英文短名.png”（`um/references/brief-template.md:34、51`）。

### 活动图

16. 合并菱形。分系统设计要求分支汇合时先汇到一个菱形（`sub/references/figures.md:31`），样例里有纯合并菱形（`sub/assets/examples/activity-version-publish.json:20`）。软件文档也要求汇合经过空菱形（`spd/references/diagrams.md:63`），样例里有三进一出的合并菱形（`spd/assets/examples/activity.html:13-24`）。投标禁止多种纯合并菱形（`bid/references/diagrams-and-visio.md:25-30`），并在脚本里拦截（`bid/scripts/figure/lib/grid-figures.mjs:72-145`）。运行验证：投标副本拒绝分系统的活动图样例，报“2 条分支或循环回边汇入动作“show”时禁止前置纯合并菱形“merge””。
17. “前端界面”泳道。分系统的定义说明和样例都有“前端界面”泳道（`sub/references/figure-definition.md:167、174`；`sub/assets/examples/activity-version-publish.json:6`），规定里泳道举例“用户、界面、本服务”（`sub/references/figures.md:32`）。投标禁止“前端界面”泳道（`bid/references/diagrams-and-visio.md:11`），投标样例去掉了这条泳道（`bid/assets/examples/activity-version-publish.json:4-7`）。
18. 并行。投标要求并行的动作并列展开（`bid/references/diagrams-and-visio.md:23`），又说活动图不含分叉与汇合（`bid/references/diagrams-and-visio.md:25`）。软件文档不画分叉与汇合，在图后说明里交代（`spd/references/diagrams.md:64`）。

### 时序图

19. 界面一方当不当参与者。分系统的样例和定义例子有“前端界面”参与者（`sub/assets/examples/sequence-version-publish.json:7`；`sub/references/figure-definition.md:116`）。投标禁止“前端界面”生命线（`bid/references/diagrams-and-visio.md:11`；`bid/references/chapter-subsystem.md:56`），投标样例去掉了它；投标的行文规定还禁用“前端工作台”“工作台”（`bid/references/writing-and-guardrails.md:91`）。软件文档的参与者含“工作台”（`spd/references/diagrams.md:35、81`）。
20. 参与者上限。分系统规定不超过 6 个，名字长时不超过 5 个（`sub/references/figure-definition.md:301`）。脚本超过 7 个才告警（`sub/scripts/lib/sequence-figure.mjs:36、60`）。投标不超过 6 个（`bid/references/diagrams-and-visio.md:18`）。软件文档约 7 个（`spd/references/diagrams.md:126`）。
21. 注释框。分系统要求少用（`sub/references/figures.md:68`），压高度时先去掉（`sub/references/figures.md:81`）。软件文档的注释框是浅黄底（`spd/references/diagrams.md:11`），样例里有三个（`spd/assets/examples/sequence.html:20、22、25`）。
22. 消息编号。HTML+CSS 引擎把编号写成文字前缀“1. ”（`sub/scripts/lib/sequence-figure.mjs:180`）。Mermaid 打开自动编号（`spd/assets/diagram.js:36`），转 Visio 时画成实心小圆（`spd/references/diagrams.md:153`）。

### 组件图

23. 画什么。分系统画上下文图和内部结构图（`sub/references/figures.md:48-49`），节点说明举例“Java 微服务”“工作台中的一组页面”（`sub/references/figures.md:50`）。投标不拆画虚构的内部子组件（`bid/references/diagrams-and-visio.md:11`），不把分系统写成“由前端界面与后端服务组成”（`bid/references/chapter-subsystem.md:17`）。软件文档的组件图画总体架构、模块组成、界面组成（`spd/references/diagrams.md:32`），节点举例“工作台”（`spd/references/diagrams.md:94`）。
24. 角色的形状。HTML+CSS 引擎把角色画成带 «actor» 的方框（`sub/scripts/lib/grid-figures.mjs:305-308`）。软件文档的组件图里角色是两头圆的框（`spd/references/diagrams.md:94`；`spd/assets/examples/component.html:12`），用例图里是人形（`spd/assets/examples/usecase.html:13-16`）。

### 类图

25. 操作。HTML+CSS 引擎的类只有名称格和属性格（`sub/scripts/lib/grid-figures.mjs:494-495`）。软件文档的类图样例写了概念操作（`spd/references/diagrams.md:74`；`spd/assets/examples/class.html:43-44`）。

### 状态图

26. 复合状态。软件文档可以用复合状态（`spd/references/diagrams.md:86`；`spd/assets/examples/state.html:12、24`）。HTML+CSS 引擎的分组只给组件图用（`sub/scripts/lib/grid-figures.mjs:1-5`），状态图画不了复合状态。
27. 迁移上写什么。分系统写“事件[守卫]/动作”（`sub/references/figures.md:37`）。软件文档写“事件[守卫]”（`spd/references/diagrams.md:87`）。

### 部署图

28. 画法与线型。三种做法见第 1 节。投标规定实线表示在线网络，虚线表示离线介质导出，虚线框专用于外部边界（`bid/references/diagrams-and-visio.md:10`）。软件文档的虚线表示间接关系，如导出文件（`spd/references/diagrams.md:96`）。HTML+CSS 引擎的分组框只有实线（`sub/scripts/lib/grid-figures.mjs:410-417`）。分系统设计说不手写 SVG（`sub/references/figures.md:92`），投标的部署架构图恰是手写 SVG（`bid/references/diagrams-and-visio.md:10`）。

### 功能组成

29. 三种图都在画功能组成：层次框图；纵向组成图（`bid/references/diagrams-and-visio.md:10-11`）；包图式功能分解图（`spd/references/diagrams.md:31、106-120`）。投标要求层次框图、组成图与正文同名同构（`bid/references/diagrams-and-visio.md:10`；`bid/references/chapter-overall-and-perf.md:24`）。

### 系统上下文

30. 软件文档用用例图画系统上下文（`spd/references/diagrams.md:26`）。分系统用组件图画上下文图（`sub/references/figures.md:48`）。投标需求章用组件图画定位图和边界图（`bid/references/diagrams-and-visio.md:9`）。

### 甘特图

31. 每月几周。规定按真实周次，禁止机械地每月 4 周（`bid/references/chapter-schedule.md:84`）。脚本缺省每月 4 周（`bid/scripts/schedule/gen_gantt.mjs:6、123`），样例写的也是 4（`bid/assets/examples/schedule-example.json:8`），检查脚本取不到时也按 4 算（`bid/scripts/schedule/check_schedule.py:54-90`）。运行验证：样例出图的表头是“2026 年（每月 4 周）”。

### 截图类

32. 原型几张。投标每个分系统 3～6 张（`bid/SKILL.md:77`；`bid/references/chapter-subsystem.md:47`）。分系统设计每个功能小节至少一张原型（`sub/references/describe.md:150`）。
33. 原型与手册截图。原型可以在真实页面上改写元素（`sub/references/prototype.md:12`），图名带“（原型）”（`sub/references/writing.md:31`），没有标注。手册截图来自真实运行的软件（`um/SKILL.md:8`），带红框、标签和箭头（`um/references/brief-template.md:74-78`）。
34. 同名图源。投标和分系统要求非原型图都有同名 `.html`，`ui-` 开头的免查（`bid/references/diagrams-and-visio.md:11`；`bid/scripts/assembly/check_bid.py:443-445`）。软件文档要求每张图都有同名图源（`spd/scripts/check_docs.py:124-126`）。手册截图没有图源。

### 同一技能内部就不一致的

- 第 3 条：层次框图的规则与脚本。
- 第 7 条：分系统设计的规定与分系统的脚本。
- 第 31 条：投标的排期规定与脚本、样例。
- 第 2 条里投标副本文件头指向的规则文件不存在。

判断：
- 判断：`AGENTS.md:48` 已定分系统与投标说法不同时以投标为准。按这条，第 7、16、17、19 条在这两个技能之间有了答案；牵涉软件文档和层次框图的条目还要另定。
- 判断：第 16、17、19 条的分歧已经写进样例和脚本，合并引擎时要连样例一起改。

## 3 画图引擎的三个分叉

### 3.1 文件对照

| 文件 | `sub/scripts/` | `bid/scripts/figure/` | `layer/scripts/` | 差异 |
|---|---|---|---|---|
| `gen-figure.mjs` | 有 | 有 | 无 | 相同 |
| `render-figures.mjs` | 有 | 有 | 无 | 相同 |
| `lib/definition-check.mjs` | 有 | 有 | 无 | 相同 |
| `lib/grid-engine.mjs` | 有 | 有 | 无 | 相同 |
| `lib/html-kit.mjs` | 有 | 有 | 无 | 相同 |
| `lib/launch-browser.mjs` | 有 | 有 | 无 | 相同 |
| `lib/text-metrics.mjs` | 有 | 有 | 无 | 相同 |
| `lib/grid-figures.mjs` | 504 行 | 580 行 | 无 | 6 处，见 3.2 |
| `lib/sequence-figure.mjs` | 399 行 | 399 行 | 无 | 2 处，见 3.2 |
| `gen-layers.mjs` | 无 | 有 | 有 | 3 处，见 3.3 |
| `check-layers.mjs` | 无 | 有 | 有 | 相同 |
| `gen-composition.mjs` | 无 | 有 | 无 | 只有投标有 |

- 引擎以外也用 `lib/launch-browser.mjs` 的：`bid/scripts/figure/gen-composition.mjs:25`、`bid/scripts/schedule/gen_gantt.mjs:19`、导出脚本:21、`sub/scripts/html-to-pdf.mjs`。
- 运行验证：分系统的引擎重新生成它的 5 个样例，与随附的 HTML 逐字节相同。

### 3.2 分系统与投标：2 个文件，8 处，2 种行为

`lib/grid-figures.mjs`：

1. 第 35 行注释从“一张图的节点数”改成“一张图的节点数与活动图菱形数”。
2. 投标第 37 行新增常量 `ACTIVITY_DIAMOND_LIMIT = 5`。
3. 投标第 69 行：活动图没有别的错误时，调用菱形检查。
4. 投标第 72-145 行新增 `checkActivityDiamonds`。
   - 报错：菱形入边、出边都不超过 1 条；纯合并菱形接纯合并菱形；纯合并菱形接终态；两进一出的纯合并菱形接动作框；合并接判定且总边数不超过 4；三个菱形首尾相接。
   - 告警：一个菱形超过 4 条边；三条以上汇入后接动作框；合并接判定且总边数超过 4；全图菱形超过 5 个。
5. 分系统第 284 行、投标第 360 行：投标给动作名加粗。
6. 分系统第 288 行、投标第 364 行：投标给状态名加粗。

`lib/sequence-figure.mjs`：

7. 第 149 行：投标给参与者名加粗。
8. 第 204 行：投标按粗体量参与者名的宽度。

意图：

- 菱形检查对应投标的“反满屏空菱形红线”（`bid/references/diagrams-and-visio.md:25-30`）。规定里写明“`gen-figure.mjs` 已内置硬拦截与告警”（`bid/references/diagrams-and-visio.md:25`）。
- 加粗对应转 Visio 时主文字加粗（`bid/references/diagrams-and-visio.md:117`）。导出脚本本来就把这五种图的 `.t15` 主文字加粗（导出脚本:204-205、377），投标副本让网页和 PNG 也一样。
- 分系统的规定也写“名称用粗体”（`sub/references/figures.md:56`）。分系统的脚本只给类名、组件名、数据库名、角色名加粗（`sub/scripts/lib/grid-figures.mjs:295-308`），动作、状态、参与者没有加粗。

运行验证：

- 投标副本处理分系统的 5 个样例：活动图被菱形检查拒绝；类图输出相同；状态图只差加粗。

### 3.3 层次框图与投标副本：1 个文件，3 处，1 种行为

- `gen-layers.mjs:231`（`.atom`）、`:237`（`.cylinder`）、`:247`（`.side-box`）：投标副本加 `font-weight: 700`，层次框图版是常规字重。
- `check-layers.mjs` 两份相同。
- 两份 `gen-layers.mjs:7` 都指向 `../references/rules.md`。这个相对路径只在层次框图技能里存在。
- 意图：导出脚本把这三类文字强制加粗（导出脚本:676-698、731-743），投标副本让网页和 PNG 与 Visio 一致。层次框图技能里没有关于字重的规定，查过 `layer/` 全部文件。
- 运行验证：两份 `gen-layers.mjs` 用同一个定义生成，统计相同，HTML 只差这 3 行；两份 `check-layers.mjs` 都报“出图检查：没有问题”。

### 3.4 分系统与层次框图：没有同名文件，有三处同源做法

1. 找 Playwright。两边顺序相同：环境变量、当前目录、当前目录下一级子目录（`layer/scripts/check-layers.mjs:36-54`；`sub/scripts/lib/launch-browser.mjs:60-72`）。
   - 环境变量名不同：`LAYER_PLAYWRIGHT_DIR`、`LAYER_BROWSER_CHANNEL`（`check-layers.mjs:8-12、38、57`）；`FIGURE_PLAYWRIGHT_DIR`、`FIGURE_BROWSER_CHANNEL`（`launch-browser.mjs:17-18`）。
   - 找不到时，`check-layers.mjs` 在顶层抛错，没有接住，打出整段堆栈（`check-layers.mjs:53、57`）。`launch-browser.mjs` 写明找过哪里、怎样安装（`launch-browser.mjs:42-54`）。
   - 浏览器起不来时，`launch-browser.mjs` 给出中文说明（`launch-browser.mjs:81-85`），`check-layers.mjs` 没有。
   - 运行验证：只设 `FIGURE_PLAYWRIGHT_DIR` 时，`check-layers.mjs` 找不到 Playwright，打出未捕获的错误堆栈。
2. 拼对照图。`check-layers.mjs` 每张 2 列、6 格、宽 2400（`check-layers.mjs:28-30、133-150`）。`render-figures.mjs --sheet` 每张 2 列、4 到 6 格、宽 2400（`sub/scripts/render-figures.mjs:28-31、39-49、200-212`）。软件文档另有 Python 写的 `spd/scripts/contact_sheet.py`，要 Pillow（`contact_sheet.py:9`），每页 4 张（`contact_sheet.py:1-4`）。
3. 估文字宽度。HTML+CSS 引擎用苹方字宽表，再乘 1.03（`sub/scripts/lib/text-metrics.mjs:2-5、23-26`）。组成图和甘特图各有一套估法（`bid/scripts/figure/gen-composition.mjs:92-114`；`bid/scripts/schedule/gen_gantt.mjs:85-100`）。层次框图不估，交给浏览器排版，再由 `check-layers.mjs` 量。

另有两处同类做法不在这三份引擎里：

- `um/scripts/shot.mjs:34-45` 只在 `SHOT_PLAYWRIGHT_DIR` 或当前目录一处找。
- `spd/scripts/diagram-page.mjs:13-36` 用 `PLAYWRIGHT_CORE` 指包的路径，用 `CHROME_PATH` 指浏览器程序。

判断：
- 判断：三份引擎真正分叉的只有两种行为：活动图菱形检查、名称加粗。其余是同一份代码的拷贝。按 `AGENTS.md:48` 取投标副本，就能合成一份。
- 判断：层次框图脚本与 UML 引擎是两套独立的代码。合并时要统一的是外围：找 Playwright、拼对照图、估字宽。

## 4 引擎的结构

### 4.1 各文件做什么

HTML+CSS 引擎（`sub/scripts/`；投标副本只差第 3.2 节那几处）：

- `gen-figure.mjs`（102 行）：命令入口。
  - 读一个 JSON 文件，或一个目录里的全部 JSON（`gen-figure.mjs:26-35`）。
  - 按 `type` 分派（`:19、53-55`）。
  - 先检查定义（`:57-58`），有错误就不生成这张图（`:59-61`）。
  - 没有错误就渲染，写出单文件 HTML（`:64、69`），再打印告警（`:74`）。
  - 参数不对退出码 2，有图失败退出码 1（`:78-102`）。
- `render-figures.mjs`（221 行）：用浏览器打开每个 HTML，量 DOM 做自检，截 PNG（`:56-153`）；可以拼对照图（`:200-212`）。页面里没有 `.figure` 就报问题（`:57-58`）。
- `lib/definition-check.mjs`（181 行）：检查定义的通用工具：问题清单、字段路径、多余字段、字符串、枚举、正整数、布尔、数组、id（`:10-169`）。
- `lib/sequence-figure.mjs`（399 行）：时序图。检查在 `:45-146`，渲染在 `:201-378`。按参与者分列、按消息分行，不走网格引擎。
- `lib/grid-figures.mjs`（504 行）：活动、状态、类、组件四种网格图（`:12`）。检查在 `:55-276`；量节点尺寸在 `:277-311`；转成引擎的输入在 `:346`；渲染在 `:405-475`；单个节点的 HTML 在 `:482-504`。
- `lib/grid-engine.mjs`（1373 行）：网格布局（文件头 `:1-11`）。主要函数：建网格（`:141`）、估坐标（`:193`）、走线（`:218`，最短路在 `:266`）、分轨（`:579`）、算几何（`:756`）、放文字（`:1036`）。放不下时加宽通道重排，最多 6 轮（`:13-37、107-134`）。
- `lib/html-kit.mjs`（260 行）：图元。页面 CSS（`:32-57`）、横竖线（`:85-106`）、斜线（`:117-120`）、折线（`:129`）、实心三角（`:156-165`）、各种线端（`:176-210`）、文字行（`:212-215`）、圆柱（`:227-232`）、整页（`:244-260`）。
- `lib/text-metrics.mjs`（77 行）：按苹方的字宽估文字宽度，宁大勿小（`:2-5、26`），并按字数折行。
- `lib/launch-browser.mjs`（86 行）：找 Playwright，启动本机浏览器（`:60-86`）。

其他出图脚本：

- `layer/scripts/gen-layers.mjs`（334 行）：层次框图。把 JSON 直接拼成 flex 与 grid 布局的 HTML，不用引擎（`:204-274`）。生成时检查数量与命名（`:288-334`）。
- `layer/scripts/check-layers.mjs`（156 行）：打开层次框图，逐张量溢出、换行、贴边、对齐，截 PNG，拼对照图（`:2-14`）。
- `bid/scripts/figure/gen-composition.mjs`（1642 行）：组成图。自己算布局（两级 `:377`，三级 `:659`），输出内嵌 SVG 的 HTML（`:1258-1354`），再开浏览器量几何并截图（`:1364-1614`）。
- `bid/scripts/schedule/gen_gantt.mjs`（1129 行）：甘特图。输出内嵌 SVG 的 HTML（`:208-884`），再开浏览器量几何并截图（`:946-1090`）。
- 软件文档：图源是模板 HTML 里的 Mermaid 文本（`spd/assets/diagram-template.html:10`）；样式只来自 `diagram.js` 与 `diagram.css`（`spd/references/diagrams.md:11`）；`render.mjs` 截图（`spd/scripts/render.mjs:27、38`）；`diagram-page.mjs` 找 Playwright、等 Mermaid 画完（`spd/scripts/diagram-page.mjs:17-36、70-80`）；`check-diagram-text.mjs` 查英文。

### 4.2 定义怎样变成 HTML（HTML+CSS 引擎）

1. `gen-figure.mjs` 读 JSON，按 `type` 选检查与渲染（`gen-figure.mjs:43-76`）。
2. 检查字段、取值、节点数、每行字数；有错误这张图就不生成（`gen-figure.mjs:57-61`）。
3. 网格图：
   - `measureNode` 用 `text-metrics.mjs` 算每个节点的宽高（`grid-figures.mjs:277-311`）。
   - `buildModel` 把节点、连线、分组、泳道转成引擎的输入（`grid-figures.mjs:346`）。
   - `layoutGrid` 算出各行各列的位置、每条线的折点、每个标签的位置（`grid-engine.mjs:107-134`）。
   - `renderGridFigure` 用 `html-kit.mjs` 的图元拼出绝对定位的 div（`grid-figures.mjs:405-475`）。
4. 时序图：`renderSequence` 按参与者分列、按消息分行，直接拼出 div（`sequence-figure.mjs:201-378`）。
5. `pageHtml` 包成单文件页面，最外层是 `<div class="figure" data-type="…">`（`html-kit.mjs:244-260`）。
6. `render-figures.mjs` 打开页面，量 DOM，截 PNG（`render-figures.mjs:56-153、178-182`）。

### 4.3 加一种新图要动哪些地方

按现有代码，图的种类登记在这些地方：

- 种类表：`gen-figure.mjs:19`；分派在 `:53-64`。
- 网格类的登记：`grid-figures.mjs:12`（种类）、`:20-25`（节点种类）、`:28-33`（布局选项）、`:36`（节点上限）、`:40-47`（类图关系）。
- 节点外形：`measureNode`（`grid-figures.mjs:277-311`）与 `nodeHtml`（`:482-504`）。
- 线型与线端：`edgeStyle`（`grid-figures.mjs:330-338`）；图元在 `html-kit.mjs:176-210`。
- 线落在节点边上的算法：`boundaryAt` 只认菱形、圆、圆柱、矩形（`grid-engine.mjs:1006-1026`）。新外形要在这里加。
- 自检：`render-figures.mjs` 按 `.node`、`.lbl`、`.ttl`、`.ln`、`.ah`、`.sl`、`.tl` 这些类名量（`render-figures.mjs:71-129`）。新图元要用它认得的类名。
- 转 Visio：导出脚本按类名和样式特征还原形状（导出脚本:309-401）。新外形不登记，转出来就会丢掉或画错。
- 说明与样例：`sub/references/figure-definition.md` 每种图一节；`sub/assets/examples/` 每种图一组。

判断：
- 判断：加一种图至少要同时改定义检查、渲染、自检、导出四处。导出的第 1 步归哪个技能还没定（`AGENTS.md:56`）。

### 4.4 导出脚本在用的 HTML 结构（只列图这一侧）

导出脚本先选模式（导出脚本:1266-1274）：

- 页面里有 `.diagram svg`，或者有任何 `svg`：走 SVG 模式（`:1267、1272`）。
- 没有 `svg`、有 `.figure`：走 css-figure 模式（`:1268、1271`）。
- 两样都没有、有 `.diagram`：走层次框图模式（`:1269、1273`）。
- 都没有就报错（`:1274`）。
- 每种模式只取页面里第一个匹配的容器（`querySelector`，`:1267-1269`）。

**HTML+CSS 引擎的五种 UML 图：css-figure 模式**

- 根：`<div class="figure" data-type="类型">`（`sub/scripts/lib/html-kit.mjs:254`）。`data-type` 是 activity、sequence、state、component、class 时，主文字一律加粗（导出脚本:203-205）。
- 遍历：只看根的直接子元素。根下只有一个没有 class、没有 `data-edge` 的 div 时，钻进这一层（导出脚本:196-202）。
  - 时序图总有这一层包装（`sequence-figure.mjs:375`）。
  - 网格图只在标签越出图框时才加这一层（`grid-figures.mjs:473`）。
- 线段 `.ln`（导出脚本:233）：
  - `.dh`、`.dv` 是虚线（`:235`；出自 `html-kit.mjs:85-106`）。
  - `.ll` 是时序图的生命线（`:236、246-248`）。
  - `.fold` 是注释框的折角（`:237、242-244`）。
  - `data-edge` 相同的几段合成一条线（`:234、250-252`）。没有 `data-edge` 的短线当作零件，如空心三角的底边（`:253-254`）。
- `data-edge` 的取值约定：
  - `g-<分组 id>`：分组框的四条边（`grid-figures.mjs:411-416`）。
  - `lane-head`、`lane-<x>`：泳道的表头线和分隔线（`grid-figures.mjs:419-420`）。
  - `f<n>`、`f<n>t`、`f<n>s`：时序片段的外框、标签框、分隔虚线（`sequence-figure.mjs:339-346`）。
  - `m<n>`：时序消息（`sequence-figure.mjs:292`）。
  - 连线的 id：网格图的连线（`grid-figures.mjs:447`）。
  - 导出脚本按前缀分开处理：`g-` 和 `f<数字>` 的四段合成透明矩形（导出脚本:415-425）；`lane-` 和 `f<数字>t`、`f<数字>s` 当普通线（`:428-436`）；其余拼成连线、配上箭头（`:437-449`）。
- 实心三角 `.ah`：方向从四边边框的宽度和颜色推出来（导出脚本:259-281）。两个背靠背的 `.ah` 认成实心菱形。
- 斜线 `.sl`：从内联样式读 `width`、`left`、`top` 和 `rotate(…rad)`（导出脚本:283-296）。几条斜线认成空心菱形、空心三角或开口箭头。
- 圆柱：`.node.cyl` 加顶面 `.cap`，合成一个圆柱（导出脚本:207-221、347-370；出自 `html-kit.mjs:227-232`）。
- 节点 `.node`（导出脚本:309-401）：
  - `.dot` 是起点（`:312`）；子元素 `> .dot` 是终点（`:320`）。
  - 上边框为 none、第一个子元素带 `rotate(45deg)` 的是菱形（`:336-337`）。
  - 圆角取自 `border-radius`（`:372-376`）。
  - `.note` 是注释框（`:377、397`）。
  - 带上边框的内层 div 是分格，如类的属性格（`:378-395`）；`.tl` 文字行不算分格（`:379`）。
- 标签 `.lbl`（白底）和标题 `.ttl`（导出脚本:403-409）。
- 主文字 `.t15`（导出脚本:204）。
- 这个模式把形状的线和底写死成黑白（导出脚本:243、247、423、447 等）。

**层次框图：层次框图模式**

- 页面有标题、导航、多个 `section`，每张图一个 `.diagram`（`layer/scripts/gen-layers.mjs:190、252-274`）。
- 导出脚本只取第一个 `.diagram`（导出脚本:1269），递归遍历其中元素（`:665-771`），跳过不可见的元素（`:667`）。
- 用到的类名：
  - `.cylinder` 和它的 `::before` 顶面（导出脚本:676-698；`gen-layers.mjs:235-239`）。
  - `.layer-name`，只画实际有边框的一侧（导出脚本:701-728；`gen-layers.mjs:220-222`）。
  - `.atom`、`.side-box`，文字加粗（导出脚本:731-743）。
  - `.support`、`.zone-name`，只取文字（导出脚本:745-748）。
  - 其他四边都有边框的元素当容器框，如 `.layer`、`.zone`；虚线、圆角、底色照计算样式（导出脚本:750-766）。
- `.diagram` 以外的标题、导航、说明都不导出。

**组成图、甘特图：SVG 模式**

- 两者都输出 `<div class="diagram" id="…">`，里面内嵌一个 `<svg>`（`bid/scripts/figure/gen-composition.mjs:1318-1354`；`bid/scripts/schedule/gen_gantt.mjs:847-884`）。
- SVG 模式用的是 SVG 自身：
  - 坐标经 `getScreenCTM` 换算（导出脚本:789）。
  - 线端从 marker 推断类型（`:793-830`）。
  - `fill`、`stroke`、`stroke-width`、`stroke-dasharray`（`:832-847、1232-1237`）。
  - `use` 与 `symbol` 展开；`text` 与 `foreignObject` 取文字（`:1242-1243`）；`viewBox`（`:1256`）。
- 组成图的规定要求 SVG 扁平，不用 transform、use、clipPath、filter、writing-mode（`bid/references/diagrams-and-visio.md:87`）。

**Mermaid 图：SVG 模式**

- 模板是 `<div class="diagram"><pre class="mermaid">`，渲染后的 svg 在 `pre` 里（`spd/assets/diagram-template.html:10`）。
- 导出脚本按 marker 的 id 认线端，登记了 Mermaid 的各种 id（导出脚本:39-65），并去掉 `mermaid-<数字>` 前缀（`:794`）。
- 导出脚本打开页面后只等 load 和字体（导出脚本:1390-1391），不等 Mermaid 画完的信号 `body.dataset.rendered`（`spd/assets/diagram.js:46`）。
- 软件文档自己另有 `spd/scripts/visio/export-svg.mjs`（`spd/references/diagrams.md:139-144`），本清点没有比较。

**投标的部署架构图：SVG 模式**

- 手写 SVG。导出脚本的文件头把它列为 SVG 模式的对象（导出脚本:12）。没有固定的页面结构。

**界面原型、手册截图：不导出**

- 只有 PNG。`ui-` 开头的图免于转 Visio（`bid/references/chapter-subsystem.md:50`）。

同样的结构也被自检脚本用：

- `render-figures.mjs` 要求 `.figure`，并按 `.node`、`.lbl`、`.ttl`、`.ln`、`.ah`、`.sl`、`.tl` 量（`sub/scripts/render-figures.mjs:57-58、71-129`）。
- `check-layers.mjs` 按 `.diagram` 的 id 逐张截图（`layer/scripts/check-layers.mjs:65`）。
- 组成图、甘特图截 `.diagram`（`gen-composition.mjs:1604`；`gen_gantt.mjs:1090`）。
- 软件文档截 `.diagram pre.mermaid > svg`（`spd/scripts/render.mjs:38`）。

判断：
- 判断：这些类名和 `data-edge` 的约定，是引擎与导出脚本之间没有写下来的接口。压平成 SVG 这一步若跟出图脚本放在一起，两边的改动能在一个技能里同步。
- 判断：导出只取第一个容器，所以“一个 HTML 一张图”是转 Visio 的前提。层次框图的多图页面只会导出第一张。
- 判断：`.figure` 页面里只要出现一个 `svg`，整页就改走 SVG 模式，原来的 div 全被忽略。给 HTML+CSS 引擎加人形、椭圆时，不能用内嵌 SVG 画。

## 5 用例图和部署图

### 5.1 软件文档怎样画用例图

规定（`spd/references/diagrams.md:50-56`）：

- 用 `usecase-beta`，`direction LR`；参与者在右侧更清楚时用 `RL`（`:52`）。
- 参与者用 `actor`；外部系统也用 `actor`，加 «system»（`:53`）。
- 系统边界用 `systemBoundary`，用例写在里面（`:54`）。
- 关系有关联、包含、扩展、泛化（`:55`）。
- 标签换行要用反引号字符串（`:56`）。
- 椭圆里每行约 9 字（`:127`）；一张图约 12 个用例（`:126`）。
- 转 Visio 后人形是独立形状，连到人形的线不粘连（`:150`）。

样例 `spd/assets/examples/usecase.html`：

- 参与者 4 个，其中一个是带 «system» 的外部系统（`:13-16`）。
- 系统边界一个，里面 9 个用例（`:17-27`）。
- 角色泛化（`:28-29`）、关联（`:30-35`）、包含（`:36-38`）、扩展（`:39`）、外部系统的关联（`:40`）。

运行验证（看过渲染出的 PNG，1004×770）：

- 参与者是人形；外部系统也是人形，名字下有 «system»。
- 用例是椭圆。
- 系统边界是浅灰底的矩形，标题在上方居中。
- 泛化是空心三角。
- 包含、扩展是虚线，带箭头和标签。
- 连线是曲线。

### 5.2 软件文档怎样画部署图

规定（`spd/references/diagrams.md:99-104`）：

- 默认 `flowchart LR`；运行节点只有两三个时改 TB（`:101-102`）。
- TB 下不在子图里再套子图，因为内层框会超出外层框（`:102`）。
- 运行节点用 `subgraph`，标题写 «device» 或 «execution environment»（`:103`）。
- 节点里的部件首行写 «component»；数据库用圆柱（`:103`）。
- 子图左右顺序与声明顺序相反（`:104`）。

样例 `spd/assets/examples/deployment.html`：

- 子图 5 个：浏览器、采集主机、服务器、被监控软件所在主机、编译环境（`:12-31`）。
- 连线（`:32-40`）：带箭头的实线、不带箭头的实线、虚线，线上写协议或交换的内容。

运行验证（看过渲染出的 PNG，1000×722）：

- 子图是灰底矩形，标题在上。
- 部件是方框，首行 «component»；数据库是圆柱。
- 连线有带箭头的实线、不带箭头的实线和虚线，线上有标签。
- 没有立体节点；样例里没有子图套子图。

### 5.3 投标和分系统怎样画部署图

- 投标：部署架构图分本地和云上两种（`bid/references/chapter-overall-and-perf.md:26-33`）。
  - 实线表示在线网络，虚线表示离线介质导出，虚线框专用于外部边界（`bid/references/diagrams-and-visio.md:10`）。
  - 云上图区分交付组件与复用的云组件；镜像仓库不画 Dockerfile（同上）。
  - 转 Visio 支持立体部署节点的斜侧面（`bid/references/diagrams-and-visio.md:116`；`bid/scripts/visio/html_to_vsdx.py:397`）。
  - 没有出图脚本，也没有样例。
- 分系统：运行节点画成分组，构造型写 device 或 execution environment，部件是 component 节点（`sub/references/figure-definition.md:294`）。

### 5.4 HTML+CSS 引擎现有的、能借用的

- 组件图的节点种类：component、actor、database、external（`sub/scripts/lib/grid-figures.mjs:24`）。
- 节点外形只有圆（起点、终点）、菱形、圆角框、方框、圆柱（`grid-figures.mjs:277-311`）。
- 角色画成方框，第一行 «actor»，下面是名字（`grid-figures.mjs:305-308`）。
- 分组框是实线矩形，标题在左上角、粗体（`grid-figures.mjs:410-417、422-423`）；标题可带构造型（`grid-figures.mjs:375`）。
- 分组的限制（`grid-figures.mjs:154-216`；`sub/references/figure-definition.md:266`）：
  - 最多套一层（`:197`）。
  - 框的范围里不能有非成员节点（`:201`）。
  - 分组之间不能交叠（`:207`）。
  - 一个成员只归一个分组（`:180`）。
- 连线两端必须是节点（`grid-figures.mjs:133`）。
- 组件图的线：实线配实心箭头，虚线配开口箭头（`grid-figures.mjs:330-338`）；箭头可以在终点、起点、两端，或不画（`bid/references/diagrams-and-visio.md:59`）。
- 一格只放一个节点，不能跨行跨列（`sub/references/figure-definition.md:146、324`）。
- 组件图节点 16 个以内、4 列以内（`sub/references/figure-definition.md:305`）；图宽 1100 以内（`:300`）。
- 每行不超过 12 字（`grid-figures.mjs:37`）。

### 5.5 画用例图还缺什么

1. 没有椭圆。节点外形里没有（`grid-figures.mjs:277-311`），线的落点算法里也没有（`grid-engine.mjs:1006-1026`）。
2. 没有人形。角色是方框（`grid-figures.mjs:305-308`）。
3. 组件图里没有泛化线。空心三角只在类图的关系里（`grid-figures.mjs:40-47`）。
4. 线型与箭头绑在一起（`grid-figures.mjs:330-338`）。包含、扩展按 UML 是虚线开口箭头，能画；关联用不带箭头的实线，能画。虚线配实心箭头、实线配开口箭头这样的组合画不出。
5. 系统边界只能借分组框。分组框的标题在左上角（`grid-figures.mjs:422-423`）；Mermaid 样例的边界标题在上方居中（运行验证）。
6. 每行字数只有一个上限 12（`grid-figures.mjs:37`）。软件文档要求椭圆里约 9 字（`spd/references/diagrams.md:127`）。
7. 自检和导出都不认识椭圆和人形。`render-figures.mjs` 按类名量（`render-figures.mjs:71、98-100`）；导出脚本按边框、圆角、`.dot`、45 度旋转等特征还原形状（导出脚本:309-401）。
8. 用内嵌 SVG 画人形或椭圆，导出脚本会整页改走 SVG 模式（导出脚本:1267、1271-1272）。

### 5.6 画部署图还缺什么

1. 没有立体节点（`grid-figures.mjs:277-311`）。投标的部署图和转 Visio 都有这种形状（`bid/references/diagrams-and-visio.md:116`；`bid/scripts/visio/html_to_vsdx.py:397`）。
2. 分组最多套一层，是检查卡住的（`grid-figures.mjs:197`）。引擎的网格本身按任意深度处理分组（`grid-engine.mjs:170-172、517-541、795`）。
3. 分组框只有实线（`grid-figures.mjs:410-417`）。投标要用虚线框表示外部边界（`bid/references/diagrams-and-visio.md:10`）。
4. 线不能连在分组框上（`grid-figures.mjs:133`）。在引擎里运行节点就是分组框，所以连不到运行节点上。
5. 线型与箭头绑在一起（`grid-figures.mjs:330-338`）。
6. 一格一个节点（`sub/references/figure-definition.md:324`），没有总线一类的长横线。
7. 节点 16 个、4 列、图宽 1100 的上限（`sub/references/figure-definition.md:300、305`）。
8. «artifact» 只能写成方框上的构造型文字，没有制品的外形（`grid-figures.mjs:305-308`；构造型表见 `bid/references/diagrams-and-visio.md:24`）。

判断：
- 判断：补用例图至少要加两种外形（椭圆、人形）和一种关系（泛化），还要让边界框的标题能放在上方居中。
- 判断：补部署图至少要放开分组的嵌套层数、加虚线框、允许线连到分组框。要不要立体节点，取决于是否沿用投标的画法。
- 判断：每加一种外形，自检和导出都要跟着认它（第 4.3 节）。

## 6 黑白灰以外的颜色

### 6.1 用到的（3 处）

1. 红色 `#E02424`：手册截图上的标注框、标签字和箭头（`um/scripts/shot.mjs:28`；用在 `:115、138、151、157`）。标签字另有白色描边（`:161-163`）。用途：在截图上指出要操作的地方。
2. 浅黄 `#fffbe6`：Mermaid 时序图注释框的底色（`spd/assets/diagram.js:30`）。规定里写明“时序图的注释框是浅黄底”（`spd/references/diagrams.md:11`）。注释框边框是灰色 `#999999`（`spd/assets/diagram.js:31`）。规定没有写为什么用浅黄。
3. 红字 `#c00`：层次框图检查生成的对照图里，每张图的图 id（`layer/scripts/check-layers.mjs:139、144`；投标副本同样）。对照图供目视检查（`check-layers.mjs:3-4`），不进文档。

### 6.2 不算用法的

- 转 Visio 的颜色名对照表：`bid/scripts/visio/html_to_vsdx.py:32-34`、`spd/scripts/visio/html_to_vsdx.py:38-40`。这是解析颜色名用的。
- 投标排期规定里的“绿色、黄色、橙色、红色”是预警表里的文字（`bid/references/chapter-schedule.md:68`），不是图的颜色。

### 6.3 灰色的用法

- 甘特图：57 个颜色值全是灰（`bid/scripts/schedule/gen_gantt.mjs:373-704`）。关键路径深灰 `#222222`，非关键浅灰 `#d8d8d8`（`:593、597`）。
- Mermaid 主题：线 `#333333`，节点底 `#f5f5f5`、`#fafafa`，分组底 `#fafafa`（`spd/assets/diagram.js:13-32`）；页面标题 `#555555`（`spd/assets/diagram.css:14`）。
- 对照图：`render-figures.mjs` 边框 `#999`、图名底 `#eee`（`sub/scripts/render-figures.mjs:206-208`）；`check-layers.mjs` 图名底 `#e6e6e6`（`:144`）；`contact_sheet.py` 外框 `#cccccc`（`spd/scripts/contact_sheet.py:55`）。
- 只用黑白的：HTML+CSS 引擎（`sub/scripts/lib/html-kit.mjs:34-56`）、层次框图（`layer/scripts/gen-layers.mjs:206-246`）、组成图（`bid/scripts/figure/gen-composition.mjs:1278-1342`）。

### 6.4 颜色到了导出时

- css-figure 模式把形状的线和底写死成黑白（导出脚本:243、247、423、447 等）；文字颜色取计算样式（导出脚本:86-178）。
- 层次框图模式取计算样式里的边框色和底色（导出脚本:683-684、734-735、756-757）。
- SVG 模式保留 `fill` 和 `stroke`（导出脚本:832-847、1232-1237）。

判断：
- 判断：`AGENTS.md:40` 要求“用户指明颜色时才用颜色”。HTML+CSS 引擎、层次框图、组成图现在都没有着色的参数；HTML+CSS 引擎的图就算加了颜色，css-figure 模式导出时也会丢掉。
- 判断：手册截图的红色是这类图本来的用途。它算不算“默认黑白”的例外，要定一下。

## 7 图里文字的检查

### 7.1 英文放行词表

两张表：

- HTML+CSS 引擎：33 个词（`sub/scripts/render-figures.mjs:34-37`；投标副本相同）。规定里抄了一份（`sub/references/figure-definition.md:51`）。
- 软件文档：56 个词（`spd/scripts/check-diagram-text.mjs:13-19`），另放行 XQ 开头的词（`:52`）。

比较：

- 两表共有的 22 个：TCP、UDP、DDS、CRC、ID、C、C++、JSON、Word、Excel、LSB、MSB、BCD、IP、IPv4、IPv6、HTTP、QoS、CSV、alt、opt、loop。
- 只在 HTML+CSS 引擎表里的 11 个：IDL、XML、CPU、Java、PNG、SVG、PDF、ICD、GJB438、UML、HTTPS。
- 只在软件文档表里的 34 个：actor、system、component、device、execution、environment、enumeration、abstract、include、extend、interface、package、derived、generated、break、par、else、end、Linux、Windows、x86_64、aarch64、Chrome、Edge、XQ、N、docx、xlsx、zip、ZIP、MB、Ctrl、Enter、K。

追加：

- 两边都能用 `--allow` 在本次运行里追加（`sub/scripts/render-figures.mjs:39-49`；`sub/references/figure-definition.md:53`；`spd/SKILL.md:65`）。
- 软件文档的正文检查另有一张表（`spd/scripts/check_docs.py:43`），不查图。

### 7.2 怎样认英文

- HTML+CSS 引擎：先去掉 «…» 里的构造型，再用 `/[A-Za-z][A-Za-z0-9_]*(?:\+\+|#)?/g` 找词（`sub/scripts/render-figures.mjs:148-151`）。构造型因此不用放行。
- 软件文档：查 `.diagram svg` 里的 `text` 与 `foreignObject`（`spd/scripts/check-diagram-text.mjs:44-47`），用 `/[A-Za-z][A-Za-z0-9_+]*(?:[./-][A-Za-z0-9_+]+)*/g` 找词（`:50`），带点、斜杠、短横的一串算一个词。构造型不去掉，所以 actor、system 等要放行。
- 运行验证：软件文档的活动图和类图样例都报出“Model”，2 张图不通过。

### 7.3 别的文字检查

- 每行字数：网格图每行 12 字（`sub/scripts/lib/grid-figures.mjs:37`，检查从 `:238` 起）；时序图也是 12 字（`sub/scripts/lib/sequence-figure.mjs:37、136`）；层次框图的框名 5 到 10 字（`layer/scripts/gen-layers.mjs:28`）。
- 标记词：层次框图里的“自动”“智能”“推导”报“需留意”（`layer/scripts/gen-layers.mjs:29`；`layer/references/rules.md:86`）。
- 禁用词也查图：投标把全书禁用词用在图的 JSON 上（`bid/scripts/assembly/check_bid.py:456-460`）。
  - 只查 title、name、text、label、guard、note、activity、attributes 这几个字段（`check_bid.py:115、164-178`）。
  - 层次框图的 atoms、sources、support 和组成图的 root、modules 都不在其中，不查。
- 构造型：投标查节点的构造型不能是中文（`check_bid.py:452-455`）。
- 图种：投标需求章不许用时序图（`check_bid.py:450-451`）。
- 甘特图：HTML 里出现“旬”“春节”就报错停下；没有放开里程碑时，“里程碑”和 M1 到 M9 也报错（`bid/scripts/schedule/gen_gantt.mjs:914-926`）。排期 JSON 里不许出现 GJB、GB/T 标准号（`bid/scripts/schedule/check_schedule.py:39、350-351`）。
- 图源标题：软件文档查图源标题不带图号（`spd/scripts/check_docs.py:138-140`），不许写 style、init、classDef 等样式（`check_docs.py:47-53、141-146`）。
- 没有查到英文检查的：层次框图（`gen-layers.mjs`、`check-layers.mjs`）、组成图（`gen-composition.mjs`）、甘特图（`gen_gantt.mjs`）。

判断：
- 判断：两张放行表要合成一张。表里混着通用词、行业词和项目词，分法见第 12 节。
- 判断：两种认词办法不同。合并后同一张图在两处会得出不同结论，例如“x86_64”“a.b”这类带点、带短横的串。

## 8 出图和看图的运行环境

### 8.1 都要什么

- Node。脚本都是 ES 模块。
- Playwright 或 playwright-core。都不下载浏览器，用本机 Chrome。
- 软件文档另要 Mermaid 12.3.0（`spd/SKILL.md:83`）；它的对照图脚本要 Python 和 Pillow（`spd/scripts/contact_sheet.py:9`）。
- 运行验证：本次用 Node 24、Python 3.12 和本机 Chrome；playwright-core 和 Mermaid 装在系统临时目录。

### 8.2 四套环境变量

| 一套 | 谁用 | 找包 | 换浏览器 |
|---|---|---|---|
| FIGURE_* | `lib/launch-browser.mjs`；render-figures、html-to-pdf、组成图、甘特图、导出脚本都用它 | `FIGURE_PLAYWRIGHT_DIR`，再找当前目录和下一级子目录（`launch-browser.mjs:60-72`） | `FIGURE_BROWSER_CHANNEL`，缺省 chrome（`:80`） |
| LAYER_* | 两份 `check-layers.mjs` | `LAYER_PLAYWRIGHT_DIR`，再找当前目录和下一级子目录（`check-layers.mjs:36-54`） | `LAYER_BROWSER_CHANNEL`（`:57`） |
| SHOT_* | `um/scripts/shot.mjs` | `SHOT_PLAYWRIGHT_DIR`，缺省当前目录，只找这一处（`shot.mjs:34-45`） | `SHOT_BROWSER_CHANNEL`，缺省 chrome（`:53`）；文件头没提这个变量（`:7`） |
| PLAYWRIGHT_CORE、CHROME_PATH | `spd/scripts/diagram-page.mjs`，render.mjs 用它 | `PLAYWRIGHT_CORE` 指包本身的路径，没设就直接 import（`diagram-page.mjs:17-28`） | `CHROME_PATH` 指浏览器程序，缺省是 macOS 的 Chrome 路径（`:13、31-36`） |

另外，`gen-composition.mjs:27-34` 和 `gen_gantt.mjs:21-28` 在没设 `FIGURE_PLAYWRIGHT_DIR` 时，若系统临时目录或 `/tmp` 下有 `figure-playwright`，就自动指过去。别的脚本不这样做。

### 8.3 装包的说法不一

- 投标：`npm install playwright-core --prefix /tmp/figure-playwright …`，再 `export FIGURE_PLAYWRIGHT_DIR=/tmp/figure-playwright`（`bid/references/diagrams-and-visio.md:36-42`）。
- 分系统：装到系统临时目录下的 `figure-playwright`（`sub/references/figure-definition.md:57-70`）；`launch-browser.mjs` 报错时给出同样的命令（`:44-52`）。
- 层次框图：`npm install playwright-core --cache …`，没有 `--prefix`（`check-layers.mjs:10-11、53`）。
- 手册：在系统临时目录 `npm install playwright-core`（`shot.mjs:6、44`）。
- 软件文档：`npm install mermaid@12.3.0 playwright-core@1.57.0`，再设 `PLAYWRIGHT_CORE`（`spd/SKILL.md:48、83、89`）。只有这里钉了版本。

### 8.4 视口、倍率和等待

| 脚本 | 视口 | 倍率 | 截图前等什么 |
|---|---|---|---|
| `render-figures.mjs` | 1600×1200（`:178`） | 2 | `document.fonts.ready`（`:182`） |
| `check-layers.mjs` | 1400×1000（`:61`） | `--scale`，缺省 2（`:22`） | 固定等 300 毫秒（`:64`） |
| `gen-composition.mjs` | 画布宽加 60（`:1428-1429`） | 2 | `fonts.ready`（`:1433`） |
| `gen_gantt.mjs` | 画布宽加 60（`:946-947`） | 2 | `fonts.ready`（`:951`） |
| `spd/scripts/render.mjs` | 1600×1200（`:27`） | 2 | `body.dataset.rendered`，最长 30 秒（`diagram-page.mjs:14、70-80`） |
| 导出脚本 | 1600×1200（`:1385`） | 2 | load 和 `fonts.ready`（`:1390-1391`） |
| `shot.mjs` | 缺省 1440×900（`:52`） | 缺省 2 | 由写作者的脚本自己等；文件头示例等 1500 毫秒（`:12`），任务书写 800 到 1500 毫秒（`um/references/brief-template.md:81`） |

### 8.5 出图后怎样看

- 都要求亲眼看 PNG：层次框图看对照图（`layer/SKILL.md:86`）；分系统（`sub/references/figures.md:95`）；投标（`bid/references/diagrams-and-visio.md:51`，写的是 `read_file`）；软件文档（`spd/references/diagrams.md:130-132`）；手册（`um/references/brief-template.md:85`）。
- 对照图有三种做法，见第 3.4 节。

### 8.6 不一致与踩过的坑

1. 一个图目录里混放不同的图，两个 UML 脚本都会失败。
   - 运行验证：`gen-figure.mjs` 读投标的样例目录，组成图和排期的 JSON 报“type 取值 undefined 不对”，退出码 1。
   - 运行验证：`render-figures.mjs` 读混放了层次框图、组成图 HTML 的目录，报“页面里没有 .figure”，退出码 1。
   - 投标的规定让各类图进同一个图目录（`bid/references/diagrams-and-visio.md:47-48、69`）。
2. 只设了 FIGURE_* 时，`check-layers.mjs` 找不到 Playwright（第 3.4 节）。
3. 宽度告警线不同：软件文档 1500，HTML+CSS 引擎 1100（`spd/scripts/render.mjs:14`；`sub/scripts/render-figures.mjs:28`）。运行验证：软件文档的时序图样例宽 1388，没有告警。
4. 软件文档不查折算高度。运行验证：按 620 宽折算，活动图样例高 1039，组件图样例约 938，都超过 850。
5. `diagram-page.mjs` 缺省的浏览器路径只适用于 macOS（`spd/scripts/diagram-page.mjs:13`）。
6. 层次框图检查固定等 300 毫秒，不等字体（`check-layers.mjs:64`）。
7. PNG 的命名：`check-layers.mjs` 按图 id 命名（`layer/SKILL.md:87`）；`render-figures.mjs` 与 HTML 同名。

判断：
- 判断：四套环境变量和几种装法应合成一套，合并后的说明只写一种装法。

## 9 截图标注脚本 shot.mjs

`AGENTS.md:26` 已写明：手册的截图标注归画图，是其中一类图。两份用户手册（`AGENTS.md:36`）都要用它。

### 9.1 它是什么

- 文件头：驱动本机 Chrome 打开页面，叠加红框、红字标签与箭头，再按区域裁剪截图（`um/scripts/shot.mjs:2`）。各章截图统一用它，保证标注风格一致（`:3`）。
- 它是函数库，导出四个函数：`launch`（`:52-57`）、`annotate`（`:87-185`）、`clearAnnotations`（`:192-194`）、`capture`（`:203-215`）。
- 写作者在自己的截图脚本里 import 它（`:9-19`）。截图脚本放在工作目录 `work/<代号>/` 下（`um/references/brief-template.md:86`）。
- 文件头的用法示例：启动，打开页面，等 1500 毫秒，标注，截图，清除标注，关浏览器（`:11-19`）。

### 9.2 怎样做

- `launch`：起本机 Chrome，无头（`:48`）；新建上下文，设视口宽高、像素倍数和 `locale: 'zh-CN'`（`:53-55`）。
- 定位（`resolveRect`，`:64-79`）：
  - 目标可以是 Playwright 的 Locator、视口坐标矩形 `{x, y, width, height}`，或它们的数组；数组取外接矩形（`:65-71`）。
  - Locator 取第一个匹配元素的 `boundingBox()`（`:73-74`）。不可见就报错“标注或裁剪的目标不可见，找不到位置”（`:75`）。
  - 画布里在 DOM 中定位不到的东西，直接传矩形（`:22`）。
- `annotate`（`:87-185`）：
  - 每个框按目标矩形向外扩 `padding`（`:91-96`）。
  - 先删掉上一次的标注（`:107`）。
  - 在页面上叠一层 SVG：`position:fixed`，大小等于当前窗口，不接收鼠标，层级取最大值（`:109-113`），挂在 `body` 末尾（`:181`）。
  - 箭头：从起点矩形中心朝终点矩形中心，起止都落在矩形的边上（`:119-132`）；终点再缩回 6 像素（`:136-137`）；末端是实心三角（`:115、140`）。
  - 框：圆角 3，不填充，红线（`:143-153`）。
  - 标签：红字，白色描边垫在字下面（`:155-163`）；放在框的上、下、左、右（`:164-178`）。
- `capture`（`:203-215`）：
  - 不给 `clip` 时截整个视口（`:204-206`）。
  - 给 `clip` 时按其外接矩形加 `padding` 截，超出视口的部分截掉（`:208-214`）。
  - 不截整页长图，没有用 `fullPage`。
- `clearAnnotations` 删掉叠加的 SVG（`:192-194`）。

### 9.3 对运行环境的要求

- Node，脚本是 ES 模块（`:24-25`）。
- playwright 或 playwright-core，装在 `SHOT_PLAYWRIGHT_DIR` 指的目录；没设时在当前工作目录。只找这一处，不找子目录（`:34-45`）。
- 本机 Chrome。环境变量 `SHOT_BROWSER_CHANNEL` 可换通道（`:53`）；文件头只写了用 Chrome，没提这个变量（`:7`）。
- 手册技能要求先在一个页面上试一次，亲眼看过效果（`um/SKILL.md:73`、`:77`）。
- 运行验证：设好 `SHOT_PLAYWRIGHT_DIR` 后，对一个临时页面标注并截图，红框、红字、箭头都正常；`clip` 以外的标注被截掉。

### 9.4 对被截的软件的要求

脚本本身的要求：

- 是能在 Chrome 里打开的网页。文件头的例子是 `http://localhost:<前端端口>/#/...`（`:12`）。没有查到截桌面程序的办法，查过 `um/`。
- 要标的东西能用 Playwright 定位，并且可见（`:73-75`）。画布里的东西要自己给坐标（`:22`）。
- 要标、要截的东西在视口里。标注层只有窗口大（`:111-113`），截图截不到视口以外（`:208-214`）。截不全时加高视口（`um/references/brief-template.md:79`）。

手册技能对软件的要求：

- 截图全部来自真实运行的软件（`um/SKILL.md:8`）。
- 能隔离运行；能同时起多套互不干扰的实例，各有独立的数据库和端口段；能灌入演示数据（`um/SKILL.md:66-69`）。
- 预先处理会露在截图里的开发痕迹，如测试账号名、localhost 地址、一次性令牌（`um/SKILL.md:70-72`）。
- 等数据加载与动画结束再截；画面里不留加载状态、无关的提示气泡（`um/references/brief-template.md:81`）。
- 难走到的状态可以用 `page.route` 改接口返回值来截，但截到的必须是真实界面（`um/references/brief-template.md:87`）。

### 9.5 标注样式哪些可调

调用时可以传的：

- 视口宽高、像素倍数：`launch({ width, height, scale })`，缺省 1440、900、2（`:52`）。
- 框离目标多远：每个框的 `padding`，缺省 4（`:91`）。
- 框上的标签文字：`label`，缺省没有（`:97`）。
- 标签在哪一侧：`label_side`，取上、下、左、右，缺省上（`:98`）。
- 箭头从哪到哪：`arrows` 里的 `from`、`to`（`:103`）。
- 截哪一块、留多少白：`capture` 的 `clip` 和 `padding`，`padding` 缺省 12（`:203`）。
- 浏览器通道：环境变量 `SHOT_BROWSER_CHANNEL`（`:53`）。

写死在脚本里的：

- 颜色 `#E02424`（`:28`）。
- 框：线宽 2，圆角 3，不填充（`:149-152`）。
- 箭头：线宽 2.5（`:139`）；箭头头 7×7（`:115`）；终点缩回 6 像素（`:136-137`）。
- 标签：14 号字，字重 600，字体 PingFang SC、Microsoft YaHei（`:158-160`）；白色描边 3（`:161-163`）。
- 标签与框的距离：左右 6 像素，下方 16 像素，上方 6 像素（`:166-177`）。只有放在上方的标签不会越出页面顶边（`:177`），放在下、左、右的不做这种限制。
- 标签只有一行，不折行，没有底框（`:155-163`）。
- 语言 `zh-CN`（`:54`）。

手册任务书对用法的规定：

- 红框圈出要操作的按钮、菜单项或输入区（`um/references/brief-template.md:75`）。
- 配合操作步骤时，标签写步骤号，与正文一致；说明区域划分时，标签写区域名（`:76`）。
- 表示“单击这里，出现那里”时用箭头（`:77`）。
- 标签放在不挡关键文字的一侧（`:78`）。
- 画布类页面可以放宽视口，详情面板截不全时可以加高（`:79`）。
- 截与说明相关的区域，保留能认出位置的上下文；只有讲整体布局时截整屏（`:80`）。

### 9.6 与界面原型的关系

- 分系统设计和投标的界面原型不用 `shot.mjs`，也不加标注。查过 `sub/` 和 `bid/`，没有引用它。
- 原型截图的视口也是 1440×900、2 倍（`sub/references/prototype.md:34`）。

判断：
- 判断：`shot.mjs` 不出 HTML，不转 Visio，没有自检，只能靠看图。放进画图后，它是唯一一类画在别人页面上的图。
- 判断：文件头写 `<本技能目录>/scripts/shot.mjs`（`:10`），手册任务书写 `<技能目录>/scripts/shot.mjs`（`um/references/brief-template.md:74`）。搬进画图后两处都要改，两份手册都指向画图里的这一份。
- 判断：标注层是 fixed，坐标是标注那一刻算的。标注之后页面若滚动，框会错位。文件头没写这一点。
- 判断：样式全部写死。若手册要换颜色或字号，得先把这些值变成参数。

## 10 界面原型图

### 10.1 怎样做出来

没有出图脚本。`sub/references/prototype.md` 用文字规定做法：

- 画面有三种来源（`:9-13`）：
  1. 现成系统有这项功能：隔离运行系统，灌好演示数据后截图（`:11`）。
  2. 现成系统没有，或画面说法与设计不同：在真实页面上注入或改写元素，克隆已有的控件再改文字（`:12`）。
  3. 没有现成系统：先做能运行的原型页面，再截图（`:13`）。
- 每张图在清单里注明是现有画面还是原型，原型的话哪些元素是改出来的（`:15`）。
- 演示数据：一套场景贯穿全文；时间分散；数字逐个核对；技术参数合乎常识（`:17-22`）。
- 画面上的文字：与文档口径一致；不出现内部英文标识符、调试信息、滚动条、鼠标指针；没有加载状态和开发痕迹（`:24-29`）。
- 截哪一块：要求点名的操作要看得见；只截说明这项功能的那一块；视口固定，如 1440×900，2 倍像素；一项功能选一张（`:31-35`）。
- 截图清单：文件名以 `ui-` 开头，尺寸，所属功能，画面文字，想说明什么，现有还是原型，正文怎样称呼，怎样截的（脚本与参数）（`:37-48`）。
- 重截：只重截列出的图；先备份；清单以外的图逐字节不变（`:50-54`）。

### 10.2 规定在哪

- 分系统设计：
  - `sub/references/prototype.md` 全篇。
  - 图名以“（原型）”结尾，正文说“原型界面”（`sub/references/writing.md:31`）。
  - 每个功能小节至少一张原型（`sub/references/describe.md:150`）。
  - 原型的图后说明写什么（`sub/references/describe.md:198`）。
- 投标：
  - 每个分系统 3～6 张（`bid/references/chapter-subsystem.md:47`；`bid/SKILL.md:77`）。
  - 选哪些界面（`bid/references/chapter-subsystem.md:49`）。
  - 图名 `××界面（原型）`，文件 `ui-*.png`，画面清理（`bid/references/chapter-subsystem.md:50`；`bid/SKILL.md:83`）。
  - 图后说明不谈视觉样式（`bid/references/chapter-subsystem.md:51`）。

### 10.3 检查

- `ui-` 开头的图免查同名 `.html`，也免于转 Visio（`bid/scripts/assembly/check_bid.py:443-445、590`；`bid/references/chapter-subsystem.md:50`）。
- 图名要以“（原型）”结尾（`sub/scripts/check-doc.py:23、77`）。
- 没有查到检查画面内容的脚本，查过 `sub/scripts/` 和 `bid/scripts/`。

判断：
- 判断：原型的规定大半在讲画面从哪来、演示数据、画面上的字，这是取材，不是“怎么画”（`AGENTS.md:40`）。它与手册截图共用的只有“用浏览器开页面、截一块”。
- 判断：来源 1、2 以现成系统为前提，来源 3 不以它为前提。按 `AGENTS.md:38`，三种来源要并列写成由任务决定。

## 11 层次框图的七步与规则

### 11.1 七步（`layer/SKILL.md:18-96`）

1. 定范围（`:20-27`）：
   - 读技术要求或用户给的功能清单，定画几张图、每张对应哪些条款（`:22`）。
   - 读用户自己的绘制规则和样例图，不一致时以用户的为准（`:23`）。
   - 看有没有现成系统可以盘点（`:24`）。
   - 定成稿位置，缺省放在技术要求所在的目录（`:25`）。
2. 盘点（`:29-36`）：没有现成系统时跳过（`:31`）；子代理按代码与文档的区域分组，每个管 2 到 3 张图（`:33`）；提示词照 `references/brief-inventory.md`。
3. 划分界（`:38-46`）：几张图里重复出现的能力和实体，逐项定归属，写成分界表。
4. 起草（`:48-52`）：提示词照 `references/brief-draft.md`；交回定义、依赖表、承接表、延展清单四样（`:52`）。
5. 审计（`:54-76`）：先跑生成脚本看自检，再逐图查六项：依赖、承接、取材、粒度与命名、跨图、层间说明。
6. 出图（`:78-89`）：两条命令（`:81-82`）；用 Read 看对照图（`:86`）；单张图是检查目录里的 `<图 id>.png`，清晰度不够加 `--scale 3`（`:87`）。
7. 汇报（`:91-96`）：成稿位置与分层；延展的框；自己拿的主意；待确认的问题。

另有：

- “改图”一段（`:98-106`）：改定义再重跑第 6 步；分清是单张图的意见还是口径。
- 子代理用 Agent 工具，`model: "opus"`、`effort: "max"`（`:14-16`）。

### 11.2 规则（`layer/references/rules.md`）

- 第 1 节 层序表达依赖（`:7-44`）：八条规则，三个例子。
- 第 2 节 取材（`:46-58`）：框从要求里来；不扩大要求的说法（`:52`）；做法以现有系统为准，没有现成系统时全部按要求推导（`:53`）；跨图归属照分界表（`:58`）。
- 第 3 节 粒度（`:60-79`）。
- 第 4 节 命名（`:81-89`）。
- 第 5 节 层间说明与数据源（`:91-96`）。
- 第 6 节 定义的写法（`:98-136`）。
- 两份提示词模板：`layer/references/brief-inventory.md`、`layer/references/brief-draft.md`。

### 11.3 依赖“单独成技能”的地方

合并进画图时，这些地方要改：

1. 技能头：`name: layer-diagram` 和触发描述（`layer/SKILL.md:1-4`）。
2. 角色：“你是总设计”（`layer/SKILL.md:8`）；规则和模板也按总设计写（`layer/references/rules.md:58`；`layer/references/brief-draft.md:3`；`layer/references/brief-inventory.md:3`）。投标的主会话也叫“总设计”（`bid/SKILL.md:8`）。
3. 自己派子代理，并写死模型和强度（`layer/SKILL.md:14-16`）。`AGENTS.md:37` 说分章交给子代理这套做法写进写作原则。
4. 指向自己目录的链接：
   - `references/rules.md`（`layer/SKILL.md:12`）。
   - `references/brief-inventory.md`（`layer/SKILL.md:33`）、`references/brief-draft.md`（`layer/SKILL.md:50`）。
   - `<技能目录>/scripts/…`（`layer/SKILL.md:81-82`）。
   - `<技能目录>/references/rules.md`（`layer/references/brief-draft.md:9`）。
   - `../references/rules.md`（`layer/scripts/gen-layers.mjs:7`）。
5. 成稿位置的缺省（`layer/SKILL.md:25`）：单独用时放在技术要求旁边；被文档技能调用时由文档技能定。
6. 依据写成“技术要求或用户给的功能清单”（`layer/SKILL.md:22`；`layer/references/brief-inventory.md:15`；`layer/references/brief-draft.md:13`）。`AGENTS.md:38` 要求依据由任务定。
7. 现有系统：盘点一步和多处说法按“有没有现成系统”分情况（`layer/SKILL.md:24、31、94`；`layer/references/rules.md:51、53`；`layer/references/brief-inventory.md:11、36-40`；`layer/references/brief-draft.md:14、38`）。没有现成系统时跳过盘点（`layer/SKILL.md:31`），所以并不以它为前提。
8. 直接面向用户：先把图交给用户定稿再写正文（`layer/SKILL.md:10`）；汇报（`:91-96`）。被调用时这些由文档技能汇总。
9. 环境变量 `LAYER_*`（`layer/scripts/check-layers.mjs:8-12`），与别的出图脚本不同（第 8.2 节）。
10. 调用方的引用：`bid/SKILL.md:66、157-158`；`bid/references/diagrams-and-visio.md:61-69`；`sub/SKILL.md:57`；`sub/references/figures.md:3`；`sub/references/describe.md:29`。合并后都要指向画图。

判断：
- 判断：层次框图技能管的不只是“怎么画”。图是后续文档的目录总纲（`layer/SKILL.md:10`）；第 2 节取材，第 2、3、4 步（盘点、划分界、起草）定的是图里放什么。
- 判断：`AGENTS.md:40` 同时说“画图只管怎么画”和“层次框图的步骤和规则完整保留”，两句放在一起有张力。要先定：七步整个搬进画图，还是取材几步留给调用它的文档技能。
- 判断：第 1 节层序、第 3 节粒度、第 4 节命名、第 6 节定义写法，以及第 6 步出图，属于“怎么画”，放进画图没有疑问。

## 12 只属于某个项目或某个行业的内容

依据：

- `AGENTS.md:39`：技能只写对哪个项目都成立的规定；项目里的叫法和只属于那个项目的词、数据，写在那次任务的基线或配置里；例子可以取自具体项目，只作示范。
- `AGENTS.md:49`：“工作台”是某个项目里的叫法，从各技能里拿掉。
- `AGENTS.md:57`：哪些算某个项目特有的，清点标出后由用户定。
- 规定自己也说明了例子的来历：分系统设计的例子取自第一次用时写的一份分系统设计，样例是另一个题材，即表单模板的版本发布（`sub/references/figures.md:5`；`sub/references/prototype.md:5`）；软件文档的示例名称取自一个接口协议管理工具项目（`spd/references/diagrams.md:41`）。

归类：

- 项目：只属于某个具体项目的叫法、业务名称、数据。
- 行业：只在某个行业通行的词，如军工、国产化、通信中间件。
- 通用：哪种图、哪个项目都用得上。
- 示范：取自具体题材的例子或样例，内容本身不是规定。
- 本技能的约定：某个文档技能自己的写法，不属于哪个项目，也不是各技能共用的。
- 混合：一处里几类都有，逐个写明。

共 89 条：词表 12 条，规定里的例子 66 条，样例图 11 条。拿不准的 9 项在 12.4 单独列出，其中有的与上面的条目重合。

### 12.1 放行词表与禁用词表（12 条）

1. `sub/scripts/render-figures.mjs:34-37`，投标副本相同，规定里抄了一份（`sub/references/figure-definition.md:51`）。UML 五种图。混合：
   - 通用：TCP、UDP、IP、IPv4、IPv6、HTTP、HTTPS、JSON、XML、CSV、PNG、SVG、PDF、ID、CPU、UML、Word、Excel、alt、opt、loop。
   - 行业：GJB438（国军标的软件文档标准）、ICD（接口控制文件）、DDS（数据分发服务）、IDL（接口定义语言）。
   - 拿不准：C、C++、Java；CRC、LSB、MSB、BCD、QoS。
2. `spd/scripts/check-diagram-text.mjs:13-19`。Mermaid 各图。混合：
   - 通用：actor、system、component、device、execution、environment、enumeration、abstract、include、extend、interface、package；alt、opt、loop、break、par、else、end；Linux、Windows、x86_64、aarch64、Chrome、Edge；TCP、UDP、IP、IPv4、IPv6、HTTP、JSON、CSV、ID、Word、Excel。
   - 行业：DDS。
   - 拿不准：derived、generated；C、C++；CRC、QoS、BCD、LSB、MSB；N、K、MB、Ctrl、Enter、docx、xlsx、zip、ZIP；XQ。
3. `spd/scripts/check-diagram-text.mjs:52`：XQ 开头的词一律放行。各图。XQ 是软件文档的需求编号前缀（`spd/scripts/check_docs.py:55`；`spd/scripts/doc_types.py:46-47`）。拿不准：是这个技能的约定，还是某个项目的。
4. `sub/references/figure-definition.md:53`：`--allow Linux,SM4` 的例子。UML 五种图。SM4 是国密算法，行业；Linux 通用。
5. `sub/references/figure-definition.md:87`：图里只写中文和“通行缩写（TCP、UDP、DDS、ID、CRC、JSON 等）”。UML 五种图。混合：DDS 行业，CRC 拿不准，其余通用。
6. `layer/references/rules.md:85`：只保留“通用的标准缩写（TCP、UDP、DDS、CRC、IDL、XML 这一类）”。层次框图。混合：DDS、IDL 行业，CRC 拿不准，其余通用。
7. `bid/references/diagrams-and-visio.md:84`：竖排文字里连续 ASCII 词的例子 TCP、C++、XML。组成图。通用。
8. `bid/scripts/assembly/check_bid.py:43-62`：全书禁用词，也用来查图的 JSON（`:456-460`）。UML 五种图。混合：
   - 通用：实现状态词，如“现有系统”“已实现”（`:45`）；营销腔，如“赋能”“抓手”（`:57-59`）；“上旬、中旬、下旬”（`:60`）；口语，如“单测”“封板”“出包”（`:61`）。
   - 本技能的约定：“Mermaid”“功能框”“原子框”（`:46`）。
   - 项目：实现细节词，如“销毁闲置画布”“粒子密度”“防误触阈值”“悬停序号”“库仑斥力”“模拟退火”“/proc/stat”（`:48-51`）；压缩出来的生造词，如“字段建联”“详情直查”“回传文模”（`:53-55`）。这些是某次写作里出现过的词。
9. `bid/scripts/assembly/check_bid.py:64-67`：需求章另加的词，需求章的图也查（`:244-246、456-460`）。UML 各图。混合：“痛点”“契约”“门禁”等是通用的空话；“双态”“双模”“五维”拿不准，像是某次写作里的提法。
10. `bid/scripts/assembly/check_bid.py:69-71` 与 `bid/scripts/schedule/check_schedule.py:34-39`：排期禁“旬”“收敛”“春节”“国庆”“假期”等；排期 JSON 禁 GJB、GB/T 标准号（`check_schedule.py:39`）。甘特图。混合：日历说法通用于中文投标；GJB 是行业（国军标）。
11. `bid/scripts/schedule/gen_gantt.mjs:914-920`：禁“旬”“春节”，不放开时禁“里程碑”和 M1～M9。甘特图。本技能的约定，不属于某个项目。
12. `layer/scripts/gen-layers.mjs:29`、`layer/references/rules.md:86`：标出“自动”“智能”“推导”。层次框图。通用。定义里可以用 `flag_words` 换掉这张表（`gen-layers.mjs:29`）。

### 12.2 规定里的例子（66 条）

分系统设计 `sub/references/figures.md`：

13. `:11-17`：选图表的例子文件名（`sequence-version-publish`、`state-form-version` 等），生命周期举例“草稿、版本、基线”。各图。示范（表单题材）。
14. `:24-25`：时序消息的例子“提交回滚请求”“提交修改（协议修改接口）”“调用版本回滚接口”“核对回滚条件，按定义规则校验”。时序图。项目。
15. `:30`：活动图的例子“删除草稿”“已有的版本不变”“[有引用]”。活动图。通用。
16. `:11、32`：把“界面”算作交互的一方和一条泳道。时序图、活动图。拿不准（见 12.4）。
17. `:36-38`：状态图的例子“锁定基线[有锁定权限且名称不重复]/记审计”“[有错误或无差异]”“协议报文整条删除/拒绝并说明原因”。状态图。项目。
18. `:42-44`：类图的例子“状态：可编辑｜评审中”，关系“归类、包含、锁定、回滚自”，“版本只列出版本号”。类图。项目。
19. `:50`：组件节点说明的例子“Java 微服务”“工作台中的一组页面”。组件图。项目：“工作台”已定拿掉；“Java”拿不准。
20. `:64-69`：内容讲究里的修订经过（回滚时序图、字段树、责任团队、版本比较）。时序图、活动图。项目，作示范。
21. `:87`：改矮的修订经过（总览时序图、发布与回滚、跨项目复用）。时序图、活动图。项目，作示范。

分系统设计 `sub/references/figure-definition.md`：

22. `:112-130`：时序图定义例子“保存表单的交互”。时序图。示范（表单题材）；其中参与者“前端界面”（`:116`）拿不准。
23. `:167、174`：泳道写法的例子“用户”“前端界面”。活动图。拿不准（见 12.4）。
24. `:172-189`：活动图定义例子“导入表单定义”。活动图。示范（表单题材）。
25. `:199、206-221`：状态图例子“终端设备的状态”（在线、每十秒发心跳、心跳超时）。状态图。通用。
26. `:242-252`：类图例子“填报任务与表单”（填报渠道：网页、移动端、接口导入）。类图。示范（表单题材）。
27. `:260、275`：组件节点“前端界面\n浏览与编辑”。组件图。拿不准（见 12.4）。
28. `:272-290`：组件图例子“表单管理的组成”（表单设计人员、表单数据库、数据填报系统）。组件图。示范（表单题材）。

分系统设计 `sub/references/prototype.md`：

29. `:12`：原型才有的数据“基线、模板、通知记录、目标平台、责任团队”。原型图。项目。
30. `:21`：“保存为模板”“11 个顶层字段”。原型图。项目。
31. `:22`：目标平台的本机对齐 4 字节、8 字节。原型图。项目（报文领域）。
32. `:26`：“提交评审”“确认发布”。原型图。项目。
33. `:27`：“UnsignedInt”“status_flags.bits.calib_valid”。原型图。项目（报文领域）。
34. `:33`：字段树的“删除”“下方插入”。原型图。项目。
35. `:45`：“历史版本面板”。原型图。项目。

投标 `bid/references/diagrams-and-visio.md`：

36. `:10`：部署图规则：实线表示在线网络，虚线表示离线介质导出，虚线框专用于外部边界，云上区分交付组件与复用组件，镜像仓库不画 Dockerfile。部署图。拿不准（见 12.4）。
37. `:19`：审批、校验先过判定，必有退回分支。活动图。通用。
38. `:20`：“前置权限密级校验”后分流只读与变更。活动图。行业：“密级”是涉密行业的说法。
39. `:21`：只在校验通过后执行的写库、通知包在 alt 里；回调的返回线指回发起方。时序图。通用。
40. `:22`：待评审、待回滚状态经选择伪状态画“[批准]”“[驳回]”。状态图。通用。
41. `:23`：并行的例子“故障注入与性能采集”“多类同源交付物”。活动图。项目（测试仿真类）。
42. `:29`：循环回边的例子“[仍有未处理项]”、`m_loop`。活动图。通用。
43. `:79`：组成图“100% 遵循中国工程/军工/投标标准”。组成图。行业：军工。

投标 `bid/references/chapter-subsystem.md`：

44. `:49`：原型选图的例子“可视化建模与实时预览画布”“多层嵌套树与动态属性面板”“多维差异对比”“导入冲突预览确认”“全局波及范围定位”。原型图。项目。
45. `:50`：跨图演示数据的例子“版本号、字段数、偏移量”。原型图。项目（报文领域）。
46. `:56`：不画进服务生命线的界面表现“拖拽预览、鼠标悬停、视口缩放”。时序图。通用。
47. `:61-62`：标杆片段“字段层级树”“协议修改接口”“公共帧头”“回滚”。原型图、时序图。项目。

投标 `bid/references/chapter-overall-and-perf.md`：

48. `:22`：总体层次框图讲“底部核心模型库、横向管控纵栏”。层次框图。拿不准（见 12.4）。
49. `:32`：云上部署图要讲容器编排、国产化无外网适配、镜像仓库。部署图。混合：“国产化”是行业；容器、镜像仓库通用。

层次框图 `layer/`：

50. `layer/SKILL.md:34`、`layer/references/brief-inventory.md:30`：要核实的问题“支持哪几种通信类型”“有没有克隆”“有哪几种布局算法”。层次框图。项目。
51. `layer/SKILL.md:44`：两张图做同一类事，如“版本对比、基线、回滚”。层次框图。通用。
52. `layer/SKILL.md:65`：念着别扭的例子“画布依赖流动动画”。层次框图。项目。
53. `layer/SKILL.md:69`、`layer/references/rules.md:52`：程度词“实时”。层次框图。通用。
54. `layer/references/rules.md:17-18、29`：共用能力与入口功能的例子（模型转换、校验、确认、存取、调度；导入、生成、导出、报告、查询；账户、模板库、版本库；运行数据采集、任务调度、登录校验）。层次框图。通用。
55. `layer/references/rules.md:23`：“克隆节点时一并复制它的通道和绑定”。层次框图。项目。
56. `layer/references/rules.md:31-40`：例一“协议导入工具”的分层。层次框图。项目。
57. `layer/references/rules.md:42`：例二“安全管控工具”。层次框图。通用。
58. `layer/references/rules.md:44`：例三“体系配置工具”（节点、通道、绑定、模型校核）。层次框图。项目。
59. `layer/references/rules.md:51`：“按角色分配权限”。层次框图。通用。
60. `layer/references/rules.md:56-57`：“四种来源格式的导入、四种通道的配置”“定制模板”。层次框图。混合：四种来源格式、四种通道是项目的；“定制模板”通用。
61. `layer/references/rules.md:84`：生造词的反例“快照取源”“来源留痕”。层次框图。项目。
62. `layer/references/rules.md:88-89`：“模拟代理采集功能”“导出为 PNG、SVG 及 PDF 格式”“拓扑图多格式导出”。层次框图。项目。
63. `layer/references/rules.md:96`：数据源命名的反例“其他团队编制”“历史型号积累”。层次框图。行业：“型号”是军工的说法。
64. `layer/references/rules.md:102-124`：定义例子“3.7 协议建模与一致性校核工具”（IDL 定义导入、XML 定义导入、协议报文库、体系节点库、通信模型库）。层次框图。项目。
65. `layer/references/rules.md:129、133-135`：“版本快照支撑”“安全审计与权限管控”“用户登录认证、操作权限校验、关键操作审计”。层次框图。通用。

软件文档 `spd/references/diagrams.md`：

66. `:17`：文件名例子 `srs-2-1-2-field-types.html`、`design-1-4-architecture.html`、`srs-3-model.html`。各图。示范；命名规则本身是这个技能的约定。
67. `:35`：时序图的参与者含“工作台”。时序图。项目，已定拿掉。
68. `:53`：用例图的参与者“协议设计人员”，外部系统“接口转换工具”。用例图。项目。
69. `:62-63`：活动图“选择已发布的协议”“[尚无 Model]”。活动图。项目。
70. `:71-76`：类图“协议字段”“接口类别：外部｜内部”“确定成员类型()”，关系例子里的 Protocol、Field、Node、Software。类图。项目。
71. `:81`：时序图的“协议设计人员”“被监控软件”。时序图。项目。
72. `:86-89`：状态图“协议版本”“发布[无错误且有变化]”“[设备在库]”。状态图。混合：“协议版本”是项目的；“[设备在库]”通用。
73. `:94-97、102`：组件图、部署图的“工作台”“浏览与导航、建模编辑”“被监控软件”“建模数据库”“导出文件”“工作台（浏览器）”。组件图、部署图。项目。
74. `:110-120`：功能分解图的例子（功能域一、功能项一）。功能分解图。通用。

软件文档 `spd/references/design.md`：

75. `:13`：部件和技术的“通用说法”：浏览器/服务器结构、工作台、服务端、业务服务、接口服务、关系数据库（建模数据库）、文件存储、消息推送、数据管理、DDS 中间件、独立进程。组件图、部署图。混合：“工作台”“建模数据库”是项目的；“DDS 中间件”是行业；其余通用。
76. `:48`：“工作台、接口服务、业务服务等部件名是本文档引入的术语”。组件图。项目。

用户手册 `um/`：

77. `um/references/brief-template.md:34、51-53`：图片名例子 `2-2-5-version-compare.png`、“通信接口列表”。手册截图。示范。
78. `um/scripts/shot.mjs:12-17`：用法例子 `localhost`、按钮“新建”、`main` 区域。手册截图。通用。

### 12.3 样例图（11 条）

79. `sub/assets/examples/`：五组定义、成图、截图，表单版本发布题材。UML 五种图。示范；其中活动图、时序图、组件图有“前端界面”（拿不准）。
80. `bid/assets/examples/` 里五个 UML 定义：同一题材，去掉了“前端界面”和纯合并菱形。UML 五种图。示范。
81. `bid/assets/examples/composition-example.json`：“表单协同管理平台”，叶节点有“密级访问控制”。组成图。示范；“密级”是行业词。
82. `bid/assets/examples/schedule-example.json`：“工程数据协同平台”，三个分系统。甘特图。示范。
83. `spd/assets/examples/usecase.html`：接口协议管理工具的用例与参与者。用例图。项目。
84. `spd/assets/examples/deployment.html`：采集主机、被监控软件所在主机，线上写“UDP、组播、DDS”。部署图。项目；DDS 是行业。
85. `spd/assets/examples/component.html`：工作台、被监控软件。组件图。项目。
86. `spd/assets/examples/activity.html`：协议、“Model”。活动图。项目；“Model”过不了它自己的英文检查（第 7.2 节）。
87. `spd/assets/examples/class.html`：“Model”、“确定成员类型()”“生成成员注释()”“分辨率与单位”。类图。项目。
88. `spd/assets/examples/sequence.html`：工作台、被监控软件、协议建模。时序图。项目。
89. `spd/assets/examples/state.html`：协议版本的复合状态。状态图。项目。

### 12.4 拿不准的（9 项）

1. C、C++、Java 进不进图。两张放行表都放 C、C++，HTML+CSS 引擎还放 Java（第 1、2 条）。软件文档要求部件和技术用通用说法，不写编程语言（`spd/references/design.md:13`）；分系统设计却举例“Java 微服务”（`sub/references/figures.md:50`）。
2. CRC、LSB、MSB、BCD、QoS。通信协议、报文一类项目常用，别的项目用不上（第 1、2、5、6 条）。
3. derived、generated。在软件文档的放行表里（`spd/scripts/check-diagram-text.mjs:15`）。没有查到它们在图里的用处，查过 `spd/references/` 和 `spd/assets/`；样例里只有节点 id `uc_derived`，不显示在图上（`spd/assets/examples/usecase.html:25`）。
4. N、K、MB、Ctrl、Enter、docx、xlsx、zip、ZIP。在软件文档的放行表里（`spd/scripts/check-diagram-text.mjs:18`），像是某个项目界面上的字。
5. XQ 前缀（第 3 条）：是软件文档技能的约定，还是某个项目的需求编号。
6. “前端界面”“界面”当参与者或泳道（第 16、22、23、27、79 条）。分系统设计在用，投标禁止（第 2 节第 17、19 条）。它是不是与“工作台”同类的项目叫法。
7. 投标部署图的线型与云上规则（第 36 条）：是部署图的通用画法，还是某类离线交付、私有云项目的约定。
8. “底部核心模型库、横向管控纵栏”（第 48 条）：是某个平台的结构，还是投标总体图的通用写法。
9. 需求章另加禁用词里的“双态”“双模”“五维”（第 9 条）：是通用的空话，还是某次写作里的提法。

判断：
- 判断：按 `AGENTS.md:39`，规定里的例子（12.2）和样例图（12.3）可以留作示范，但要标明是示范；词表（12.1）是脚本执行的规定，里面的项目词和行业词要搬进配置。
- 判断：规定里的项目例子大多出自两类项目：一类是协议版本管理、接口协议管理工具（分系统设计、软件文档、投标的原型与时序规定）；一类是拓扑可视化、体系配置工具（层次框图规则、投标禁用词）。样例图分两个题材：表单（分系统、投标）和接口协议管理（软件文档）。
- 判断：“工作台”出现在第 19、67、73、75、76、85、88 条，已定拿掉。“前端界面”与它同类，是否一并拿掉要定。
- 判断：行业词集中在军工、国产化、通信中间件：GJB438、ICD、DDS、IDL、密级、型号、国产化、SM4。若这套技能主要在这个行业用，可以放进一份行业配置，而不是写死在技能里。
