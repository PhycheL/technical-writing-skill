---
name: doc-figures
description: 画图：用 HTML+CSS 画技术文档里的图（缺省黑白），出 PNG 并自检。用户要画或改层次框图、组成图、时序图、活动图、状态图、类图、组件图、用例图、部署图、甘特图、界面原型图，要给图上色，或要给截图加标注时使用。
---

# 画图

技术文档里的图都由脚本从定义生成：你写定义（JSON），脚本出单文件 HTML（只用 HTML 与 CSS，或扁平 SVG）和 2 倍像素的 PNG，并自检。HTML 与 PNG 只由脚本生成，要改就改定义重新生成。

下文的 `<技能目录>` 指本技能所在的目录，即本文件所在的目录。

## 图的种类

| 图 | 用来画 | 规定 | 脚本 |
|---|---|---|---|
| 层次框图 | 一个工具、分系统的功能分层：层、分区、原子框逐级嵌套，图里的名字就是文档的各级标题 | [references/layers/workflow.md](references/layers/workflow.md)，规则在同目录的 rules.md | `gen-layers.mjs`、`check-layers.mjs` |
| 组成图 | 系统或模块的 2～3 级功能组成，树状纵向展开 | [references/composition.md](references/composition.md) | `gen-composition.mjs` |
| 时序图 | 几方之间按时间先后的交互 | [references/sequence.md](references/sequence.md) | `gen-figure.mjs`、`render-figures.mjs` |
| 活动图 | 有判断分支或循环的处理过程，一般的流程图 | [references/activity.md](references/activity.md) | 同上 |
| 状态图 | 有生命周期的对象 | [references/state.md](references/state.md) | 同上 |
| 类图（概念数据关系图） | 数据的实体与关系 | [references/class.md](references/class.md) | 同上 |
| 组件图 | 组成与调用关系：上下文、内部结构 | [references/component.md](references/component.md) | 同上 |
| 用例图 | 系统对外的功能：参与者、系统边界里的用例及其关系 | [references/usecase.md](references/usecase.md) | 同上 |
| 部署图 | 运行环境：设备、执行环境、上面的部件与数据，以及节点之间的连接 | [references/deployment.md](references/deployment.md) | 同上 |
| 甘特图 | 项目实施进度：阶段、任务、进度节点 | [references/gantt.md](references/gantt.md) | `gen_gantt.mjs` |
| 界面原型图 | 设计里的界面画面，按设计需要取来或改出来 | [references/prototype.md](references/prototype.md) | 没有专用脚本，截图可借 `shot.mjs` |
| 截图标注 | 在运行着的软件画面上用红框、标签、箭头指出操作位置 | [references/screenshot.md](references/screenshot.md) | `shot.mjs` |

- 时序图、活动图、状态图、类图、组件图、用例图、部署图七种共用的命令、自检项、网格写法和调图办法在 [references/uml.md](references/uml.md)，画这七种图先读它。
- 各种图共同的样子（颜色、字体、线和框、图里的文字、尺寸）在 [references/look.md](references/look.md)。
- 脚本要用的 Node、playwright-core、本机 Chrome 和两个环境变量在 [references/runtime.md](references/runtime.md)；脚本报找不到 Playwright 或浏览器时照它处理。
- 脚本都在 `<技能目录>/scripts/`，每种图的样例定义在 `<技能目录>/assets/examples/`，可以从同种的样例改起。

## 步骤

层次框图走 [references/layers/workflow.md](references/layers/workflow.md) 自己的七步（定范围、盘点、划分界、起草、审计、出图、汇报），出图和改图也在其中。其余各种图照下面五步。

### 1 写定义

照上表选图，读它的规定文件，写定义。一个定义文件一张图；定义、HTML、PNG 同名，用小写英文加短横线，前缀和编排照调用的文档技能的规定。定义放在文档的图目录里，或调用的文档技能指定的地方。截图标注和界面原型图没有定义文件，这一步写的是截图脚本，照 screenshot.md 写。

用户指明了颜色时，在每个放定义的目录里写一份主题文件，写法见 [references/look.md](references/look.md)“颜色”。

完成标准：每张要画的图都有一个定义文件，字段照规定文件写全；用户指明了颜色时，每个放定义的目录里都有主题文件，色值相同。

### 2 出图

跑规定文件里的生成命令。UML 七种图跑 `gen-figure.mjs`；组成图、甘特图的生成命令同时截 PNG。

完成标准：生成脚本没有报“错误”；报的“需留意”逐条看过，改掉了或记下保留的理由。用户指明了颜色的，每次生成都打印了“主题色”那一行，色值是定下的那个；没指明的，一次也没有打印这一行。

### 3 自检

各种图的自检不同：

- UML 七种图：跑 `render-figures.mjs`，查溢出、重叠、压线、尺寸和放行清单以外的英文。`--allow`（追加放行的英文）和 `--sheet`（拼对照图）只有这个脚本有，只用于这七种图。
- 组成图、甘特图：第 2 步的生成命令已经截图自检，不另跑。
- 层次框图：在它自己的第 6 步，`gen-layers.mjs` 查数量与命名，`check-layers.mjs` 查溢出、换行、越界和层间间隙。
- 截图、界面原型图：没有自检脚本，跳过这一步，靠第 4 步看图。

完成标准：跑过的自检都没有问题，退出码为 0。用 `--allow` 留下的英文记进汇报。

### 4 看图

自检只说明没有溢出、重叠和压线，读起来对不对要靠看。用 Read 打开每张 PNG，各种图都看：线接在该接的边上，箭头方向对，文字清楚，疏密合适；分支画在该画的位置，事画在做它的那一方，与文档的说法一致。另外几样脚本不查，也在这一步看：

- 层次框图、组成图、甘特图里的英文都是放行清单里的通行缩写（[references/look.md](references/look.md)“图里的文字”）。
- 规定文件里写明“看图时数”的数量，如时序图的消息条数。
- 甘特图的每个进度节点都画了出来，并且在它那项任务横条的末端。
- 截图的标注位置对，画面内容与正文一致（[references/screenshot.md](references/screenshot.md)“看图”）。

图多时先看对照图整体过一遍，再逐张看改过的图：UML 图用 `render-figures.mjs --sheet` 拼，层次框图用 `check-layers.mjs` 截出的 `sheet-N.png`。

完成标准：每张 PNG 都用 Read 看过，看出的问题都列了出来。

### 5 改

改定义，再从第 2 步重跑。HTML 与 PNG 不手改：手改的地方下次生成就没了，定义、HTML、PNG 也对不上。

完成标准：第 4 步列出的问题都已改掉，改过的图重新走过第 2～4 步。

## 压平成静态 SVG

`<技能目录>/scripts/export-html-to-svg.mjs` 把出好的 HTML 图压平成静态 SVG，是转 Visio 的第一段。转 Visio 用出稿工具（doc-output 技能）的 `to_visio.py`，由它调用这个脚本；画图、改图时不用跑。

静态 SVG 里能写什么、怎样写，是这个脚本与出稿工具转换脚本之间的约定，写在 [doc-output/references/static-svg.md](../doc-output/references/static-svg.md)。改这个脚本的输出，或给新的图种加压平办法，先读它。

有几张图的页面不压平，由每张图的同名单图页面来转。单图页面只放这一张图，图 id 与文件名相同，对不上的算缺。所以多图的层次框图定义要用 `gen-layers.mjs --split` 出单图页面（出的就是这样），与合并页面放在同一个图目录里。
