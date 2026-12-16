# 交接清单：工作包 ④ 出稿：Markdown 转 Word

工作包 ④ 没做、留给后面工作包的事，一条一行，写明出处；归哪个工作包看所在的小节。

路径缩写：`out/` 是 `skills/doc-output/`，`bid/` 是 `ref/bid-technical-proposal/`，`spd/` 是 `ref/software-project-docs/`，`sd/` 是 `ref/subsystem-design/`。“清点”指 `work/script-inventory/visio-word.md`，“任务书”指工作包 ④ 的任务书，“差别表”指 `tests/doc-output/word/differences.md`。

## ⑧ 投标技术方案

- 实测页数的两个脚本没有收进出稿工具（任务书第 8 条；清点乙 8）：sd/scripts/md-to-html.py 把文档排成 A4 页面，sd/scripts/html-to-pdf.mjs 打印成 PDF、报出页数，用来和篇幅目标比（sd/SKILL.md:95、:147-163）。要留就放进投标技术方案自己的 `scripts/`。两点要一起定：md-to-html.py 的版式写死在 CSS 里，和缺省版式不同（边距 2.54/2.8 对 2.5/2.0 cm，标题字号逐级不同对一律 12 磅，一级章不分页对分页），量出的页数只是近似，要准就让它读合并后配置的 `word` 一节（`to_word.py --export` 写出的 word-config.json 里有）；html-to-pdf.mjs 引用 `./lib/launch-browser.mjs`，画图技能有同名的一份（skills/doc-figures/scripts/lib/launch-browser.mjs），挪的时候改引用路径。
- 步骤里转 Word 的旧命令（bid/SKILL.md:124-134、:176-177，bid/references/assembly-and-word.md:77-81、:105-112 的 build_docx.py、check_docx.py 和 `--style`、`--ui-prefix`）换成 `<工具目录>/venv/bin/python <出稿工具>/scripts/to_word.py 全书.md --config <投标技术方案>/config/bid.json`；完成标准写“退出码 0，检查通过”。改版式写在项目配置的 `word` 一节（out/references/config.md 3.12），旧样式 JSON 的字段怎样对应见差别表 B1。
- bid.json 的检查放行几种 Word 排不了的写法：引用（`>`）、链接、分隔线、后面还有字的块公式（如 `$$T=3$$。`，M13 只管没闭合的）没有对应的检查，夹在文字里的图片 F14 只是预警。转 Word 时它们照原文当正文排、出预警（`word.unsupported` 用缺省的 `warning`）。要不要改成报错（在 bid.json 的 `word` 里写 `"unsupported": "error"`）或加检查，由 ⑧ 定。来源：这次核对各配置。
- 偏离表、评分索引表的页码列：bid.json 的 `word.page_refs` 认“详见：”（可以不写）加一处或几处“X节”（`cite` 为 `{section}节`），引用之间用顿号、逗号、分号或空白隔开；别的写法（如“见3.2节”）照原文排，不换成页码域。投标技术方案里页码列的写法规定要与此一致。单独转一章、全文没有编号的节时，页码列照原文排并预警（差别表 B20、B21），要页码就转全书。
- 缺省版式里，前置标题（“目录”这类，样式“TOC Heading”）跟着标题 1 段前分页：模板里这个样式基于标题 1，保留是为了和旧输出逐字节相同（out/references/config.md 3.12 表下第一条）。投标样稿里文档名后的“目录”另起一页就是这样来的。要改得在 `word.front_heading` 里加字段，先与用户定。

## ⑨ 软件项目文档

- 成套手册的检查放行代码块（M01 `allow` 为真）、HTML 标签（M06 不开）、行内代码（M02 不开），但它的版式继承 config/word.json，`word.unsupported` 为 `error`：这些写法转 Word 时报错，不出文档（out/references/word.md 第 4 节）。要么在手册的检查里不放行，要么在 config/manual.json 的 `word` 里加 `"unsupported": "warning"`（照原文排、预警）。由 ⑨ 定。来源：这次核对各配置。
- 旧生成脚本先查的写法有几条现在哪里都不查（差别表 P1）：块与块之间空一行、第一行是文档名、修订记录和目录在正文之前。需求规格说明、设计方案的目录条目与标题一致靠 renumber.py 重建目录（`toc.refresh` 为真）；成套手册的 `toc.refresh` 为假，见下面成套手册的修订记录和目录一条。步骤里写明转 Word 前先跑统一编号和检查。
- 六级标题（`######`）旧脚本报错，现在排成标题 5，用缺省版式里标题 5 的格式（config/word.json 只写了标题 1～4；差别表 P3）。要不要禁，由 ⑨ 定。
- 步骤里转 Word 的旧命令（spd/references/word.md:14-29、spd/SKILL.md:142）换成 to_word.py 加各自的配置。“把 build_docx.py 复制到 `<文档目录>/tools/`，没装技能的人也能重新生成”改成 `to_word.py --export <文档目录>/tools/word --config <文档配置>`，README 的“生成 Word”一节照 out/references/word.md 第 8 节写；导出的工具要 python-docx，有公式时另要 latex2mathml。
- 需求规格说明、设计方案的图一律嵌 Visio（config/word.json 的 `figure.embed_mode` 为 `visio`），缺 .vsdx 报错不出文档。其中原型、截图这类只嵌 PNG 的图，要等 ⑨ 定了文件名前缀，填进 config/common.json 的 `figures.source.exempt_prefixes`（与 ③ 交接清单 work/handover/03-to-visio.md 里“⑧ 投标技术方案、⑨ 软件项目文档：步骤和配置”一节的最后一条是同一件事）。成套手册不继承 common.json，它的图是截图，config/manual.json 的 `word.figure.embed_mode` 已写成 `png`，一律嵌 PNG，用不着前缀。
- 成套手册要不要写修订记录和目录、Markdown 里的目录由哪个命令生成（manual.json 的 `toc.refresh` 为假，renumber.py 不重建它），由 ⑨ 定。现在只保证稿子里写了，就和另外两份排得一样：前置部分的标题（修订记录、目录）、目录的标题、目录写到两级这三项写在 config/word.json，三份共用；转 Word 时前置标题的样式、目录域、目录后另起一页的落点都相同，check.py 也把这两节当前置部分。来源：返工时挪了这三项。

## ⑩ 用户手册

- 原来的用户手册技能没有转 Word 这一步。现在单独的用户手册用缺省版式，图一律嵌 PNG（config/manual.json 的 `word.figure.embed_mode` 为 `png`）。要不要转 Word、要不要定自己的 Word 版式（如照成套手册的 config/word.json），问用户。
- 手册的检查放行代码块、HTML 标签、行内代码，夹在文字里的图片 F14 是预警。转 Word 时这些照原文排、出预警：代码块逐行排成正文段落，反引号、HTML 原样留在正文里，不好看。手册确实要代码样式时，转 Word 得加代码块的版式（out/scripts/word/ 和 `word` 一节），先与用户讨论。

## ⑧⑨⑩ 都要做的

- 交稿时告诉用户的两件事（在 Word 里打开时选更新域，目录和页码引用的页码才准；装了 Visio 的电脑上双击图能编辑）写在 out/SKILL.md“Markdown 转 Word”一节。文档技能的步骤引用它，不重写。
- 本机没有 Word 时看不到分页：分页、页数、目录页码要用户在 Word 里看。快速查看（`qlmanage -p -o <输出目录> <docx>`）只能看大致版面（out/references/word.md 第 6 节）。
- 先转 Visio、要转的图每张都通过，再转 Word：转 Word 按 PNG 的文件名找同名 .vsdx，不管它是不是这一次转的。to_visio.py 没通过的图会把 `--out` 里以前转的同名 .vsdx 删掉（③ 交接清单“④ 转 Word”一节），这样的图转 Word 时没有 .vsdx，按 `word.figure.embed_mode` 报错（`visio`）或只嵌 PNG（`auto`）。图改过却没有重转 Visio 的，嵌进去的还是以前转的 .vsdx：宽高比和预览图对不上时会预警或报错，比例没变、内容变了的查不出来。
