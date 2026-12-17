# 交接清单：工作包 ① 画图

画图（`skills/doc-figures/`）没有收、留给后面工作包的事。一条一行，写明事项、出处；归哪个工作包看所在的小节。

路径缩写同 `work/script-inventory/figures.md`：`bid/` 是 `ref/bid-technical-proposal/`，`sub/` 是 `ref/subsystem-design/`，`layer/` 是 `ref/layer-diagram/`，`spd/` 是 `ref/software-project-docs/`，`um/` 是 `ref/user-manual/`。另加 `fig/`，是 `skills/doc-figures/`。

## ② 出稿：合稿、编号、检查

- 中文构造型的检查已挪进画图的定义检查（`fig/scripts/lib/definition-check.mjs` 的 `checkStereotypeNotChinese`，生成时报错），全书检查里的这一段可以删：`bid/scripts/assembly/check_bid.py:452-455`。
- 扫图定义 JSON 里的禁用词是文档的检查，画图不查：`bid/scripts/assembly/check_bid.py:456-460`，词表 `:43-62`，需求章另加的 `:64-67`；词表里的项目词、行业词按原则 6 分进 ⑧ 的配置（清点 12.1 第 8、9 条）。
- 图片尺寸告警：宽超过 2200、按 620 排版宽折算的高超过 850（`bid/scripts/assembly/check_bid.py:436-442`）；阈值写进 ⑧ 的配置。画图只在组成图、甘特图的脚本里按 850 告警，UML 图和层次框图不查排版高。
- 同名图源检查：非原型图要有同名 .html、`ui-` 开头的免查（`bid/scripts/assembly/check_bid.py:443-445`，参数 `:590`）；软件文档每张图都要有（`spd/scripts/check_docs.py:124-126`）。层次框图现在用 `gen-layers.mjs --split <图目录>` 出 `<图 id>.html`，与 `check-layers.mjs` 截出的 `<图 id>.png` 同名。
- 文档里与图有关的其余检查项：需求章禁用时序图（`bid/scripts/assembly/check_bid.py:449-451`），禁用“Mermaid”“功能框”“原子框”（`bid/scripts/assembly/check_bid.py:46`），原型图名以“（原型）”结尾（`sub/scripts/check-doc.py:23`）；取值归 ⑧。

## ③ 出稿：转 Visio

- 压平脚本是 `fig/scripts/export-html-to-svg.mjs`，用法不变：`<图目录> <静态 SVG 目录> [文件名关键字]`；找浏览器走 `fig/scripts/lib/launch-browser.mjs`，环境变量只认 `FIGURE_PLAYWRIGHT_DIR`、`FIGURE_BROWSER_CHANNEL`。转 Visio 的命令从相邻的 doc-figures 目录调用它。
- 层次框图页面只导出第一个 `.diagram`（`fig/scripts/export-html-to-svg.mjs:1271-1275`，原文件 `bid/scripts/visio/export-html-to-svg.mjs:1269-1273`）：多图定义要先用 `gen-layers.mjs --split` 出单图页面再压平。控制台打印的模式名仍是 `layer-diagram`，没有改。
- 静态 SVG 里能出现什么的约定，画图这边没写（原则 7 放在出稿工具）：组成图、甘特图输出的元素限制见 `bid/references/diagrams-and-visio.md:87`，导出脚本认的 HTML 结构见 `work/script-inventory/figures.md` 4.4 节。
- 转 Visio 的流程、能力与取舍、Visio 里的字体与加粗：`bid/references/diagrams-and-visio.md:92-117`、`bid/SKILL.md:107-117`、`bid/SKILL.md:170-173`。
- 转换时机“定稿、出 Word 前才转”：`bid/references/diagrams-and-visio.md:94`、`bid/references/chapter-schedule.md:118、135`、`bid/SKILL.md:109`；时机是文档的步骤，写在 ⑧。
- Mermaid 图的压平脚本 `spd/scripts/visio/export-svg.mjs` 不在画图，放出稿工具（AGENTS.md 原则 7）。
- 原型图 `ui-*.png` 不转 Visio、在 Word 里嵌 PNG：`bid/references/diagrams-and-visio.md:11`、`bid/SKILL.md:130`；Word 一侧归 ④。

## ⑥ 画图：补用例图和部署图

- 用例图现在只有 Mermaid 写法：`spd/references/diagrams.md:26、50-56`，样例 `spd/assets/examples/usecase.html`。
- 部署图有三种做法：Mermaid（`spd/references/diagrams.md:30、33、99-104`）；用组件图的分组画（`sub/references/figure-definition.md:294`）；投标手写 SVG 的部署架构图及其线型规定（`bid/references/diagrams-and-visio.md:10、116`，`bid/references/chapter-overall-and-perf.md:26-33`）。
- 组件图里虚线的意思现写在 `fig/references/component.md:48`（依赖或间接的关系，一份文档里统一），取自 `spd/references/diagrams.md:96` 和两份样例的用法；定部署图线型时一起核对。
- 上色还没定（AGENTS.md“还没定的”第 2 条）：`fig/references/look.md` 现写“用户要颜色时说明脚本不支持，问用户”；定了以后改 look.md 和脚本。
- 包图式功能分解图只有 Mermaid 写法（`spd/references/diagrams.md:31、106-120`），引擎里没有对应的图；补不补、归 ⑥ 还是 ⑨，等主会话定。
- 引擎加一种图要动的地方：`work/script-inventory/figures.md` 4.3 节；用例图、部署图能借用的和还缺的：5.4-5.6 节。

## ⑧ 投标技术方案

- 甘特图每月几周：规定按真实周次（`bid/references/chapter-schedule.md:84、101`），脚本缺省每月 4 周（`fig/scripts/gen_gantt.mjs:6、114`，原文件 `bid/scripts/schedule/gen_gantt.mjs:6、123`），样例写 4（`fig/assets/examples/schedule-example.json:8`），检查脚本取不到时也按 4 算（`bid/scripts/schedule/check_schedule.py:54-90`）。AGENTS.md 已定以规定为准，这四处一起改。
- 已做（工作包 ⑮，用户定）：甘特图脚本不再查“旬”“春节”“里程碑”和 M1～M9，`--allow-milestones` 删去，`fig/references/gantt.md` 跟着改，测试在 `tests/doc-figures/run.mjs` 的改动 18。时间单位的写法归写作原则（行文 5.6），节点叫法的禁用由文档技能的项目配置给（`skills/bid-technical-proposal/references/schedule.md` 第 1 节）。还剩：进度节点的缺省称呼“招标进度节点”“项目进度节点”（`fig/scripts/gen_gantt.mjs:253`）没动，留在脚本还是改成“进度节点”仍待定。
- 进度数据检查脚本 `bid/scripts/schedule/check_schedule.py` 留在投标；表和图共用一份 `schedule-data.json` 的规定在 `bid/references/chapter-schedule.md:97-104`。
- 甘特图脚本不核对进度节点：`task_wbs` 对不上任何任务时不报错，说明栏照样列出这个节点，图上没有菱形；`slot` 不等于那项任务的 `end_slot` 时，菱形不在横条末端（`fig/scripts/gen_gantt.mjs:349-356、597-600`，原文件 `:358-365、606-609`）。这两条由投标的进度数据检查查（`bid/scripts/schedule/check_schedule.py:8、278-296`）；画图的 `fig/references/gantt.md` 改成看图时核对，脚本没动。⑧ 写步骤时让出图前先跑进度数据检查。
- 正式甘特图不画风险因素：春节等节假日的压缩、外部环境的延迟不上图，归进度风险分析一节（`bid/references/chapter-schedule.md:64`）。任务的颗粒度止于“公共基础底座 + 各分系统”，分系统内部的子组件不单列（`bid/references/chapter-schedule.md:88-89`）。画图的甘特图脚本不查图里的文字（工作包 ⑮ 起），也不管任务拆到多细。
- 各章配哪种图、各章的边界：`bid/references/diagrams-and-visio.md:5-12`；需求章（`bid/references/chapter-requirements.md:22、33、44、51`）；总体章（`bid/references/chapter-overall-and-perf.md:22-24`）；分系统章（`bid/references/chapter-subsystem.md:9-10、53-57`）。
- 总体层次框图、部署架构图在正文里怎样引出、怎样讲：总述引图、图与图注、空间布局与主干流向、有序分述四步（`bid/references/chapter-overall-and-perf.md:70-77`）。
- 分系统的交互图只画确实存在的兄弟服务、自有数据存储与外部组件，不编造外部网关、外部系统节点；平台兄弟服务用全书基线的正式全称（`bid/references/chapter-subsystem.md:27`）。画图的 `fig/references/component.md` 只写了“组件按真实的服务和模块划分”。
- 图的文件名前缀：`bid/references/diagrams-and-visio.md:9-12`、`sub/references/figures.md:94`。
- 放进版面后图高不超过 850 及量法：`bid/references/diagrams-and-visio.md:18`、`sub/references/figures.md:71-87`（量法 `:76`）。画图只留了改矮的办法（`fig/references/uml.md`“常见问题怎么调”）。
- 层次框图、组成图与正文同名同构，正文各级标题照图：`bid/references/diagrams-and-visio.md:10`、`bid/references/chapter-overall-and-perf.md:24`、`bid/references/chapter-subsystem.md:9-10`、`sub/SKILL.md:57`。
- 正文怎样讲层次框图的结构，两边说法相反（分系统先交代“三层、七个分区”，投标禁止数框）：`sub/references/describe.md:29`、`bid/references/chapter-subsystem.md:10、23`、`bid/scripts/assembly/check_bid.py:46`。
- 总体层次框图讲“底部核心模型库、横向管控纵栏”：`bid/references/chapter-overall-and-perf.md:22`。层次框图规则里只有侧栏，没有收这一说法。
- 不画“前端界面”生命线和泳道，不把分系统写成“由前端界面与后端服务组成”：`bid/references/diagrams-and-visio.md:11`、`bid/references/chapter-subsystem.md:17、28、56`。画图的样例和举例已照投标去掉界面一方，禁令本身没写进画图。
- 安全与协同图分流只读与变更，里面有“密级”：`bid/references/diagrams-and-visio.md:20`。
- 状态图“回滚落态与全书基线口径一致”：`bid/references/diagrams-and-visio.md:22`。
- “安全与扩展图”只列了名字，没说用哪种图画：`bid/references/diagrams-and-visio.md:10`。
- 原型的数量与选法：每个分系统 3～6 张（`bid/SKILL.md:35、77`，`bid/references/chapter-subsystem.md:47-49`）；功能小节至少一张原型（`sub/references/describe.md:150`）；起草前备好原型（`sub/SKILL.md:80-84`）；一项功能选最能说明它的一张，同一画面的另一种状态用一句话交代、不另截（`sub/references/prototype.md:35`，画图的 `fig/references/prototype.md` 原先收了这条，已删去）。
- 图的文件名：画图只规定定义、HTML、PNG 同名，用小写英文加短横线；前缀和编排由文档技能定（`fig/SKILL.md` 第 1 步、`fig/references/uml.md`“共同约定”）。
- 原型的标法与说法：图名“××界面（原型）”、正文称“原型界面”、文件名 `ui-*.png`（`bid/references/chapter-subsystem.md:50`，`sub/references/writing.md:30-31`，`sub/references/prototype.md:9、41`）；正文怎样称呼某个画面（`sub/references/prototype.md:45`）；原型图后说明怎样写（`bid/references/chapter-subsystem.md:51`，`sub/references/describe.md:198`）。
- 原型的演示数据：照基线的演示场景造数、日期分散、数字逐个核对、技术参数合乎常识（`sub/references/prototype.md:17-22`，`bid/references/chapter-subsystem.md:50`）。画图只收了画面怎样做出来、怎样截。
- 图在正文里的写法：四件套、图名后缀、记号在第一张用到它的图后说明里讲一次、图后说明引用画面文字（`sub/references/writing.md:23-33`）；图后说明提到的东西图里都要画（`sub/references/figures.md:67`）；一项功能选一种图、同一件事不画两遍（`sub/references/figures.md:17`）；甘特图的四件套和读图说明（`bid/references/chapter-schedule.md:40-42、65`）。其中各文档通用的归 ⑤。
- 几个写作者共用图目录时各带自己的文件名关键字跑 `render-figures.mjs`、只改自己的图：`bid/SKILL.md:81`、`bid/references/diagrams-and-visio.md:51`。画图只写了关键字的用法。
- 指向旧脚本、旧技能的地方改成 doc-figures：`bid/SKILL.md:66、81、153-163`，`bid/references/diagrams-and-visio.md:32-90`，`bid/references/chapter-schedule.md:117-120`，`sub/SKILL.md:31、55-63、165`，`sub/references/figures.md:3、89-95`，`sub/references/brief-writer.md:20、32`，`sub/references/describe.md:29`。层次框图照 `fig/references/layers/workflow.md` 画，被文档技能调用时成稿位置和汇报由调用方定（workflow 第 1、7 步）。
- “一个定义只放这一张层次框图、再出同名 HTML”的做法（`sub/SKILL.md:59`，`bid/references/diagrams-and-visio.md:69`）改用 `gen-layers.mjs --split <图目录>`。
- 层次框图的流程自己就是“总设计”，派子代理盘点、起草（`fig/references/layers/workflow.md:3、11`）。被投标技术方案调用时，它与投标主会话的总设计（分章、派子代理）怎样分工，还没定。

## ⑨ 软件项目文档

- Mermaid 那一套留在软件项目文档：`spd/scripts/render.mjs`、`spd/scripts/diagram-page.mjs`、`spd/scripts/check-diagram-text.mjs`、`spd/assets/diagram*`、`spd/references/diagrams.md`（AGENTS.md 已定）。
- 选图表、图源命名、图名不带图号：`spd/references/diagrams.md:16-37`。
- 英文放行表与 XQ 前缀：`spd/scripts/check-diagram-text.mjs:13-19、52`（清点 12.1 第 2、3 条，12.4 第 3～5 项）。
- “工作台”要拿掉：`spd/references/diagrams.md:35、81、94、102`，`spd/references/design.md:13、48`（AGENTS.md 已定）。
- 新画的图若改用 HTML+CSS 引擎：类图的操作（`spd/references/diagrams.md:74`）和复合状态（`spd/references/diagrams.md:86`）引擎画不了，要扩引擎时归 ⑥；界面一方当不当参与者，画图现在照投标不当，软件项目文档另定。

## ⑩ 用户手册（软件项目文档里的手册一路同样要看）

- 截图的内容规定留在手册：截图来自真实运行的软件（`um/SKILL.md:8`；AGENTS.md 原则 5 已定，手册的依据里必须有界面，运行着的软件或用户认可的原型都可以，搬进手册时照原则 5 改写）；运行环境与演示数据（`um/SKILL.md:66-72`）；每节几张（`um/references/brief-template.md:71-73`）；演示数据（`um/references/brief-template.md:82-84`）；截图脚本放在 `<工作目录>/work/<代号>/`（`um/references/brief-template.md:86`）；用 `page.route` 改接口返回值的界限（`um/references/brief-template.md:87`）；图片文件名（`um/references/brief-template.md:34、51`）。
- 图题与正文引用：截图下写图题；图号一律写字母 N，合并时统一编号；图片与图题的固定写法；正文引用图片写“如下图所示”（`um/references/brief-template.md:44、48-56`）。画图只出图，不管图题和引用。
- 子代理为截图改过接口返回值或会话时，它看到的“缺陷”可能是自己造成的，这类截图要在干净的会话里重截（`um/SKILL.md:99`）。画图的 `fig/references/screenshot.md` 只写了截图时画面怎样弄干净。
- 指向截图脚本的地方改到 doc-figures：`um/SKILL.md:73`、`um/references/brief-template.md:74`，用法见 `fig/references/screenshot.md`，函数名没变。环境变量 `SHOT_PLAYWRIGHT_DIR`、`SHOT_BROWSER_CHANNEL`（`um/scripts/shot.mjs:5-6、35、53`）已不认，改用 `FIGURE_PLAYWRIGHT_DIR`、`FIGURE_BROWSER_CHANNEL`，多数情况下不用设。
