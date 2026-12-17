# 交接清单：工作包 ⑬ 出稿：Word 的代码块版式

工作包 ⑬ 没做、留给后面的事，以及要主会话、用户看的决定，一条一行，写明出处；归谁看所在的小节。

路径缩写：`out/` 是 `skills/doc-output/`，`spd/` 是 `skills/software-project-docs/`，`um/` 是 `skills/user-manual/`。

标“执行者定，主会话认可”的是执行时拿的主意，主会话看过、认可了，用户还没看过；标“主会话定”的是审计前主会话改的做法。有不同意见时照改。

## 主会话、用户要看的

用户 2026-12-18 定：本节各条都是细节，照已做的定版，不再过问。

- 一个代码块排成一个段落，行与行之间是换行符（`w:br`），框线、缩进、块前块后的空白都写在“代码”样式里（主会话定）。原先每行一段、靠 Word 把框线设置相同的相邻段落归成一组，别的软件不一定照做。
- 快速查看（`qlmanage`）看样张：代码块是一块，换行、行首的缩进都在（没有 Consolas，换成了不等宽的字，缩进显得窄）；框只画了底边一条线，上、左、右三边没有。段落框线直接写在段落上也一样，快速查看只画段落的底边框。同一段放进 1 列 1 行、四边有框的表格里，快速查看画得出一圈框（表格宽度照它的习惯缩到内容宽）。在 Word 里一个段落的四边框线是一圈，以 Word 为准；要在快速查看这类软件里也看得到一圈，得改用单格表格，先与用户定。
- 代码块到文末没有闭合时，照 check.py 的认法到文末都排进这个代码块，并预警；不归 `word.unsupported` 管，`error` 的配置下也照样生成（执行者定，主会话认可）。M13 在各文档配置里都是错误，转 Word 之前就挡住了（out/references/word.md 第 3 节）。
- 两个代码块之间只有空行时，两段的框线设置相同，Word 可能把它们框成一个，转的时候预警，让写作者中间写一句正文（执行者定，主会话认可，out/references/word.md 第 6 节）。
- 列表里缩进写的代码块，每行去掉围栏行缩进的那几格（同 CommonMark）；行尾的空白不排（执行者定，主会话认可）。制表符按任务书一个换成 `tab_spaces` 个空格，不按制表位对齐：行中间的制表符对齐的列会错开。
- 已做：“代码”样式关掉了中文与西文、中文与数字之间自动加的空隙（`w:autoSpaceDE`、`w:autoSpaceDN` 为 0），检查也查这两项；spd/config/word.json 的 `_unsupported` 注释去掉了代码块。
- 已做（审计后）：`word` 一节的五个颜色字段（`table.border_color`、`table.header_fill`、`figure_table.border_color`、`code.border_color`、`code.fill`）合并配置后按六位十六进制校验，底纹可以写空串，不对按配置错、退出码 2；`code.border_size_pt` 换成八分之一磅取整后要在 2～96，左右缩进按取整后的线宽算；转后检查加查代码段里首尾有空格的 `w:t` 写了 `xml:space="preserve"`、代码段上没有直接设对齐、“代码”样式西文字体的 `hAnsi`。

## 以后改出稿工具时（归谁未定）

- 改了缺省版式里代码块的样子（`out/scripts/lib/config.py` 的 `word.code`、`out/scripts/word/build.py` 的“代码”样式），样张的 .docx 要重新生成：`<工具目录>/venv/bin/python skills/doc-output/scripts/to_word.py tests/doc-output/word/samples/code-block/代码块样张.md`。`tests/doc-output/word/run_word.py` 第七部分比样张与现在的脚本生成的，不同就报。
- 已做（工作包 ⑭）：to_word.py 写出的 .docx 权限原来是 600（先写到 `tempfile.mkstemp` 建的临时文件再改名），别的用户读不了；现在换名之前照 umask 设好，`--export` 写出的文件同样，`tests/doc-output/word/run_word.py` 第五部分查。
- python-docx 的模板带的 `word/settings.xml` 里，`<w:zoom w:val="bestFit"/>` 缺规范要求的 `w:percent`（工作包 ⑯ 用 `wml.xsd` 校验时报的，与元素次序无关）；每份生成的文档都有这一处，没有改。
- 已做（工作包 ⑯）：样式里段落属性的次序。`out/scripts/word/build.py` 的 `setup_styles` 里各样式照 `CT_PPrBase` 把 `w:ind` 写在 `w:jc` 前面，测试生成的各份文档用 `wml.xsd` 校验，样式表不再报错。
- 已做（工作包 ⑯）：图框表 `w:tblPr` 的次序。`add_figure` 把 `tblW`、`tblBorders`、`tblLayout`、`tblCellMar` 依次插在 python-docx 建表时带的 `tblLook` 前面，合 `CT_TblPrBase` 的次序。
- 已做（工作包 ⑯）：`tests/doc-output/word/run_word.py` 第一部分把上面两处与旧生成脚本的不同记成差别 D3、D4（`differences.md`“缺省版式”表），归一后比较；第八部分查测试生成的各份文档和样张里 `w:pPr`、`w:tblPr` 的子元素次序，改回旧次序就不通过。
- `table.border_size_pt`、`figure_table.border_size_pt` 也写成表格框线的八分之一磅，规范同样要求单线在 2～96 之间，现在只查不是负数；这次只给代码块加了范围，这两项没改。
