# 图转 Visio 新旧流程的有意差别

`run_visio.py` 让旧流程和新命令 `to_visio.py` 转同一批图，逐个比静态 SVG 和 `.vsdx`。这张表列出比完还对不上的每一处和原因。
测试读这张表：对不上的都必须在表里，表里的每一行也必须真的出现。

## 怎样比

- 画图技能的图：旧流程是 `ref/bid-technical-proposal/scripts/visio/` 的三步（`export-html-to-svg.mjs`、`html_to_vsdx.py`、`check_vsdx.py`）。
  静态 SVG 逐字节比；`.vsdx` 解开后逐个部件逐字节比。`docProps/core.xml` 里的 `dcterms:created`、`dcterms:modified` 是写包的时刻，
  同一个脚本跑两次也不同，比之前去掉。
- 旧的 Mermaid 页面：旧流程是 `ref/software-project-docs/scripts/visio/` 的三步（`export-svg.mjs`、`html_to_vsdx.py`、`check_vsdx.py`）。
  静态 SVG 逐字节比；`.vsdx` 只比形状数和粘连连接线数，要求不少于旧流程（见下面“Mermaid 页面的 .vsdx”）。
- 表的列：对照（画图、Mermaid）、文件、差别、原因。

## 差别表

| 对照 | 文件 | 差别 | 原因 |
|---|---|---|---|
| 画图 | layers-two.html | 静态 SVG 只在旧流程有 | 多图页面不压平。旧流程只压平它的第一张图、不报；新命令看到两张图的单图页面 order-tool.html、stock-tool.html 都在这次输入里，打一行“跳过”，由单图页面转 |
| 画图 | layers-two.vsdx | .vsdx 只在旧流程有 | 同上：旧流程把第一张图转成 layers-two.vsdx，它与 order-tool.vsdx 是同一张图，名字却对不上图片 |

## 旧流程画不了的图种

用例图、部署图是画图技能后加的图种，旧流程的压平脚本不认，所以不进新旧对照，差别表里也没有它们的行。
`assets/examples/` 里的这两种样例（`usecase-form-version.json`、`deployment-form-version.json`），出画图技能的图时跳过，不交给旧流程；
它们和 `tests/doc-figures/fixtures/` 里重现旧 Mermaid 样例的两份定义（`usecase-old-sample.json`、`deployment-old-sample.json`）
另出一个目录，只用新命令转，断言：

- 每张都通过，形状数、粘连连接线数等于 `run_visio.py` 里 `RECORDED_NEW` 记下的数；
- 用例图：每个用例是一个椭圆，用例名写在椭圆里；两端都在用例上的线是粘连的连接线，连到参与者的线不粘连（参与者的人形是几条线和一个椭圆，不是一个形状，见 `skills/doc-output/references/visio.md` 第 3 节）；系统边界的名称是边框自己的字，在框内顶部居中；
- 虚线的连接线（用例图的包含、扩展，部署图写了 `"line": "dashed"` 的线）转出来还是虚线；
- 每条线逐条对照定义：两端连的形状、方向（从 `from` 到 `to`）、虚实、两端的线端值（开口箭头 1、实心三角 4、空心三角 16、没有 0）。

`tests/doc-figures/fixtures/counterexamples/` 里画得出来的反例（挤在一起的箭头、绕开无关框的线、参与者在用例上方，以及组件图四条箭头进同一侧）也只用新命令转，每张都通过，逐条线照上面核对。

两张旧 Mermaid 样例本身照旧在第二部分与旧流程对照；重现它们的两份定义转出来的数与旧流程不同（部署图 35、9 对旧的 32、6，用例图 47、4 对旧的 52、4），
画法不同，不要求相等。

## Mermaid 页面的 .vsdx

新命令转换、写包用的是画图技能那一路的 `svg_to_vsdx.py`、`vsdx_writer.py`，与旧 Mermaid 流程的那一份不同，7 个样例的 `visio/document.xml`、
`visio/pages/page1.xml` 都不逐字节相同。拿它们比过：形状数、粘连连接线数逐张相同；不同的是文字框的宽度估算（96 个形状）、
形状的文字边距（2 像素，旧的 3 像素，90 个形状）、没有描边的形状写 NoLine（14 个）、左对齐文字框的位置（12 个），以及
`document.xml` 里写全了微软雅黑的字体信息。转换脚本以画图技能那一路为准，这些差别不逐项列。

## 样例上看不出的改动

下面这些改了，但这次的样例上新旧输出相同，表里没有对应的行：

1. Mermaid 压平：端点算已粘上的容差从 4 像素改成 5 像素，没写对齐方式的标签判居中的容差从 max(3, 宽 × 2%) 改成 max(4, 宽 × 3%)，
   都与转换脚本一致（`skills/doc-output/references/static-svg.md` 第 8 节）。7 个样例的静态 SVG 逐字节不变。
2. 转换：旧 Mermaid 流程的转换脚本把文件名末尾的 `-vN` 去掉，新命令原样保留，`.vsdx` 与图的 HTML 同名。样例里没有这样的名字。
3. 转换脚本不认的变换（如 rotate）：旧 Mermaid 流程打一行提示照转；新命令在查约定时报 [变换]，这张图不转。任何元素上的 transform 都报，`<defs>` 里的箭头、圆柱的预览路径也算。
4. 查结果多查几项，样例都通过：静态 SVG 的每行字（每个 tspan）在 `.vsdx` 里都有同样的一行，按“这行字 + 出现几次”比，不再按整段找子串（旧办法会让长词抢走别的框里的字，“导入/数据集”与“导入数据”过不了）；一个形状都没有的不通过；每条连接线两端的连接记录要成对；线的条数要与静态 SVG 一样；包残缺的那张图记不通过，接着查别的。
5. 没通过检查的图不写 `.vsdx`，`--out` 里以前转的同名 `.vsdx` 删掉；旧流程照写，检查另报。运行环境出错（退出码 2）时一个文件也不写、不删。
6. 浏览器只按画图技能的办法找（`FIGURE_PLAYWRIGHT_DIR`、`FIGURE_BROWSER_CHANNEL`）；旧 Mermaid 压平认 `PLAYWRIGHT_CORE`、`CHROME_PATH`。
7. Mermaid 压平逐页报失败（`失败 <文件名>: <原因>`），找不到画图技能、Playwright 或浏览器时退出码 2；旧脚本在末尾合报，起不来浏览器时抛异常。
8. 三步合成一条命令，输出每张图一行；旧流程是三条命令，各有各的输出。
9. 输入只认 `.html`，旧流程还认 `.htm`。几个页面会写成同一个 `.vsdx`（两个目录里同名、只差大小写、`a.htm` 与 `a.html`）时报错、退出码 2、一张也不转；旧流程后转的盖掉先转的。单独跑 `svg_to_vsdx.py` 也一样。
10. 开始转之前先查命令行：`--keep-static` 会写到输入的页面上（给了图目录或指向它的链接）时报错，图源不动；`--out`、`--keep-static` 是已有的文件时报错。都是退出码 2，什么都不写。
11. 新命令自己分 Mermaid 页面：看真正的 `<pre>` 起始标签、class 按空白拆开后有没有 `mermaid`，不要求引号，注释、脚本里写的不算；旧流程是两套命令，用哪套由人定。Mermaid 页面里有几张图时不通过；旧流程只压第一张。
12. 多图的层次框图页面，单图页面要只放这一张图、图 id 与文件名相同才算数；旧流程不看单图页面，只压合并页面的第一张。
13. 查约定与转换脚本用同一组函数读数、points、viewBox：科学计数法（`2.1E2`）、带单位的数两边都不认，查约定报 [数值] 或 [viewBox]，转换脚本单独跑时也报错不转；旧转换脚本把 `2.1E2` 读成 2.1、把 `14px` 读成 14。另外查约定多查：`<text>` 与第一个 `<tspan>` 的 x、y、字号、颜色、粗细相同；圆柱的 `<g>` 里是两个带 d 的 `<path>`；标签底色的四个属性都写、值照约定。样例的静态 SVG 都合。
14. 压平（画图技能的 `export-html-to-svg.mjs`）认箭头按每个符号自己的几笔：开口箭头、空心三角是从同一个尖端画出的两笔（空心三角另有封底的短线），空心菱形是首尾相接围成一圈的四笔，笔画端点重合才算一组，再由近到远一一配给线端；不再把相距很近的几笔斜线凑成一个箭头。用例图、部署图不认，照 HTML 上写明的两端符号写 marker。现有样例的静态 SVG 逐字节不变；组件图四条开口箭头挤在一侧的反例（`tests/doc-figures/fixtures/counterexamples/component-four-dashed.json`）上，旧办法丢了全部箭头、留下 8 笔散线，新办法每条线各有一个开口箭头。
