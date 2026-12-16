# 交接清单：工作包 ③ 出稿：转 Visio

工作包 ③ 没做、留给后面工作包的事，一条一行，写明出处；归哪个工作包看所在的小节。

路径缩写：`out/` 是 `skills/doc-output/`，`fig/` 是 `skills/doc-figures/`，`bid/` 是 `ref/bid-technical-proposal/`，`spd/` 是 `ref/software-project-docs/`。“清点”指 `work/script-inventory/visio-word.md`，“任务书”指工作包 ③ 的任务书。

## ① 画图：压平脚本的已知问题（任务书第 9 条，这次没改脚本）

- 甘特图表头格子的网格竖线被认成连接线：schedule-example 的 28 条“粘连连接线”都是表头格子连到外框的竖线（清点甲 1“投标版流水线实跑”表、甲 3.5）。可以让压平脚本把网格线写成两端不落在形状上的线，或让转换脚本按几何排除；改了要同步 out/references/static-svg.md 第 8 节和 tests/doc-output/visio/differences.md。
- svg 模式（组成图、甘特图、手写 SVG）的连线端点不延长到箭头尖：算了 `tip_length` 却没用（清点甲 2“导出器：软件项目文档版有、投标版没有”第 3 条；fig/scripts/export-html-to-svg.mjs 的 svg 模式）。out/scripts/visio/export-mermaid-svg.mjs 的 `extendEnd` 做了这一步，可以借。
- `.figure` 页面里只要混进一个 `<svg>`（如小图标），整张图按 svg 模式压平，HTML 画的部分全部丢掉（清点甲 3.1 最后一条；fig/scripts/export-html-to-svg.mjs 末尾“自动选择最匹配的根图元容器”）。
- `<use>` 展开时颜色名（如 `white`）被当成 none，`#FFF` 一类原样照搬（fig/scripts/export-html-to-svg.mjs 的 `parseColor`、`paintStyleFromUse`）。现有样例没有 `<use>`；约定认 `#rgb`，颜色名在查约定时报 [颜色]，但被当成 none 的不会报。来源：这次对照约定时读代码发现。

## ⑥ 画图：补用例图和部署图

- 新图种要在 fig/scripts/export-html-to-svg.mjs 里加压平分支（清点甲 3.5 最后一行：人形、三维节点等现有 class 都不认识）。输出照 out/references/static-svg.md 写，写完用 `python3 out/scripts/visio/check_static_svg.py <静态 SVG 目录>` 查；人形用折线和椭圆、三维节点用方框加多边形，都在现有约定里，不用改约定。
- 要在 Visio 里有新的原生形状（如人形整体是一个形状）时，照 static-svg.md 第 9 节一起改约定、out/scripts/visio/check_static_svg.py、svg_to_vsdx.py、vsdx_writer.py、check_vsdx.py；圆柱的 `g[data-shape="cylinder"]` 是现成的先例（第 4 节）。
- 查结果按约定第 3 节数线：每个 `<polyline>` 一条，不转成方框、菱形框的 `<polygon>` 一条。新图种的写法会合并、拆分线或不转成线时（如人形的几笔要并成一个形状），先在约定第 3 节写明，再改 out/scripts/visio/check_vsdx.py 的 `static_line_count`，否则这类图查结果报“线的条数对不上”。
- fig/assets/examples/ 里加了带 `type` 的新 UML 样例定义后，tests/doc-output/visio/run_visio.py 第一部分会把它交给旧流程对照。旧压平脚本不认新图种时，在测试里把它从新旧对照里拿出来、只断言通过，并在 differences.md 写明。
- 部署图、用例图现在只有 Mermaid 样例（spd/assets/examples/deployment.html、usecase.html），走 Mermaid 压平：人形、数据库是线条，连到它们的线不粘连（out/references/visio.md 第 3 节）。HTML+CSS 的做好后，对照这两张的形状数、粘连连接线数（部署图 32、6，用例图 52、4）。

## ⑧ 投标技术方案、⑨ 软件项目文档：步骤和配置

- 什么时候转 Visio 是文档技能的步骤，doc-output 只写了“出稿时才转”。投标的时机规定在 bid/references/diagrams-and-visio.md:94、bid/SKILL.md:107-117；软件项目文档是“用户要可编辑的图时”（spd/references/diagrams.md:136）。
- 步骤里的三条旧命令（bid/SKILL.md:107-117、170-173，bid/references/diagrams-and-visio.md:96-110，spd/references/diagrams.md:138-142）换成一条 `python3 <出稿工具>/scripts/to_visio.py <图目录> --out <vsdx 目录> --config <文档配置>`，参数和提示见 out/references/visio.md；完成标准写“退出码 0”。
- 层次框图的合并页面和单图页面可以放在同一个图目录：to_visio.py 跳过合并页面，由 `gen-layers.mjs --split <图目录>` 出的 `<图 id>.html` 转成 `<图 id>.vsdx`，与 check-layers.mjs 截的 `<图 id>.png` 同名（任务书第 6 条）。步骤里写明出层次框图时加 `--split <图目录>`。
- 不转 Visio 的页面（界面原型等）用文档配置的 `figures.source.exempt_prefixes` 管（任务书第 8 条）：bid.json 已是 `["ui-"]`；软件项目文档的 config/common.json 是 `[]`，⑨ 定了原型、截图的文件名前缀后填上。

## ⑨ 软件项目文档

- 旧 Mermaid 图的出图、查英文脚本（spd/scripts/render.mjs、spd/scripts/check-diagram-text.mjs）放进软件项目文档时，“打开 Mermaid 页面并等渲染完”改为 import out/scripts/visio/mermaid-page.mjs 的 `listDiagramHtml`、`launchDiagramPage`、`openDiagram`，不再带 spd/scripts/diagram-page.mjs 那一份。浏览器的查找随之只认 `FIGURE_PLAYWRIGHT_DIR`、`FIGURE_BROWSER_CHANNEL`，不再认 `PLAYWRIGHT_CORE`、`CHROME_PATH`（任务书第 2 条）。
- 旧 Mermaid 页面要的 spd/assets/ 里的 mermaid.min.js、diagram.js、diagram.css 随软件项目文档放。diagram.js 渲染完写 `data-rendered="1"`、出错写 `"error"` 和 `data-error`，是 mermaid-page.mjs 等待的约定（out/references/visio.md 第 2 节）；测试用的 Mermaid 是 12.3.0。

## ④ 转 Word

- Word 按 PNG 的文件名找同名 .vsdx（bid/scripts/word/build_docx.py:752-765，清点甲 3.6 结论四）。to_visio.py 没通过的图不写 .vsdx，还把 `--out` 里以前转的同名 .vsdx 删掉，结果行末尾写“（以前转的 x.vsdx 已删掉）”，免得 Word 嵌进旧图（主会话审计后加的规定）。所以转 Word 时会遇到有 PNG、没有 .vsdx 的图，怎样处理（只嵌 PNG 还是报错）由 ④ 定。
