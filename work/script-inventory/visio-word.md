# 图转 Visio、Markdown 转 Word：脚本清点

本文清点 `ref/` 里“图转 Visio”和“Markdown 转 Word”两件事的脚本，供设计出稿工具、画图两个共用技能时对照。

## 写法约定

- 路径简写：`bid/` 是 `ref/bid-technical-proposal/`，`spd/` 是 `ref/software-project-docs/`，`sd/` 是 `ref/subsystem-design/`，`ld/` 是 `ref/layer-diagram/`。
- 出处写成“文件:行号”；同一条里连续引用同一文件时，后面只写“:行号”。
- `T/` 是这次调查用的系统临时目录 `/tmp/visio-word-inv.SEaUZH/`，所有运行输出都在那里，仓库里没有留下文件。
- 写了命令和结果的是实跑过的；写“只读了代码”的没有运行。
- 我的判断单独成条，前面标“判断：”。
- 运行环境：Python 3.12.15，临时虚拟环境 `T/venv` 里装 python-docx 1.2.0、latex2mathml 3.81.1、lxml 6.2.1、Markdown 3.11.4。
- 运行环境：Node v24.21.0，`T/node` 里装 playwright-core 1.57.0 与 mermaid 12.3.0，浏览器是本机 Chrome。
- 下文的 Node 命令都带环境变量：投标版脚本带 `FIGURE_PLAYWRIGHT_DIR=T/node`，软件项目文档版脚本带 `PLAYWRIGHT_CORE=T/node/node_modules/playwright-core/index.mjs`，check-layers.mjs 带 `LAYER_PLAYWRIGHT_DIR=T/node`。
- `T/tools/analyze.py` 是我写的临时统计脚本，按 vsdx 里的形状数出带字方框、空方框、单独文字、粘连连接线、两点线段、多点线条。
- 本机没有 Visio 和 Word，所有 vsdx、docx 都没有在 Visio、Word 里打开过。

## 甲 图转 Visio

### 甲 1 两条流水线的用法、输入、输出和步骤

#### 投标版

- 用法写在 bid/references/diagrams-and-visio.md:98-111，共三步，中间的静态 SVG 目录放在系统临时目录（:100）。
- 技能规定定稿、进入转 Word 之前才转 Visio，起草和审阅阶段严禁提前转（diagrams-and-visio.md:94）。
- 技能文档称统一支持五类图源：`.figure` UML 图、`.diagram` 层次框图、纵向组成图、内嵌 `<svg>` 部署图、甘特图（diagrams-and-visio.md:96）。
- 第 1 步：`node bid/scripts/visio/export-html-to-svg.mjs <HTML 文件或目录> <静态 SVG 目录> [文件名关键字]`（export-html-to-svg.mjs:15-16）。
  - 给目录时取其中全部 `.html`、`.htm`，按文件名排序，可用关键字筛选（:1355-1366）。
  - 用 Chrome 打开，视口 1600×1200、2 倍像素（:1385）。
  - 等 `load` 事件和 `document.fonts.ready`，不等其他渲染完成的标记（:1390-1391）。
  - 按页面结构在 css-figure、svg、layer-diagram 三种模式中选一种收集图元（:1267-1274，见甲 3）。
  - 每个输入写一个同名 HTML，里面是一张坐标已压平的静态 SVG（:1331-1353，:1395）。
  - 参数错时退出码 2，任一文件失败时退出码 1（:1357-1378，:1407-1409）。
- 第 2 步：`python3 bid/scripts/visio/html_to_vsdx.py <静态 SVG 页面或目录 ...> -o <vsdx 目录>`（html_to_vsdx.py:10-11）。
  - 给目录时取其中全部 `.html`、`.htm`（:733-738）。
  - 每个页面生成一个与它同名的 `.vsdx`（:724，vsdx_writer.py:545）。
- 第 3 步：`python3 bid/scripts/visio/check_vsdx.py <vsdx 目录> <静态 SVG 目录>`（check_vsdx.py:3，见甲 5）。
- 第 1 步的浏览器由 `../figure/lib/launch-browser.mjs` 启动（export-html-to-svg.mjs:21，查找办法见丙 1）。

#### 软件项目文档版

- 用法写在 spd/references/diagrams.md:134-154，这一步是可选的（:136）。
- 图源是文档目录 `diagrams/` 下的 Mermaid 页面，结构为 `.diagram > pre.mermaid`，引用同目录 `assets/` 下的 diagram.css、mermaid.min.js、diagram.js（spd/assets/examples/class.html:6，:10，:59-60）。
- mermaid.min.js 由装好的 mermaid 包拷进去，仓库里没有这个文件（spd/SKILL.md:83-85）。
- diagram.js 用 base 主题、classic 外观、黑白配色，渲染完在 body 上写 `data-rendered="1"`，出错时写 `error`（spd/assets/diagram.js:2-11，:35-36，:46-49）。
- 出 PNG：`node spd/scripts/render.mjs <图源目录> <图片目录> [关键字]`，截 `.diagram pre.mermaid > svg`，2 倍像素，宽超 1500 或宽高比超 2.2 时警告（render.mjs:1-7，:14-15，:38-39）。
- 第 1 步：`node spd/scripts/visio/export-svg.mjs <图源目录> <输出目录> [关键字]`（export-svg.mjs:14）。
  - 打开页面后等 `body.dataset.rendered`，最长 30 秒，页面报错或值不是 1 时算失败（diagram-page.mjs:14，:70-86）。
  - 只取 `.diagram svg`，没有就报错（export-svg.mjs:67-68）。
  - 输出同名 HTML，`<body data-rendered="1">` 里一个 `.diagram` 包着静态 SVG，每张图打印一行图元与吸附统计（export-svg.mjs:816-820）。
- 第 2 步：`python3 spd/scripts/visio/html_to_vsdx.py <中间目录> -o <文档目录>/vsdx`（spd/references/diagrams.md:141）。
  - 输出名去掉文件名末尾的 `-vN`（spd/scripts/visio/html_to_vsdx.py:658）。
- 第 3 步：check_vsdx.py，与投标版是同一份文件（见甲 5）。
- export-svg.mjs 文件头说输出页面“可直接用 render.mjs 截图核对”（export-svg.mjs:15），实跑不成立。
  - 命令：`node spd/scripts/render.mjs T/mm/spd-static T/mm/render-static-try state`。
  - 结果：退出码 1，报 `locator.screenshot: Timeout 30000ms exceeded`，它在等 `.diagram pre.mermaid > svg`（render.mjs:38），静态页面里没有这个结构。

#### 投标版流水线实跑（投标版自己的图）

命令：

```text
node bid/scripts/figure/gen-figure.mjs bid/assets/examples/<五个 UML 定义各一次>.json T/bidfig/html
node bid/scripts/figure/gen-composition.mjs bid/assets/examples/composition-example.json T/bidfig/html/comp-example.html --no-png
node bid/scripts/schedule/gen_gantt.mjs bid/assets/examples/schedule-example.json T/bidfig/html/plan-gantt-example.html --no-png
node bid/scripts/figure/gen-layers.mjs T/bidfig/layers.json T/bidfig/html/layers-sample.html
node bid/scripts/visio/export-html-to-svg.mjs T/bidfig/html T/bidfig/static
python3 -B bid/scripts/visio/html_to_vsdx.py T/bidfig/static -o T/bidfig/vsdx
python3 -B bid/scripts/visio/check_vsdx.py T/bidfig/vsdx T/bidfig/static
```

- `T/bidfig/layers.json` 是我写的一页两张图的层次框图定义，因为仓库里没有单独的层次框图样例文件（见丙 2）。
- 把 gen-figure.mjs 直接用在 `bid/assets/examples` 目录上会失败：它把组成图、甘特图的 JSON 也当 UML 定义读，报“type 取值 undefined”，退出码 1。
- 三步都成功，check_vsdx 全部通过，结果如下。

| 图 | 导出模式 | 形状 | 粘连连接线 | 说明 |
|---|---|---|---|---|
| activity-version-publish | css-figure | 31 | 10 | |
| class-version-model | css-figure | 37 | 6 | 实心菱形、开口箭头、空心三角、空心菱形都识别了 |
| component-version-arch | css-figure | 15 | 4 | 含 1 个原生圆柱 |
| sequence-version-publish | css-figure | 41 | 0 | 含 1 个原生圆柱；消息连在生命线上，生命线是线不是框，所以没有粘连 |
| state-form-version | css-figure | 29 | 9 | |
| layers-sample | layer-diagram | 30 | 0 | 2 个圆柱、18 个带字方框；页面里第二张图完全没有导出 |
| comp-example | svg | 28 | 3 | 12 个带字方框，13 条线没有粘连 |
| plan-gantt-example | svg | 164 | 28 | 28 条“连接线”是表头格子连到大外框的网格竖线 |

- 甘特图的 28 条连接线里有 25 条连到同一个 10.4×4.6 英寸的外框形状，其余连到表头的周次、月份格子（用 Python 读 vsdx 的 Connect 元素数出来的）。
- 2026-12-16 又把 sd/assets/examples 里现成的 5 个 UML 页面跑了一遍。
  - 命令：`node bid/scripts/visio/export-html-to-svg.mjs sd/assets/examples T/sd/static`，再对 `T/sd/static` 跑第 2、3 步。
  - 结果：5 个都走 css-figure，check_vsdx 全部通过；形状/粘连为 activity 39/13、class 37/6、component 31/9、sequence 47/0、state 29/9。
- 用 libvisio 的 `vsd2xhtml` 把 class、sequence、component 两版的 vsdx 渲染过，退出码都是 0，渲染结果没有逐张看。

### 甲 2 两个版本逐个文件对比

| 用途 | 投标版 | 软件项目文档版 | 关系 |
|---|---|---|---|
| 第 1 步导出器 | scripts/visio/export-html-to-svg.mjs，1414 行 | scripts/visio/export-svg.mjs 828 行，加 scripts/diagram-page.mjs 89 行 | 两套独立实现 |
| 静态 SVG 转 vsdx | scripts/visio/html_to_vsdx.py，745 行 | scripts/visio/html_to_vsdx.py，679 行 | 投标版由软件项目文档版改来（bid html_to_vsdx.py:4） |
| 写 vsdx 包 | scripts/visio/vsdx_writer.py，551 行 | scripts/visio/vsdx_writer.py，504 行 | 投标版在其上加了圆柱等 |
| 检查 vsdx | scripts/visio/check_vsdx.py，119 行 | scripts/visio/check_vsdx.py，119 行 | 逐字节相同（md5 相同） |
| vsdx 模板 | scripts/visio/vsdx_template/ | scripts/visio/vsdx_template/ | `diff -r` 没有输出，完全相同 |
| 截 PNG | 不在 visio 目录，由出图脚本截 | scripts/render.mjs，56 行 | 软件项目文档版专有 |

#### 导出器：投标版有、软件项目文档版没有

- 纯 HTML+CSS UML 图的 css-figure 模式（bid export-html-to-svg.mjs:181-600）。
- 层次框图的 layer-diagram 模式（:657-778）。
- `<use>` 递归展开，最深 8 层（:1174-1216）。
- 圆柱输出成带尺寸标记的 `g[data-shape="cylinder"]`（:1293-1300）。
- 没登记的 marker 按 marker 里的图形推断类型，不报错（:793-809）。
- marker 登记表多了 `arr`、`arr-s`、`arr-end`、`arr-start`、`arr-open` 等非 Mermaid 名字（:39-66）。
- 竖排文字按每字一行收集（:131-143）。

#### 导出器：软件项目文档版有、投标版没有

- 曲线路径整体判形：贴合内接椭圆的写成 ellipse，贴合外框的写成 rect，贴合内接菱形的写成四点 polygon（spd export-svg.mjs:409-481，:531-545）。
- 连线端点延长到箭头尖端（:506-521，:555）。
- 投标版的 svg 模式算出了箭头长度 `tip_length`，但全文件没有用到它（bid export-html-to-svg.mjs:816，:829，只出现这两处）。
- 时序图的序号圆点 marker 写成实心小圆（spd export-svg.mjs:551-554）；投标版直接丢掉圆点 marker（bid export-html-to-svg.mjs:1141-1142，:1165-1166）。
- 几何相同的填充图元与描边图元合并成一个（spd export-svg.mjs:593-612）。
- 与矩形边框重合的无箭头折线丢掉（:758-771）。
- 没写对齐方式的标签按所在方框判断是否居中（:305，:723-756）。
- 两端都能落到不同方框时，把离框边 8 像素以内的端点吸附到框边（:53-54，:643-671）。
- 透明度按祖先累乘，渐变填充取色（:91-106）。
- 严格报错：未登记的 marker（:149）、无法解析的颜色（:112）、填充（:103）、路径（:192）、不支持的元素（:366）都报错退出。
- 等 Mermaid 渲染完成再取图（diagram-page.mjs:76）；投标版只等 load 和字体（bid export-html-to-svg.mjs:1390-1391）。

#### html_to_vsdx.py：投标版在软件项目文档版上加的

- 读 `g[data-shape="cylinder"]` 生成原生圆柱（bid html_to_vsdx.py:371-377）。
- 四点填充多边形只有是轴对齐矩形或菱形时才当形状，其余当填充折线（:395-408）。
- 文字归并加了条件：带底色的文字不并入框，框里有子图形时不并为居中文字，圆柱的文字中心按筒身算，顶部标题不能压住子图形（:470-541）。
- 粘连加了条件：忽略短边 6 像素以下的细条和无填充无边框的框，优先粘到有填充的框，中心粘连限在短边的 35% 以内，后画的带字标签框不抢中心（:620-657）。
- 无箭头、一端的框不超过 20 像素或线长不超过 20 像素的线不转连接线，带填充的线也不转（:681-687）。
- 粘连容差 TOL 从 4 改成 5（bid :25，spd :30）。
- 单独文字框宽度系数从 `*1.08+6` 改成 `*1.12+8`，去掉左右 3 像素偏移（bid :597-602，spd :558-562）。
- 输出名保留 `-vN`（bid :724）。

#### html_to_vsdx.py：软件项目文档版有、投标版没有

- 输出名去掉 `-vN`（spd html_to_vsdx.py:658）。
- 遇到不支持的变换打印提示（spd :174）；投标版静默忽略（bid :153-166）。
- 文件头列出支持的 SVG 写法和转换规则（spd :6-24）。

#### vsdx_writer.py

- 投标版加的：圆柱用两个 Geometry 节和 EllipticalArcTo 画（bid vsdx_writer.py:287-319）。
- 投标版加的：圆柱的文字区从顶面椭圆下面开始（:262-268）。
- 投标版加的：`strokeColor=none` 时不画线（:286）。
- 投标版加的：形状文字边距从 3 改成 2（bid :255，spd :255）。
- 投标版加的：字体登记补上 UnicodeRanges、CharSets、Panose（:535-541）。
- 投标版加的：文档语言从 en-GB 改成 zh-CN（:542）。
- 软件项目文档版有、投标版没有的：没有查到，`diff` 的差别只有上面几项。
- 投标版文件头还写着“把 make_drawio.Diagram 的内容写成…”（bid vsdx_writer.py:1）。

#### 结论：以投标版为底会丢掉什么

- Mermaid 图的判形、箭头端点延长、端点吸附、序号圆点、标签居中判断，实跑差别见甲 4。
- 导出时的严格报错：遇到不认识的箭头、颜色、元素，投标版静默处理。
- 等 Mermaid 渲染完成的机制。
- 输出名去掉 `-vN` 的规则；投标版是有意去掉的（bid html_to_vsdx.py:5）。
- 遇到不支持的变换时的提示。
- 判断：第 2、3 步以投标版为底几乎不丢东西，丢的都在第 1 步对 Mermaid 的处理上。
- 判断：软件项目文档版的 export-svg.mjs 可以整份留作 Mermaid 专用的第 1 步，实跑证明它的输出能直接交给投标版的第 2、3 步（见甲 3.6 末尾）。

### 甲 3 导出器依赖的图 HTML 结构

#### 甲 3.1 模式怎样选

- 先找 `.diagram svg`，没有再找页面里任意一个 `svg`（export-html-to-svg.mjs:1267）。
- 页面有 `.figure` 且没有任何 `svg` 时走 css-figure（:1268，:1271）。
- 页面上只要有 `svg` 就走 svg 模式，只收集找到的那一个 `svg` 里的图元（:1272，:1218-1254）。
- 两样都没有而有 `.diagram` 时走 layer-diagram，只处理第一个 `.diagram`（:1269，:1273）。
- 都没有时报错“页面中未找到 .figure、.diagram 或 <svg> 图容器”（:1274）。
- 判断：`.figure` 页面里只要混进一个 svg 小图标，整张图就按 svg 模式处理，HTML 画的部分全部丢失。

#### 甲 3.2 css-figure 模式（时序图、活动图、状态图、类图、组件图）

- 根是页面上第一个 `.figure`（:1268），出图脚本写成 `<div class="figure" data-type="…">`（bid/scripts/figure/lib/html-kit.mjs:254）。
- `data-type` 取 activity、sequence、state、component、class 时，`.t15` 里的文字加粗（export-html-to-svg.mjs:203-205，:377）。
- 只处理根的直接子元素；根下只有一个无 class、无 `data-edge` 的子元素时，改为处理它的子元素（:197-202）。
- 出图脚本在图有偏移时套这一层：网格类图在最小坐标不为 0 时套（grid-figures.mjs:549），时序图总是套（sequence-figure.mjs:375）。
- 坐标一律取 `getBoundingClientRect()` 减去根的左上角，单位是 CSS 像素（export-html-to-svg.mjs:182-186，:225-230）。
- `.ln` 是线段，宽不小于高时算横线，端点取矩形的中线（:233-240）；html-kit 画线时坐标就是线的中线（html-kit.mjs:85-107）。
- `.ln.dh`、`.ln.dv` 是虚线（:235）。
- `.ln.ll` 是生命线，固定画成 `5 4` 虚线（:236，:246-249）。
- `.ln.fold` 是注释框的折角线（:237，:242-245）。
- `data-edge` 相同的 `.ln` 拼成一条线（:234，:250-253）。
- 没有 `data-edge` 的 `.ln` 只拿来当空心三角的底边，没用上的保留为普通线（:254，:525-531，:545-551）。
- `data-edge` 以 `g-` 开头或等于 `f<数字>`、且正好 4 段时，合成一个透明矩形框（:414-426）。
- `data-edge` 以 `lane-` 或 `f<数字>t`、`f<数字>s` 开头时，逐段画成普通线（:428-437）。
- 其余 `data-edge` 的线段拼成一条折线（:440-452）。
- 出图脚本对应的 `data-edge` 值：连线 `e<序号>`（grid-figures.mjs:435），分组框 `g-<id>`（:487），泳道表头线 `lane-head` 和泳道线 `lane-<x>`（:495-496），时序消息 `m<序号>`（sequence-figure.mjs:284，:292），片段 `f<序号>` 加 `t`、`s` 后缀（:333-346）。
- `.ah` 是 CSS 边框画的实心三角，哪一侧边框有颜色就判为朝哪个方向（export-html-to-svg.mjs:260-281）。
- `.sl` 是斜线，读行内样式的 `width`、`left`、`top` 和 `transform: rotate(<弧度>rad)`，按旋转原点 (0, 50%)、高 1 像素还原两端（:284-296）；html-kit 的 slantLine 就是这样写的（html-kit.mjs:44，:117）。
- 线端：两个背靠背的 `.ah` 是实心菱形，单个 `.ah` 是实心三角，4 条 `.sl` 围成空心菱形，2 条 `.sl` 加一条封底 `.ln` 是空心三角，只有 2 条 `.sl` 是开口箭头（export-html-to-svg.mjs:458-531）。
- 线端在 6 像素以内绑到折线端点，并把端点挪到箭头尖（:554-591）。
- `.cap` 与 `.node.cyl` 在左边、宽度相差 2 像素以内且 `.cap` 中心离节点顶部 3 像素以内时，合成一个圆柱（:207-221，:347-366）；html-kit 的 cylinderHtml 这样输出（html-kit.mjs:227-231）。
- `.node.dot` 是实心圆起点（export-html-to-svg.mjs:312-318）。
- `.node` 的直接子元素有 `.dot` 时是牛眼终点（:320-334）。
- `.node` 的 `border-top-style` 为 none、且第一个子元素的行内 `transform` 含 `rotate(45deg)` 时是菱形（:337-345）。
- 其余 `.node` 是矩形，圆角取 `border-top-left-radius`（:372-376）。
- `.node` 里不是 `.tl` 的子元素有上边框时画一条横分隔线，文字按它的 `text-align` 对齐（:379-394）；类图属性栏、状态内部活动这样写（grid-figures.mjs:558-580）。
- `.node.note` 的文字左对齐、不加粗（export-html-to-svg.mjs:377，:397）。
- `.lbl` 的文字带白底，`.ttl` 的不带（:404-409）。
- 这一模式里所有线和框都写死为黑线白底，不读 CSS 颜色（:243-247，:304，:315-375，:423-447）；文字颜色取计算样式（:98）。
- 不属于上面这些 class 的子元素被忽略（:232-409 只处理这几类）。

#### 甲 3.3 layer-diagram 模式（层次框图）

- 根是页面上第一个 `.diagram`，页面上不能有任何 `svg`（:1267-1273）。
- 从根开始逐层遍历，隐藏或透明的元素跳过（:665-670）。
- `.cylinder` 是数据源圆柱，顶面高度和位置取 `::before` 的计算样式，文字加粗（:677-698）；gen-layers 写的是 `top:-10px; height:20px`（bid/scripts/figure/gen-layers.mjs:235-238）。
- `.layer-name` 是层名框：写一个无框透明形状承载文字，只在有边框的那几侧画线，文字加粗（export-html-to-svg.mjs:702-728）；gen-layers 用竖排写层名（gen-layers.mjs:220-221）。
- `.atom` 和 `.side-box` 是方框，颜色、线宽、圆角取计算样式，文字加粗（export-html-to-svg.mjs:732-742）。
- `.support` 和 `.zone-name` 只取文字（:745-747）。
- 上面几类处理完不再进入子元素（:698，:728，:742，:747）。
- 其他元素四边都有边框时画成矩形，上边框为 dashed 时是 `5 4` 虚线（:751-766），`.layer`、`.zone` 靠这一条（gen-layers.mjs:226）。
- 文字只在上面列出的几类元素里收集（export-html-to-svg.mjs:697，:727，:741，:746）。
- 这一模式的颜色取计算样式（:683-684，:734-735，:756-757）。
- gen-layers 一个文件可以写多张图，每张一个 `.diagram`（gen-layers.mjs:190；bid/references/diagrams-and-visio.md:68）。
- 实跑：两张图的页面只导出了第一张，静态页里找不到第二张图的“第一原子框”等文字（命令见甲 1，`grep -c 第一原子框 T/bidfig/static/layers-sample.html` 输出 0）。
- 技能文档要求另外放好单图 `.html` 供转 Visio（diagrams-and-visio.md:69），但没有脚本生成单图页面。

#### 甲 3.4 svg 模式（纵向组成图、甘特图、手写部署图、Mermaid）

- 只依赖页面里有 `svg`，优先 `.diagram` 里的那个（:1267）。
- 宽高取 `viewBox`，没有时取元素的实际大小（:1256-1263）。
- 遍历时跳过 defs、marker、clipPath、mask、pattern、symbol、style、title、desc、渐变和 metadata（:782）。
- `g`、`a`、`switch` 只往下走（:1224-1227）。
- 变换用浏览器算出的屏幕矩阵压平（:789-791）。
- `<use>` 递归展开（:1228-1241）。
- `text` 和 `foreignObject` 按字符位置收集成文字，颜色、字号、粗细取计算样式（:1242-1245，:1050-1109）。
- rect、circle、ellipse、polygon、line、polyline、path 按几何输出；path 按 M/m 拆成子路径，采样后化简（:1111-1172，:851，:974-999）。
- 闭合或带填充且首尾相接的子路径输出成多边形，不判是不是矩形、椭圆（:1155-1156）。
- marker 的类型先查登记表，Mermaid 的 id 会先去掉 `mermaid-<数字>_` 前缀（:793-796）；查不到时按 marker 里的图形推断（:797-809）。
- 纵向组成图、甘特图写成 `<div class="diagram" id="…"><svg viewBox="…">`（gen-composition.mjs:1310，:1348；gen_gantt.mjs:840，:878）。
- 组成图和甘特图里的 `data-box-id`、`data-role`、`data-for` 导出器都不读（只在 gen-composition.mjs 自己的检查里用，:1443-1480）。
- 部署图是手写的白底黑线 SVG，仓库里没有生成脚本，也没有样例（diagrams-and-visio.md:10）。

#### 甲 3.5 各图种的结论

| 图种 | 出图脚本 | 走哪条路 | 结论 | 依据 |
|---|---|---|---|---|
| 层次框图 | gen-layers.mjs | layer-diagram | 专门分支；一页多张图时只转第一张 | :657-778；实跑 |
| 纵向组成图 | gen-composition.mjs | svg | 通用路径，能转 | 实跑 28 形状、3 条连接线 |
| 时序图 | gen-figure.mjs | css-figure | 专门分支 | 实跑 |
| 活动图 | gen-figure.mjs | css-figure | 专门分支 | 实跑 |
| 状态图 | gen-figure.mjs | css-figure | 专门分支 | 实跑 |
| 类图 | gen-figure.mjs | css-figure | 专门分支 | 实跑 |
| 组件图 | gen-figure.mjs | css-figure | 专门分支 | 实跑 |
| 甘特图 | gen_gantt.mjs | svg | 通用路径，能转，但网格竖线被转成连接线 | 实跑 |
| Mermaid（spd 的 7 个样例） | spd 的 Mermaid 页面 | svg | 通用路径，能转但明显退化 | 实跑，见甲 4 |
| 手写部署图 SVG | 没有 | svg | 通用路径 | 只读了代码，仓库里没有样例 |
| 将来的 HTML+CSS 用例图、部署图 | 还没有（AGENTS.md:40 要求补上） | 无 | 不能转 | 判断：人形、三维节点等现有 class 都不认识，需要在第 1 步加分支 |

#### 甲 3.6 转 Visio 拆进两个技能：第 1 步放画图，第 2、3 步放出稿工具

- 这个分法是 AGENTS.md:56 记下的主会话建议，列在“还没定的”里。

结论一：第 2、3 步对静态 SVG 的全部约定，也就是两个技能之间的格式。

- 文件：`.html` 或 `.htm`，用正则取第一个 `<svg>…</svg>`，再按 XML 解析，HTML 命名实体先转成字符（html_to_vsdx.py:700-710，:736）。
- 文件名：vsdx 与静态页面同名（:724）；check_vsdx.py 按同名到静态目录找 `<名>.html`（check_vsdx.py:91）。
- 页面里 `<title>` 的内容是 Visio 的页名，没有时用文件名（html_to_vsdx.py:703-704，:725；vsdx_writer.py:496）。
- 页面里 `<style>` 的规则会生效，选择器只认“元素名”“.class”“元素名.class”（html_to_vsdx.py:52-67，:702）。
- 坐标：`viewBox` 的四个数是原点和宽高，没有 `viewBox` 时取 `width`、`height`，再没有时按 1000×600（:713-717）。
- 坐标：所有图元减去 `viewBox` 原点，1 个用户单位等于 1 个 CSS 像素，按每英寸 96 像素换算（:722；vsdx_writer.py:16，:94-95）。
- 页面尺寸检查也按 `viewBox` 宽高除以 96（check_vsdx.py:92-96）。
- 变换只认 `translate`、`scale`、`matrix`，其余（如 rotate）静默忽略（html_to_vsdx.py:153-166）。
- `rect`：x、y、width、height、rx（或 ry）→ 方框，rx 大于 0 时是圆角（:378-383，:583-584）。
- `circle`、`ellipse` → 椭圆框（:384-390）。
- `polygon`：4 个点、有填充、是轴对齐矩形 → 方框；是菱形 → 菱形框；其余 → 闭合线条（:391-408）。
- `polygon`（其他情况）、`polyline`、`line` → 线条（:409-420）。
- `path`：只认 M、L、H、V、Z，曲线和弧只取终点，按子路径拆成多条线（:311-350，:421-423）。
- `g`：带 `data-shape="cylinder"` 时读 `data-x`、`data-y`、`data-w`、`data-h`、`data-cap-h` 生成圆柱，不看它的子元素（:371-377）；其余 `g` 只往下走（:427-428）。
- `text`：`x`、`y` 是第一行；每个带 `x` 或 `y`（或 `dy` 改变了 y）的 `tspan` 起一行（:431-451）。
- 文字的字号取 `font-size`（数字，单位像素），颜色取 `fill`，`font-weight` 为 bold、bolder 或不小于 600 时加粗（:190-192，:439）。
- 文字的对齐取 `text-anchor`（start、middle、end）（:455）。
- `paint-order` 含 stroke 且 `stroke` 有颜色时，文字是带底色的单独文字（:452-454，:501-503，:605-606）。
- 文字宽度按字符类别估算，不量实际字形（:173-187）；文字上下范围按基线上 0.88 倍字号、下 0.26 倍字号算（:226）。
- 不读 `font-family`，Visio 里一律用微软雅黑（vsdx_writer.py:17）。
- 跳过 defs、marker、pattern、clipPath、mask、title、desc、style、渐变、symbol、metadata（html_to_vsdx.py:35-36，:365-366）。
- `use` 不展开，`foreignObject` 里的文字不收（:363-428 没有这两种处理）。
- 读的样式属性：fill、stroke、stroke-width、stroke-dasharray、font-size、font-weight、text-anchor、paint-order、marker-start、marker-end，可写在属性、class 规则或 `style` 里（:27-31，:74-84）。
- `display:none`、`visibility:hidden` 的元素跳过（:369-370）；`opacity` 读进来但没有用（:29 之外没有出现）。
- 颜色认少数英文名、`#rgb`、`#rrggbb`、`rgb()`、`rgba()`（透明度丢掉），`url(#图案或渐变)` 折成平均色或第一个色标，其余一律当黑色（:94-114，:123-144）。
- `stroke-dasharray` 原样写成 Visio 虚线（:569-571）。
- marker：`marker-start`、`marker-end` 写成 `url(#<名>)`，名字是 filled-triangle、hollow-triangle、filled-diamond、hollow-diamond、open-arrow、filled-circle 之一时用对应线端，其余一律当实心三角（:26，:613-617；vsdx_writer.py:21-22）。
- `<defs>` 里 marker 的图形第 2 步不看，只认名字（html_to_vsdx.py:35，:365）。
- 文档顺序有意义：文字只会并入在它之前出现的框（:461）。
- 方框里的文字要 `text-anchor="middle"`、各行 x 与框中心相差在 max(4, 框宽 3%) 以内，才算居中（:465-467）。
- 连线端点离框边或框中心 5 像素以内才粘连（:25，:620-657）。

结论二：第 2、3 步不按图的种类分支，也不认出图脚本的类名。

- 三个文件里搜不到 figure、diagram、layer、atom 等图种词或出图脚本的类名（对 html_to_vsdx.py、vsdx_writer.py、check_vsdx.py 做 grep，只命中 Python 的 class 关键字和下面这一处）。
- 唯一的 `data-` 标记是圆柱的 `data-shape="cylinder"` 及 5 个尺寸属性（html_to_vsdx.py:371-377），它由第 1 步生成（export-html-to-svg.mjs:1293-1300），不是出图脚本写的。
- 另一个硬约定是 6 个 marker 名字（html_to_vsdx.py:26），也由第 1 步写出（export-html-to-svg.mjs:23-30，:1308-1312）。
- 文件头提到了 UML 图、层次框图、部署图（html_to_vsdx.py:6-7），代码注释提到“左侧竖黑条”“立体斜顶/侧面”“图标内部的短线”（:397，:621，:681），但都是按几何条件判断，没有图种分支。
- check_vsdx.py 只读 vsdx 包和静态页面里的第一个 `viewBox`（check_vsdx.py:91-96）。
- 判断：第 2 步的阈值（5 像素粘连、6 像素细条、20 像素图标线、居中容差）是按第 1 步输出的几何调出来的，两边通过几何习惯耦合，不通过名字耦合。

结论三：第 1 步三种模式各自依赖出图脚本的什么，以及它从 `../figure/lib` 引用了什么。

- 从 `../figure/lib` 只引用了 `launchBrowser`（export-html-to-svg.mjs:21）。
- html-kit.mjs 里的常量（如圆柱顶高 `CYLINDER_CAP`，html-kit.mjs:28）和 class 名都没有引用，导出器把这些名字以字面量写在自己代码里，圆柱顶高从 DOM 量（export-html-to-svg.mjs:207-221）。
- css-figure 依赖：`.figure`、`data-type`、可选的一层无 class 包装、`.ln`（及 `.dh`、`.dv`、`.ll`、`.fold`）、`data-edge` 的取值规则、`.ah`、`.sl` 的行内样式写法、`.cap`、`.node`（及 `.dot`、`.cyl`、`.note`、子元素 `.dot`、子元素 `.tl`）、旋转 45 度的菱形写法、`.lbl`、`.ttl`、`.t15`（详见甲 3.2）。
- layer-diagram 依赖：`.diagram`、`.cylinder` 和它的 `::before`、`.layer-name`、`.atom`、`.side-box`、`.support`、`.zone-name`、“四边有边框的元素是框”这条规则（详见甲 3.3）。
- svg 依赖：页面里有 `svg`（优先 `.diagram svg`）、`viewBox`、Mermaid 的 marker 命名（详见甲 3.4）。
- 三种模式都靠浏览器算出的位置和计算样式，所以依赖 CSS 的最终效果，不依赖 HTML 写法本身（判断：出图脚本改了 CSS 写法而效果不变时，导出器多数情况仍然可用；但 `.sl` 读的是行内样式而不是计算样式，是例外）。

结论四：这样分时漏的和行不通的地方。

- check_vsdx.py 不用原始的图 HTML，但要用第 1 步的输出：它到静态 SVG 目录读同名 `.html` 的 `viewBox`（check_vsdx.py:91-96）。
- 判断：所以出稿工具调用第 3 步时手里必须还有第 1 步的静态目录；两步若不在同一次任务里跑，静态目录要留着，或改成从 vsdx 自身取尺寸。
- 加粗在第 1 步定：css-figure 按 `data-type` 和 `.t15` 加粗（export-html-to-svg.mjs:204-205，:377），层次框图的圆柱、层名、原子框、侧栏框强制加粗（:697，:727，:741），其余按计算样式（:99-100，:1062）。
- 第 2 步只是把 `font-weight` 照搬成 Visio 的粗体（html_to_vsdx.py:250-251；vsdx_writer.py:105）。
- 也在第 1 步定的效果：线框颜色（css-figure 写死黑白，见甲 3.2）、虚线样式（写死 `5 4`，:247，:433，:449，:759）、箭头种类的识别和端点位置（:455-591，:793-830）、圆柱和菱形的识别、标签白底（:405）、文字对齐（:102，:176，:393，:397）、竖排文字拆成每字一行（:131-143）、字号（取计算样式，:97）。
- 在第 2 步和写包时定的效果：字体微软雅黑（vsdx_writer.py:17，:535-541）、文档语言（:542）、文字边距（:246，:255）、箭头对应的 Visio 线端和大小（:21-22，:345-348，:426-427）、文字并入形状的规则（html_to_vsdx.py:496-541）、粘连规则（:620-695）、多边形何时成为形状（:395-408）、多行文字的行距（:236-240，:589-591）。
- 判断：“改 Visio 里的效果只动出稿工具”不完全成立，加粗、颜色、虚线、箭头种类改了要动画图里的第 1 步。
- 两边有一个隐含的数值约定：第 1 步把基线写在行中心下方 0.31 倍字号（export-html-to-svg.mjs:32，:1317），第 2 步按基线上 0.88、下 0.26 倍字号推回文字中心，正好也是 0.31（html_to_vsdx.py:226）。
- 判断：这个 0.31、5 像素粘连容差、“框先于字”的顺序都应写进两技能之间的格式说明，否则一边改了另一边会悄悄失效。
- 命名横跨两个技能和 Word：第 1 步的静态页跟原 HTML 同名（export-html-to-svg.mjs:1395），vsdx 跟静态页同名（html_to_vsdx.py:724），Word 按 PNG 的文件名找 vsdx（bid/scripts/word/build_docx.py:752-765），而 PNG 名字由画图脚本定。
- 层次框图的 PNG 按图的 id 命名（bid/scripts/figure/check-layers.mjs:124），vsdx 按 HTML 文件名命名，两者对不上；实跑 check-layers 得到 `layers-one.png`、`layers-two.png`，而 vsdx 只有 `layers-sample.vsdx`。
- AGENTS.md:40 说画图一律用 HTML+CSS，转 Visio 属于出稿，已有的 Mermaid 图不重画、照样要能转成 Visio。
- 判断：按这个分法，Mermaid 的第 1 步要放进画图，而画图里不再有别的 Mermaid 内容，归属说不通。
- AGENTS.md:13 说只要转 Visio 时直接用共用技能，而共用技能之间互不调用。
- 判断：按这个分法，出稿工具自己从图 HTML 走不到 vsdx，单独转 Visio 要先用画图跑第 1 步，再用出稿工具跑第 2、3 步。
- 判断：若改成画图出图时顺带写出静态 SVG，又与“转 Visio 只在出稿时做”（AGENTS.md:40）和“定稿前严禁提前转”（bid/references/diagrams-and-visio.md:94）不合，而且图改了以后静态 SVG 可能过期。
- 投标版第 1 步不等 Mermaid 渲染完成（export-html-to-svg.mjs:1390-1391）；这次 7 个样例在 load 之后都已渲染好（`T/tools/inspect-mermaid.mjs` 实测 `data-rendered` 都是 1），判断：图大或机器慢时可能取到半成品。
- 第 1 步引用 `../figure/lib/launch-browser.mjs`，放在画图里能保持这个相对路径；判断：出稿工具若还要用浏览器（例如 sd 的 html-to-pdf.mjs 量页数，见乙 8），就得自带一份启动代码，因为共用技能之间不互相调用（AGENTS.md:13）。
- 第 2 步能读的比第 1 步写的多：第 1 步只写 rect、ellipse、polygon、polyline、text/tspan 和圆柱 `g`（export-html-to-svg.mjs:1287-1329），第 2 步还认 line、path、circle、变换、class 样式；判断：格式说明应以第 1 步写出的子集为准。

实跑佐证：静态 SVG 这一层确实能当两边的分界。

- 命令：`python3 -B bid/scripts/visio/html_to_vsdx.py T/mm/spd-static -o T/mm/spdstatic-bidconv`，再 `python3 -B bid/scripts/visio/check_vsdx.py T/mm/spdstatic-bidconv T/mm/spd-static`。
- `T/mm/spd-static` 是软件项目文档版第 1 步（export-svg.mjs）的输出。
- 结果：7 个全部通过，形状和粘连连接线的数目与软件项目文档版自己的第 2 步完全相同（activity 32/14、class 67/7、component 35/10、deployment 32/6、sequence 73/0、state 31/8、usecase 52/4）。

### 甲 4 软件项目文档的 Mermaid 图能否用投标版流水线转

- 能转，实跑过；check_vsdx 全部通过，但类图、组件图、状态图、时序图的结构明显退化。
- 准备：把 spd/assets/examples 的 7 个页面拷到 `T/mm/diagrams`，把 `T/node/node_modules/mermaid/dist/mermaid.min.js` 和 spd/assets 的 diagram.css、diagram.js 拷到 `T/mm/diagrams/assets/`。
- 软件项目文档版命令：`node spd/scripts/render.mjs T/mm/diagrams T/mm/images`，`node spd/scripts/visio/export-svg.mjs T/mm/diagrams T/mm/spd-static`，再对 `T/mm/spd-static` 跑第 2、3 步，输出到 `T/mm/spd-vsdx`。
- 投标版命令：`node bid/scripts/visio/export-html-to-svg.mjs T/mm/diagrams T/mm/bid-static`，再用投标版第 2、3 步，输出到 `T/mm/bid-vsdx`。
- render.mjs 的结果：7 张都渲染成功，宽×高为 activity 499×1039、class 1085×573、component 845×1279、deployment 1000×722、sequence 1388×1246、state 631×704、usecase 1004×770。
- 投标版导出时 7 张都走 svg 模式。

| 样例 | spd 形状/粘连 | bid 形状/粘连 | 用 analyze.py 看到的差别 |
|---|---|---|---|
| activity | 32/14 | 34/13 | 终止节点在 bid 里成了 16 点多边形，不是形状 |
| class | 67/7 | 149/0 | Mermaid 把类框画成 path；bid 只剩 2 个带字方框，85 条两点线段、43 段单独文字，没有连接线 |
| component | 35/10 | 239/9 | 圆柱 path 有上百个 M 命令，bid 按 M 拆成 202 条两点线段 |
| deployment | 32/6 | 39/6 | bid 有 5 个空的分组框，组标题没有并进去（带字方框 13 对 8） |
| sequence | 73/0 | 86/0 | spd 有 14 个 #333333 实心小圆托着序号；bid 没有圆，#cccccc 的序号字留在白底上几乎看不见 |
| state | 31/8 | 39/5 | 带字方框 7 对 3，粘连 8 对 5 |
| usecase | 52/4 | 52/1 | 粘连 4 对 1 |

- 序号字颜色是两边静态页里实际的值：两版各有 14 段 `fill="#cccccc"` 的文字，只有 spd 版另有 14 个 `fill="#333333"` 的 ellipse。
- 我截了 bid 版类图静态页的图看过：类框和文字位置大体正确，自关联的回线显示不完整。
- 原因都在第 1 步：bid 的 svg 模式不判形、不延长端点、丢掉圆点 marker（见甲 2），第 2 步拿到的是散线。
- 反过来，spd 第 1 步加投标版第 2、3 步的结果与 spd 全流程相同（见甲 3.6 末尾）。
- spd 第 1 步不能处理投标版的图：命令 `node spd/scripts/visio/export-svg.mjs T/bidfig/html …` 在组成图上报“comp-example.html: 等待渲染超时”，退出码 1，因为投标版页面不写 `data-rendered`。

### 甲 5 check_vsdx.py

- 两份逐字节相同，md5 都是 `13a43e2c…`。
- 检查内容类型：每个部件都登记了，登记的部件都存在（check_vsdx.py:27-32）。
- 检查每个 XML 部件良构（:34-40）。
- 检查根关系文件存在，每条关系的目标存在（:42-53）。
- 检查形状编号不重复，引用的主控形状存在（:56-64）。
- 检查数值单元格都是有限数（:65-71）。
- 检查连接：起点是连接线主控形状，目标形状存在，连接点存在，目标单元格只能是 PinX 或 `Connections.Xn`（:73-89）。
- 检查页面尺寸等于静态页面 `viewBox` 宽高除以 96（:90-96）。
- 用法 `check_vsdx.py <vsdx 目录> <静态 SVG 目录>`，逐个打印“通过/不通过、形状数、粘连连接线数”，有不通过时退出码 1（:100-116）。
- 不检查图的内容是否与源图一致，也不检查文字。

### 甲 6 两个 vsdx_template/

- 完全相同：`diff -r bid/scripts/visio/vsdx_template spd/scripts/visio/vsdx_template` 没有输出。

## 乙 Markdown 转 Word

### 乙 1 支持的 Markdown 写法和拒绝方式

实跑：

- 两版都用同一份严格符合 spd 约定的样例 `T/word/doc/spd-sample.md`（文档名、修订记录表、两级目录、`##` 到 `####` 标题、无序列表、有序列表、带表注的表、一张图，图配 `images/activity.png` 和 `vsdx/activity.vsdx`）。
- `T/venv/bin/python -B spd/scripts/word/build_docx.py <样例>` 输出“已生成 spd-sample.docx：标题 4，表格 2，图 1”。
- `T/venv/bin/python -B bid/scripts/word/build_docx.py <样例> -o <输出>` 成功，嵌入 1 个 Visio 对象，4 对节书签。
- 另写了一份投标写法的样例 `T/word/feat/feat.md`（加粗、行内与块级公式、公文三级编号、嵌套列表、代码块、引用、行内 HTML、行内代码、单元格 `<br>`、六级标题、偏离表）。
- bid 生成结果：“标题 4 | 数据表 2 | 图（Visio OLE 1，PNG 0）| 公式（OMML 3，原文回退 0）| 节书签 3 对，偏离表页码引用 3 项（PAGEREF 域 6 个）”，bid 检查通过。
- 用 python-docx 读回 bid 的结果：代码块的三行、引用、行内 HTML、行内代码都原样成了正文段落，嵌套的两级无序列表成了同一级。
- 对 spd 版逐条试了 18 种写法：在合法样例的一段后面各插一种，单独生成。

| 写法 | 投标版 | 软件项目文档版 |
|---|---|---|
| 文档名 | 第一个非空行是不以数字开头的 `#` 标题时当文档名，否则文档名用“投标技术方案”（build_docx.py:480-488） | 第 1 行必须是 `# 文档名`，否则报错（spd build_docx.py:96-99） |
| 标题级别 | `#` 到 `######`；有文档名时 `##` 是标题 1，`######` 是标题 5（:70，:565-566） | `##` 到 `#####` 是标题 1 到 4，`######` 报“不支持的写法：六级及以下标题”（:58，:70，:112；实跑） |
| 修订记录、目录 | 认作前置标题（:548-564） | 两个都要有，且依次在正文之前，否则报“修订记录、目录必须依次位于正文之前”（:116-119，:183；实跑 feat.md 就报在第 3 行） |
| 目录列表 | 解析后丢弃，Word 目录按正文标题重新生成并带估算页码（:552-563，:1335-1336，:1002-1050） | 两级列表，必须与正文标题 1、2 逐条一致，否则报错（:161-189） |
| 段落 | 其他行都当段落，不拒绝（:631-632） | 块之间必须空一行，否则报“块与块之间必须空一行（图注除外）”（:108-109；实跑） |
| 加粗 | `**…**` 转粗体，整行加粗的 `**1. …**` 当一级条目（:78，:82-84，:601-622） | 报“不支持的写法：加粗”（:64；实跑） |
| 行内代码、代码块 | 不认，原样当正文（实跑） | 报“不支持的写法：行内代码或代码块”（:65；实跑） |
| 引用 | 不认，`>` 原样留在正文（实跑） | 报“不支持的写法：引用”（:67；实跑） |
| 行内 HTML | 不认，原样当正文；只有单元格里的 `<br>` 认（:76，:1148-1154；实跑） | 正文里报“不支持的写法：行内 HTML”（:66；实跑）；表格数据行里不查，`<br>` 原样写进单元格（:128-133；实跑） |
| 无序列表 | `-`、`*`、`+` 都认，缩进被忽略，嵌套变成同一级，文字前加“•  ”（:81，:629-630，:1384-1385；实跑） | 只认顶格 `- `；`*`、`+` 报错；缩进行报“不支持的写法：缩进的行（只有目录的下级条目可以缩进）”（:60，:68-69；实跑） |
| 有序列表 | 公文三级：`1. `、`（1）`、`a. `（:77-80，:613-628） | 只认 `1. `；`（1）`、`a. ` 不报错，当普通段落（:59，:148-153；实跑） |
| 表格 | 分隔行可有可无；列数不齐时补空格子；单元格支持加粗、公式、`<br>`（:571-584，:1137，:1144-1154） | 必须有表头、分隔行和至少一行数据，列数必须一致（:199-205） |
| 表注 | 表前一段符合 `表 X-Y 名称` 时升为表注，没有也行（:74，:580-582） | 除修订记录表外必须有“表注、空行、表格”，否则报错（:206-214） |
| 图片与图注 | 任意路径；下一行与替代文字相同或是 `图 X-Y 名称` 时当图注，否则用替代文字（:73，:586-596） | 必须写成 `![图 x-y 名称](images/<小写字母数字连字符>.png)`，下一行必须与替代文字相同（:56，:134-142；实跑 jpg、大写文件名、缺图注都报错） |
| 公式 | 行内 `$…$`、`\(…\)`，块级 `$$…$$`、`\[…\]`，转成 Word 公式，失败时保留原文（:82-84，:501-536，:1066-1075） | 不认也不拒绝，原样当文字（实跑） |
| 目录域 | 由 JSON 定级别（见乙 2）；`--include-toc` 在没有目录时自动插入（:1410-1415） | 固定 `TOC \o "1-2"`（:445） |
| 封面 | 没有，只有一个“标题”样式的文档名段落（:1327-1328） | 没有，只有一个“标题”样式的文档名段落（:567） |
| 页眉 | 不写页眉（全文件只处理页脚，:374-408） | 不写页眉（:365-380） |
| 页脚 | 页码，带可配置的前后缀（:374-408） | 固定“— 页码 —”（:372-380） |

- 投标版的“拒绝”只有这些：找不到图（:1233-1234）、visio 模式缺 vsdx（:1238-1239）、偏离表引用了不存在的节（:1094-1095）、表格行不以 `|` 开头结尾（:462-465）、图不是 PNG（:447-451）；都在入口统一报“生成失败：…”，退出码 1（:1465-1469）。
- 软件项目文档版遇到不合约定的写法时报“<文件名>：第 N 行：<原因>”，退出码 1，不生成文档（spd build_docx.py:74-80，:583-587）。
- 软件项目文档版一次可以给多个 md，遇到第一个出错的就停（:576-589）。
- 软件项目文档版的禁写检查放在标题判断之后、表格解析之前，所以标题行和表格第 2 行以后不受检查（:110-133）。

### 乙 2 投标版样式 JSON 的字段

- 文件是 bid/assets/default-docx-style.json，`--style` 给的 JSON 按字段深度合并到它上面（build_docx.py:68，:99-114）。
- check_docx.py 用同样的办法读同一份 JSON 作为期望值（bid/scripts/word/check_docx.py:57-72，:608，:618）。

| 字段 | 缺省值（行号） | 含义与在 build_docx.py 里的用处 |
|---|---|---|
| `_comment` | 说明文字（:2） | 代码不读 |
| `page.width_cm`、`page.height_cm` | 21、29.7（:4-5） | 纸张大小（:334-343） |
| `page.margin_top_cm` 等四个边距 | 2.5、2.5、2.0、2.0（:6-9） | 页边距（:338-347）；上下边距还用于估算页码（:823-824） |
| `page.header_distance_cm`、`page.footer_distance_cm` | 1.5、1.5（:10-11） | 页眉、页脚距边界（:348-349） |
| `fonts.latin` | Times New Roman（:14） | 所有样式的西文字体（:176，:378，:1005） |
| `fonts.body_east_asia`、`fonts.heading_east_asia` | 宋体、黑体（:15-16） | 代码不读（grep 没有命中；表格用的是另一个 `table.body_east_asia`，:318） |
| `line_spacing.rule`、`.multiple` | auto、1.5（:19-20） | 全局行距，用在文档默认、正文、标题、文档名、目录标题、目录条目、表题、图题、列表上（:117-130，:193-280，:328-331） |
| `line_spacing.value_pt` | 缺省文件里没有，代码缺省 22（:121） | `rule` 为 exact 时的固定行距 |
| `body.east_asia`、`.size_pt`、`.bold` | 宋体、12、false（:23-25） | 正文和文档默认字体字号（:184-203） |
| `body.left_indent_chars`、`.right_indent_chars`、`.first_line_indent_chars` | 0、0、2（:26-28） | 正文与各级列表的缩进（:204-216，:328-331） |
| `body.align` | both（:29） | 正文对齐（:200，:215） |
| `body.space_before_pt`、`.space_after_pt` | 0、0（:30-31） | 正文段前段后（:196） |
| `doc_title.*` | 黑体 18 加粗居中，段前 12 段后 18（:33-40） | 文档名“标题”样式（:219-224） |
| `headings."1"`～`"6"` 的 `east_asia`、`size_pt`、`bold`、`space_before_pt`、`space_after_pt` | 一至四级黑体 12 不加粗，五、六级宋体 12 加粗（:42-47） | 标题 1 至 6（:227-239）；缺某级时用三级的值（:228） |
| `headings."N".page_break_before` | 只有一级为 true（:42） | 段前分页（:229）；一级的值还决定第一个一级标题是否抑制分页（:1316，:1360-1368） |
| `headings."1"` 的字体字号 | 同上 | 同时用作“目录标题”样式的字体字号（:242-248） |
| `page_number.east_asia`、`.size_pt`、`.align`、`.prefix`、`.suffix` | 宋体、10.5、center、空、空（:50-54） | 页脚页码（:374-408） |
| `table_caption.*` | 黑体 12 不加粗居中，段前 4 段后 2（:57-62） | 表题样式（:267-273） |
| `figure_caption.*` | 黑体 12 不加粗居中，段前 2 段后 4（:65-70） | 图题样式（:274-280） |
| `table.show_all_borders`、`.border_color`、`.border_size_pt` | true、000000、0.5（:73-75） | 数据表框线（:1112-1118） |
| `table.header_east_asia`、`.header_size_pt`、`.header_bold`、`.header_align` | 黑体、10.5、false、center（:76-79） | 表头样式（:320-325） |
| `table.header_fill` | 空（:80） | 表头底纹，空时不加（:1119，:1135） |
| `table.body_east_asia`、`.body_size_pt`、`.body_align` | 宋体、10.5、left（:81-83） | 表内文字样式（:315-319） |
| `table.cell_space_before_pt`、`.cell_space_after_pt` | 0、0（:84-85） | 表内段前段后（:300-301） |
| `table.cell_line_spacing_rule`、`.cell_line_spacing_multiple` | auto、1.0（:86-87） | 表内行距（:302-313） |
| `table.cell_line_spacing_pt` | 缺省文件里没有，代码缺省 18（:306） | 表内 exact 行距 |
| `figure_table.enabled` | true（:90） | 图放进 1 列 2 行的图框表，false 时放成两个段落（:1245，:1290-1293） |
| `figure_table.show_borders`、`.border_color`、`.border_size_pt` | false、000000、0.5（:91-93） | 图框表框线（:1256-1261） |
| `figure_table.max_height_cm` | 21（:94） | 图的最大高度（:1243） |
| `figure_table.embed_mode` | auto（:95） | `--embed-mode` 的缺省值（:1462） |
| `toc.levels` | "1-3"（:98） | 目录域的 `\o` 级别和收录的最大级别（:1004，:1015，:1032，:1312-1313）；目录样式只建 1 到 3 级（:257） |
| `toc.exclude_from_page_count` | true（:99） | 目录单独分节、不编页码、正文从 1 起编（:1314，:1337-1340，:1417） |
| `toc.page_break_after` | true（:100） | 不单独分节时，目录后第一个标题分页（:1315，:1341-1342） |
| `toc.indent_step_twips` | 0（:101） | 目录每级的左缩进（:251，:258） |
| `toc.leader` | dot（:102） | 目录前导符（:250，:255） |
| `toc.east_asia`、`.size_pt`、`.bold` | 宋体、12、false（:103-105） | 目录条目字体（:252-256，:1006-1009） |

### 乙 3 软件项目文档的版式能否用投标版 JSON 表达

- 依据：软件项目文档版写死的值（spd build_docx.py:42-54，:272-405，:419-530），版式说明在 spd/references/word.md:41-52。
- 实跑：在 `T/word/spd-like-style.json` 里按 spd 的值写了覆盖项，用 bid 的 build_docx.py 加 `--style` 生成，bid 检查通过，再用我写的 `T/tools/compare_docx.py` 与 spd 生成的文档逐项比样式、页面和表格。
- 实跑：用 spd 的 check_docx.py 检查这份 bid 生成的文档，结果“不通过，34 项”，问题见乙 6 末尾。

| 项目 | 软件项目文档版的值 | 投标版 JSON 字段 | 结论 |
|---|---|---|---|
| 纸张 | A4（spd :43） | `page.width_cm`、`height_cm` | 能表达 |
| 页边距 | 上下 2.54、左右 2.8 cm（:42-43） | `page.margin_*` | 能表达（实跑一致） |
| 页眉页脚距离 | 851、992 twips，即 1.5、1.75 cm（:371） | `page.header_distance_cm`、`footer_distance_cm` | 能表达（实跑一致） |
| 字体 | 中文宋体、黑体，西文 Times New Roman（:46-48） | `body.east_asia`、各处 `east_asia`、`fonts.latin` | 能表达 |
| 字符间距与字距调整 | 每个样式写 `spacing 0`、`kern 0`，文档默认 `kern 2`（:277，:313） | 无 | 不能表达（判断：影响很小） |
| 正文字号 | 小四 12 磅（:318） | `body.size_pt` | 能表达 |
| 正文行距 | 1.5 倍（:319） | `line_spacing.multiple` | 能表达 |
| 正文段距、缩进、对齐 | 段后 3 磅，首行缩进 2 字符，两端对齐（:319-320） | `body.space_after_pt`、`first_line_indent_chars`、`align` | 能表达 |
| 文档名 | 黑体小二 18 磅加粗居中，段前 12 段后 18，单倍行距（:321-322） | `doc_title.*` | 部分能：单倍行距不能，投标版用全局行距（bid :222；实跑 spd 1 倍、bid 1.5 倍） |
| 标题 1～4 | 黑体三号、四号、小四，宋体小四加粗；段距 18/9、12/6、9/3、6/3 磅；1.5 倍（:323-332） | `headings."1"`～`"4"` | 能表达（实跑一致） |
| 标题级别 | `##`～`#####` 对应标题 1～4 | 有文档名时 `##` 对应标题 1（bid :565） | 能表达 |
| 第 1 章分页 | 目录后第一个标题另起一页，其余一级标题不分页（:426-430） | `headings."1".page_break_before`=false 加 `toc.page_break_after`=true | 能表达（实跑没有差别） |
| 目录页分页 | “目录”标题另起一页（:435-436） | 无字段，投标版在“目录”不是首块时自动分页（bid :1332-1333） | 能表达（写死相同） |
| 修订记录、目录标题 | 黑体三号不加粗，段前段后 12 磅，1.5 倍，居中（:333-335） | 字体字号跟 `headings."1"`；加粗和 6 磅段距写死（bid :243-248） | 部分能：字体字号能，不加粗和 12 磅段距不能 |
| 目录级别 | `TOC \o "1-2"`（:445） | `toc.levels`="1-2" | 能表达（实跑一致） |
| 目录条目 | 预先写入 md 目录的条目，不带页码（:438-450） | 无，投标版按标题生成并带估算页码和 PAGEREF（bid :1002-1050） | 不能表达（判断：打开时更新域后两者结果相同） |
| 目录条目样式 | 前导点、右对齐制表位，二级左缩进 2 字符（:338-340） | `toc.leader`、`toc.indent_step_twips`=480 | 部分能：视觉等效，但投标版写 `left=480`，spd 写 `leftChars=200`（实跑） |
| 目录分节 | 不单独分节，页码连续 | `toc.exclude_from_page_count`=false | 能表达（投标版另加了 `pgNumType start=1`，效果相同，实跑） |
| 页脚页码 | 居中“— N —”，9 磅（:372-380） | `page_number.prefix`、`suffix`、`size_pt`、`align` | 能表达（实跑一致；投标版多写了宋体） |
| 页眉 | 不写 | 不写 | 能表达（两边都没有页眉） |
| 图注、表注 | 黑体五号居中，段前 0、段后 10 磅，单倍行距（:336-337） | `table_caption.*`、`figure_caption.*` | 部分能：单倍行距不能（实跑 spd 1 倍、bid 1.5 倍） |
| 图注、表注的样式名 | 都用 Word 内置的“题注”（Caption）（:336，:530，:548） | 投标版用自定义的“表题”“图题” | 不能表达 |
| 表注与表同页 | 表注段落直接设与下段同页（:548） | 投标版写在表题样式里（bid :270） | 能表达（位置不同，效果相同） |
| 图与图注同页 | 图段落样式与下段同页（:341） | 图画框段落样式与下段同页（bid :285） | 能表达 |
| 图段落 | 段前 6、段后 3 磅，单倍，居中（:341） | 写死段前段后 3 磅（bid :285） | 部分能：段前 6 磅不能 |
| 图的放法 | 普通段落加题注段落（:503-530） | `figure_table.enabled`=false | 能表达 |
| 图的最大尺寸 | 宽到版心，高 22 cm（:45，:502） | `figure_table.max_height_cm`=22；宽写死为版心减 200 twips（bid :1242） | 部分能：宽度上限不能 |
| 图一律嵌 Visio | 缺 PNG 或 vsdx 报错（:493-497） | `figure_table.embed_mode`=visio | 部分能：`ui-` 开头的图仍按 PNG 嵌入（bid :1236-1237） |
| 预览图宽高比检查 | 与 Visio 页面相差超过 1% 报错（:500-501） | 无 | 不能表达 |
| 表格宽度与布局 | 通栏、固定列宽（:482-483） | 写死相同（bid :1123-1125） | 能表达（写死相同） |
| 表格边框 | 0.5 磅，8C9BB0（:50，:467） | `table.border_size_pt`、`border_color` | 能表达（实跑一致） |
| 表头 | DCE6F4 底纹，黑体五号加粗居中，跨页重复（:49，:344，:472-473） | `table.header_*`；跨页重复写死（bid :1134） | 能表达（实跑一致） |
| 表内文字 | 宋体五号左对齐，段前段后 1 磅，1.25 倍（:342-343） | `table.body_*`、`cell_space_*`、`cell_line_spacing_*` | 能表达 |
| 单元格边距 | 上下 60、左右 100 twips（:484-485） | 写死 50、90（bid :1126-1127） | 不能表达 |
| 列宽算法 | 字数×220+400，最小 600 不够时报错（:219-251） | 写死字数×210+360，最小 450 不报错（bid :723-749） | 不能表达（实跑同一张表列宽 1060/6832/840 对 990/6962/780） |
| 无序列表 | Word 项目符号编号“●”，左 840 悬挂 360 twips，段后 2 磅（:345，:349-362，:452-457） | 无，投标版是文字前缀“•  ”加正文缩进（bid :331，:1385） | 不能表达 |
| 有序列表 | “N.”加制表符，悬挂缩进（:346，:459-461） | 无，投标版公文一级条目与正文同格式（bid :328） | 不能表达 |
| 表后段落 | 表格后的非标题段落段前 6 磅（:422-423） | 无 | 不能表达 |
| 默认制表位 | 420 twips（:387） | 无，投标版不设，实跑为 720 | 不能表达 |
| 兼容性与属性 | Word 2013 格式、打开时更新域、东亚语言中文、文档属性只写标题（:382-405） | 写死相同（bid :419-443） | 能表达（写死相同） |
| 去掉 Word 2010 样式副本 | 删除 stylesWithEffects（:53，:390-392） | 投标版关系类型 URI 写错，没有删掉（bid :66，:428） | 不能表达（这是投标版的缺陷；实跑 bid 的包多一个 `word/stylesWithEffects.xml`） |

- 不能表达的项归总：列表编号与悬挂缩进、单元格边距、列宽算法与列宽不足报错、表后段前 6 磅、默认制表位、题注样式名、预览图宽高比检查、字符间距设置、删除 stylesWithEffects。
- 部分能表达的项归总：文档名和图注表注的单倍行距、目录标题的不加粗与段距、目录二级缩进的写法、图段落段前、图宽上限、一律嵌 Visio。

### 乙 4 软件项目文档版有、投标版没有的功能

- 严格检查 md 写法，报行号后退出，不生成文档（spd build_docx.py:6-13，:63-80，:90-158）。
- 检查目录与正文标题逐条一致（:179-189）。
- 检查表格结构：表头、分隔行、至少一行数据、列数一致、表注必须有（:192-216）。
- 列宽不足 600 twips 时报错（:249-250）。
- 图片命名约定 `images/<名>.png` 与 `vsdx/<名>.vsdx`，名字只许小写字母、数字、连字符（:56，:493-497）。
- 预览图与 Visio 页面宽高比相差超过 1% 时报错（:500-501）。
- 真正的 Word 项目符号编号和悬挂缩进的有序列表（:349-362，:452-461）。
- 表格后的段落段前 6 磅（:422-423）。
- 默认制表位 420、字符间距和字距调整设置（:277，:313，:387）。
- 正确删除 stylesWithEffects（:53，:390-392）。
- 一次处理多个 md（:576-589）。
- 可以单独拷到文档目录的 `tools/` 下用，只依赖 python-docx（:4；spd/references/word.md:25-28）。
- 投标版不能单独拷：样式 JSON 按 `脚本目录/../../assets/default-docx-style.json` 读，公式转换从同目录导入 math_to_omml.py（bid build_docx.py:50-56，:68，:109-110）。
- 检查脚本逐块对照 md 的文字和表格内容，并逐字节比对嵌入的 vsdx（见乙 6）。

### 乙 5 图怎样进 Word

- 两版都把 vsdx 原文件作为 Visio OLE 对象嵌入，不把 Visio 转成图片；显示用的预览图就是出图时截的 PNG。
- 投标版的 OLE 结构：嵌入部件 `/word/embeddings/Microsoft_Visio_Drawing<n>.vsdx`，内容类型 `application/vnd.ms-visio.drawing`（bid build_docx.py:65，:1198-1204）。
- 投标版的 OLE 结构：VML `v:shape` 里 `v:imagedata` 指向 PNG 预览图，`o:OLEObject` 写 `ProgID="Visio.Drawing.15"`、`Type="Embed"`、`DrawAspect="Content"`、`ObjectID="_<1800000000+n>"`（:1205-1226）。
- 投标版的尺寸：按 Visio 页面大小等比缩小到“版心宽减 200 twips”和 `max_height_cm` 以内，不放大（:1192-1194，:1242-1243）。
- 投标版有一行注释说预览图与页面宽高比偏差超过 3% 时会提示，代码里没有这个检查（:1191）。
- 投标版在三种模式间选：`auto` 有 vsdx 嵌 Visio、没有嵌 PNG，`visio` 缺 vsdx 报错，`png` 一律嵌图片（:1236-1239，:1462；bid/references/assembly-and-word.md:100-122）。
- 投标版里文件名以 `ui-` 开头的图一律按 PNG 嵌入（:1236，:1452）；这是投标版界面原型图的命名约定（bid/references/diagrams-and-visio.md:11）。
- 投标版按 PNG 的文件名找同名 vsdx，依次找 `--vsdx-dir`、`<md 目录>/vsdx/`、`<图所在目录>/../vsdx/`、图旁边（:752-765）。
- 投标版嵌 PNG 时按 192 dpi 折算原大，再按同样的上限缩小（:1299-1306）。
- 投标版的图框：1 列 2 行的表，宽等于版心，固定布局，单元格边距上下 40、左右 60，两行都不跨页，内容垂直居中（:1246-1281）。
- 投标版的图框：第 1 行用“图画框段落”样式放图，第 2 行用“图题”样式放图注，框线缺省隐藏（:1256-1261，:1283-1289）。
- 投标版的图框：`figure_table.enabled` 为 false 时，图和图注是两个相邻段落（:1290-1293）。
- 软件项目文档版：图片行必须引用 `images/<名>.png`，数据取 md 同目录 `vsdx/<名>.vsdx`，两者缺一报错（spd build_docx.py:56，:493-497）。
- 软件项目文档版：预览图与页面宽高比相差超过 1% 报错，显示尺寸按版心宽和 22 cm 等比缩小，不放大（:500-502）。
- 软件项目文档版：图放在“图”样式段落里，下接“题注”样式的图注（:503-530）。
- 实跑：投标版出图脚本截的 PNG 与第 2 步得到的 vsdx 页面宽高比相差 0.00%～0.22%（5 张 UML 图、层次框图的 `layers-one.png` 对 `layers-sample.vsdx`、2 张 Mermaid 图）。
- 判断：所以统一后加上 spd 那条 1% 检查，不会卡住现有的图。
- 层次框图的 PNG 名与 vsdx 名对不上（见甲 3.6 结论四）；按代码，`auto` 模式下这类图会悄悄嵌成 PNG，`visio` 模式下报缺 vsdx（:1237-1239，只读了代码）。

### 乙 6 两个 check_docx.py

| 检查项 | 投标版（bid/scripts/word/check_docx.py） | 软件项目文档版（spd/scripts/word/check_docx.py） |
|---|---|---|
| 依赖与期望值 | 只用标准库；期望值来自同一份样式 JSON，可用 `--style` 覆盖（:4，:57-72，:608） | 只用标准库；期望值写死在 `STYLE_EXPECT`（:32-51） |
| 包结构 | 内容类型、XML 良构、关系目标（:163-189） | 同类检查（:149-176），另查缩略图和 stylesWithEffects 残留（:445-446） |
| 页面与页脚 | 纸张、边距对照 JSON，页脚有 PAGE 域（:255-282） | A4 与边距、页脚“— … —”加 PAGE（:393-447） |
| 样式 | 正文、标题 1～3、表题、图题、表头、表内文字的字体字号行距，正文与列表缩进，目录 1～3 缩进与制表位，图画框段落为自动行距（:255-385） | `STYLE_EXPECT` 里全部样式的全部属性，不用主题字体，内置样式不标自定义，文档默认语言中文（:393-447） |
| 正文内容 | 只比标题、数据表、图框表的数量（:520-525） | 逐块对照 md 的类型和文字，到 10 处不同为止（:246-288） |
| 表格 | 框线、表头跨页重复、表内 PAGEREF 域闭合且指向存在的书签（:527-553） | 通栏、固定布局、网格之和、边框 4/8C9BB0、行不跨页、只有首行跨页重复、tcW 等于网格、表头底纹、单元格样式（:289-318） |
| 图 | 图框表框线、图注文字、OLE 结构、ProgID、ID 不重复、预览图与 PNG 逐字节相同、嵌入部件存在（:555-593） | 段落样式、OLE 属性、ShapeID 对应、ID 格式与不重复、预览图逐字节相同、嵌入数据与 `vsdx/<名>.vsdx` 逐字节相同、部件名、原始尺寸、显示宽高比 0.5% 以内、尺寸上限与按上限缩放（:186-245） |
| 目录 | 目录域级别、条目数与标题一致、每条有制表位和指向存在书签的 PAGEREF、目录单独分节无页脚、正文 `pgNumType start=1`（:400-494） | 目录域 `"1-2"`、目录前和第 1 章前分页（:319-352） |
| 书签 | id 与名字不重复、起止成对、`_SecS_`/`_SecE_` 成对（:400-430） | 不查 |
| 公式 | 统计 OMML 个数（:397-398） | 不涉及 |
| 列表 | 不查 | 项目符号编号为 bullet 且悬挂缩进，不用直接缩进（:319-352） |
| 设置与属性 | 不查 | 兼容模式 15、打开时更新域、themeFontLang、核心属性只写标题（:393-447） |

- 投标版文件头说会检查“与源 .vsdx 逐字节一致”和“单元格内容与 md 一致”（bid check_docx.py:9-10），代码里都没有。
- 投标版接受 `--vsdx-dir`，存进 `self.vsdx_dir` 后再没有用到（:144，:609，:619）。
- 投标版在 `figure_table.enabled` 为 false 时不查任何图：实跑 spd 风格的文档时输出“1×2 图框表 0（Visio OLE 0，PNG 0）”并通过（:524，:557）。
- 实跑：spd 检查 spd 生成的样例输出“通过（嵌入对象 1，表格 2，标题 4，部件 18）”；bid 检查 bid 生成的样例输出“通过 … 部件 19”。
- 实跑：spd 检查 bid 按 spd 风格生成的文档“不通过，34 项”，主要是目录条目带了页码、列表样式名不同、题注样式名不同、图段落样式名不同、样式里显式写了 0 缩进、缺“图”“无序列表”“有序列表”样式、残留 stylesWithEffects。
- 判断：spd 的检查把样式名也当成约定，换成投标版生成后不能直接沿用。
- 两版检查都在系统自带的 Python 3.9.6 下跑通过（`/usr/bin/python3 -B …`）。

### 乙 7 投标版里写死的投标专用内容

影响行为的 9 处：

1. bid/scripts/word/build_docx.py:485：判断首行是不是文档名时，排除“技术响应偏离表”。
2. bid/scripts/word/check_docx.py:81：检查脚本里同一条排除规则。
3. bid/scripts/word/build_docx.py:488：没有文档名时，文档名和文档属性标题都用“投标技术方案”（另见 :434）。
4. bid/scripts/word/build_docx.py:638-650：按“偏离、评分、索引、响应、技术要求、评分项目、评分标准、页码”等关键词识别偏离表、评分索引表。
5. bid/scripts/word/build_docx.py:653-662：从页码单元格里取“X 节”，允许“详见”字样。
6. bid/scripts/word/build_docx.py:676-721：偏离表专用的列宽算法。
7. bid/scripts/word/build_docx.py:1089-1105（调用处 :1109，:1144-1146）：页码单元格写成“详见：”加“X 节，p起页 - p止页”的 PAGEREF 域，引用不存在的节时报错。
8. bid/scripts/word/build_docx.py:941-982：给每个编号节加 `_SecS_`、`_SecE_` 起止书签，注释说是为偏离表引用（:950）；没有偏离表也照加（实跑 spd 样例“节书签 4 对”）。
9. bid/scripts/word/build_docx.py:1236、:1452：`ui-` 开头的图按界面原型嵌 PNG；判断：用户手册的截图也可能用得上，不一定只属于投标。

只是文字的 8 处：

1. bid/scripts/word/build_docx.py:2-14：文件头写“投标技术方案”“投标书默认版式”。
2. bid/scripts/word/build_docx.py:469：`parse_markdown` 的说明。
3. bid/scripts/word/build_docx.py:1444：命令行说明。
4. bid/scripts/word/build_docx.py:1471-1477：统计输出里的“偏离表页码引用”。
5. bid/scripts/word/check_docx.py:2：文件头。
6. bid/scripts/word/check_docx.py:605：命令行说明。
7. bid/assets/default-docx-style.json:2：`_comment` 写“默认投标技术方案 Docx 排版样式配置”。
8. bid/scripts/visio/export-html-to-svg.mjs:5：文件头写“三类投标文档 HTML 图源”。

- 另外，样式 JSON 的缺省值本身就是投标书的默认版式（bid/assets/default-docx-style.json:3-106；build_docx.py:7-14），但它们是配置，不是代码。

### 乙 8 sd 的 md-to-html.py 与 html-to-pdf.mjs

- 用途：把分系统设计文档排成 A4 页面、打印成 PDF，实测页数，与篇幅目标比较（sd/SKILL.md:95，:98，:142-163；sd/references/describe.md:151）。
- md-to-html.py 的版式写死在 CSS 里：A4，页边距 2.54/2.8 cm，宋体 12pt，行高 1.5，各级标题字号，段落首行缩进 2em，图注表注 10.5pt 居中（sd/scripts/md-to-html.py:33-44）。
- md-to-html.py 只认 PNG 图，图宽不超过 620 像素、不超过原图一半，排版高度不超过 850（:47-57）。
- md-to-html.py 把图下一行的 `图 X-Y` 排成图注，把表前的 `表 X-Y` 排成表注，其余交给 Python 的 markdown 库加 tables 扩展（:71-97）。
- md-to-html.py 缺 markdown 库、找不到文档或图片、图不是 PNG 时以退出码 2 结束（:10-11，:20-29，:62-66，:83-84）。
- html-to-pdf.mjs 用 `./lib/launch-browser.mjs` 启动 Chrome，等 networkidle，按 A4 打印，数 `/Type /Page` 报出页数（sd/scripts/html-to-pdf.mjs:16，:35-44）。
- 实跑：`T/venv/bin/python -B sd/scripts/md-to-html.py T/word/feat/feat.md T/pdf/feat.html`，再 `node sd/scripts/html-to-pdf.mjs T/pdf/feat.html T/pdf/feat.pdf`，输出“页数：3”。
- 实跑：对 `T/word/doc/spd-sample.md` 做同样两步，输出“页数：3”。
- markdown 库是临时装进 `T/venv` 的（Markdown 3.11.4）。
- 投标版没有实测页数的步骤：bid 的文档里搜“页数”“md-to-html”只命中目录分节、页码的说明（bid/SKILL.md:129；bid/references/assembly-and-word.md:85，:122；bid/references/framework-and-defaults.md:67）。
- 投标版的 build_docx.py 在内部估算每块所在页码，只用来预填目录和偏离表的页码（bid/scripts/word/build_docx.py:816-940）。
- 并入投标版后两个脚本本身照样能跑，它们不依赖 sd 的其他文件，只依赖 markdown 库和相对路径 `./lib/launch-browser.mjs`。
- 投标版的 launch-browser.mjs 在 `scripts/figure/lib/` 下（bid export-html-to-svg.mjs:21），与 sd 的那份逐字节相同；挪过去时 html-to-pdf.mjs 的引用路径要跟着改。
- md-to-html.py 的版式与投标版缺省版式不同：边距 2.54/2.8 cm 对 2.5/2.0 cm，标题字号逐级不同对一律 12 磅，一级章不分页对分页（md-to-html.py:34-37；default-docx-style.json:6-9，:42-47）。
- 判断：并入后量出的页数只是近似；要准，md-to-html.py 应读同一份样式 JSON，或者直接数 Word 的页数。

## 丙 共同

### 丙 1 依赖与环境

| 项目 | 投标版 | 软件项目文档版 | 分系统设计、层次框图 |
|---|---|---|---|
| Playwright 的查找 | 环境变量 `FIGURE_PLAYWRIGHT_DIR` 指向的目录，再找当前目录及其一级子目录，包名 playwright 或 playwright-core（bid/scripts/figure/lib/launch-browser.mjs:5-8，:17） | 环境变量 `PLAYWRIGHT_CORE` 是 index.mjs 的路径，未设时按包名导入（spd/scripts/diagram-page.mjs:6，:18） | sd 与投标版是同一份 launch-browser.mjs（md5 相同） |
| 自动设环境变量 | gen-composition.mjs、gen_gantt.mjs 未设时自动找 `系统临时目录/figure-playwright` 或 `/tmp/figure-playwright`（gen-composition.mjs:27-30，gen_gantt.mjs:21-28） | 无 | 无 |
| 层次框图检查 | check-layers.mjs 另用 `LAYER_PLAYWRIGHT_DIR`、`LAYER_BROWSER_CHANNEL`（bid/scripts/figure/check-layers.mjs:8-12，:38，:53） | 无 | ld 的 check-layers.mjs 与投标版那份相同 |
| 浏览器 | 本机 Chrome，按通道 `chrome` 启动，`FIGURE_BROWSER_CHANNEL` 可换（launch-browser.mjs:10，:18） | 按可执行文件路径启动，`CHROME_PATH` 可换，未设时只在 macOS 有缺省路径（diagram-page.mjs:7，:13，:58） | 同投标版 |
| Node 包 | playwright-core，不锁版本，装在 `/tmp/figure-playwright`（bid/references/diagrams-and-visio.md:39-40） | mermaid@12.3.0、playwright-core@1.57.0，装在“工具目录”（spd/SKILL.md:83） | 同投标版 |
| Python 包 | python-docx==1.2.0 与 latex2mathml（不锁版本），装在 `/tmp/bid-docx-venv`（bid/references/assembly-and-word.md:77-78） | python-docx==1.2.0，装在“工具目录”的 venv（spd/references/word.md:14-15） | sd 的 md-to-html.py 要 markdown 库（sd/scripts/md-to-html.py:10） |
| 只用标准库的 | html_to_vsdx.py、vsdx_writer.py、check_vsdx.py、check_docx.py（bid check_docx.py:4） | 同左（spd/references/diagrams.md:136；spd/references/word.md:18） | |
| Python 版本 | 没有查到写明的要求 | 没有查到写明的要求 | 没有查到 |

- 四个技能里都没有 package.json、requirements.txt 或 pyproject.toml（只有 patent-disclosure-skill 里有）。
- 仓库跟踪了 bid/scripts/word/__pycache__/build_docx.cpython-313.pyc 和 bid/scripts/assembly/__pycache__/ 下两个 cpython-313 的 .pyc（`git ls-files` 可见），说明作者用 Python 3.13 跑过。
- 实跑：本机 `python3` 是 3.12.15 的别名，`/usr/bin/python3` 是 3.9.6。
- 实跑：用 `/usr/bin/python3 -B` 跑两版 html_to_vsdx.py、check_vsdx.py、两版 check_docx.py 都成功；build_docx.py 在 3.9.6 下因为没有 python-docx 而报 `ModuleNotFoundError: No module named 'docx'`，没有测版本兼容。
- html_to_vsdx.py 和投标版 build_docx.py 都在启动时关掉字节码写入（bid html_to_vsdx.py:21；spd html_to_vsdx.py:27；bid build_docx.py:50）。
- 不一致之处：
  - Playwright 的环境变量有三套写法：`FIGURE_PLAYWRIGHT_DIR`（目录）、`LAYER_PLAYWRIGHT_DIR`（目录）、`PLAYWRIGHT_CORE`（文件路径）。
  - 浏览器有两种启动办法：按通道名和按可执行文件路径。
  - Node 包一边锁版本、一边不锁；Python 的 latex2mathml 不锁版本。
  - 安装位置一边在 `/tmp`，一边在本地磁盘的工具目录。
  - 投标版的 build_docx.py 要 latex2mathml 才能转公式，没有时公式保留原文（bid build_docx.py:53-56，:1066-1075）。

### 丙 2 仓库里能跑这些流水线的样例和测试

- bid/assets/examples：5 个 UML 定义 JSON、1 个组成图 JSON、1 个甘特图 JSON，可以跑出图和转 Visio（实跑，见甲 1）。
- sd/assets/examples：同名的 5 个 UML 定义，另带生成好的 HTML 和 PNG，HTML 可以直接当第 1 步的输入（实跑，见甲 1）。
- sd 的 5 个 JSON 与 bid 的比，类图、状态图相同，活动图、组件图、时序图不同（`cmp` 比较）。
- spd/assets/examples：7 个 Mermaid 页面，要先拷 mermaid.min.js 等三个文件到 `assets/` 才能渲染（实跑，见甲 4）。
- 层次框图没有单独的样例文件，只有 ld/references/rules.md:102-124 里的 JSON 写法示例。
- 手写部署图 SVG 没有样例。
- Markdown 转 Word 没有样例 md，也没有样例 docx；这次用的样例都是我在 `T/word/` 下写的。
- spd/SKILL.md:182 提到 `tests/software-project-docs` 下的单元测试，但它在另一个仓库，本仓库里没有。
- patent-disclosure-skill 里有 docx 相关测试，例如 skills/patent-application/tests/test_math_to_omml.py、test_emit_application_docx.py，测的是它自己的脚本，没有跑。
- 其中 math_to_omml.py 与投标版那份只差一行文件头说明（patent-application/tools/math_to_omml.py:5），与 patent-disclosure/tools 下那份逐字节相同。

## 判断汇总：设计时最容易出问题的地方

- 判断：Mermaid 的第 1 步。投标版的 svg 模式处理 Mermaid 明显退化，而软件项目文档版的 export-svg.mjs 与投标版第 2、3 步拼起来效果完整；Mermaid 第 1 步放哪个技能、要不要等渲染完成，需要先定。
- 判断：两技能之间的格式是隐含的。图 HTML 这一侧有 class 名、`data-edge` 前缀、`.sl` 行内样式、一页一张图、页面不混 svg 等约定；静态 SVG 这一侧有 marker 名字、圆柱标记、框先于字、基线 0.31、5 像素粘连等约定；文件名还要贯穿 PNG、静态页、vsdx 到 Word。这些都没有写在任何文档里。
- 判断：Word 这一侧的严格程度。投标版不拒绝任何写法、检查不比内容、stylesWithEffects 删不掉、行距只有一个全局值，偏离表逻辑又写在共用脚本里；以它为底时，要补回 spd 的约束，同时把偏离表这类投标专用部分挪到投标技术方案的配置或脚本里。
