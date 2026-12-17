# 交接清单：工作包 ⑬ 出稿：Word 的代码块版式

工作包 ⑬ 没做、留给后面的事，以及要主会话、用户看的决定，一条一行，写明出处；归谁看所在的小节。

路径缩写：`out/` 是 `skills/doc-output/`，`spd/` 是 `skills/software-project-docs/`，`um/` 是 `skills/user-manual/`。

标“执行者定，主会话认可”的是执行时拿的主意，主会话看过、认可了，用户还没看过；标“主会话定”的是审计前主会话改的做法。有不同意见时照改。

## 主会话、用户要看的

- 一个代码块排成一个段落，行与行之间是换行符（`w:br`），框线、缩进、块前块后的空白都写在“代码”样式里（主会话定）。原先每行一段、靠 Word 把框线设置相同的相邻段落归成一组，别的软件不一定照做。
- 快速查看（`qlmanage`）看样张：代码块是一块，换行、行首的缩进都在（没有 Consolas，换成了不等宽的字，缩进显得窄）；框只画了底边一条线，上、左、右三边没有。段落框线直接写在段落上也一样，快速查看只画段落的底边框。同一段放进 1 列 1 行、四边有框的表格里，快速查看画得出一圈框（表格宽度照它的习惯缩到内容宽）。在 Word 里一个段落的四边框线是一圈，以 Word 为准；要在快速查看这类软件里也看得到一圈，得改用单格表格，先与用户定。
- 代码块到文末没有闭合时，照 check.py 的认法到文末都排进这个代码块，并预警；不归 `word.unsupported` 管，`error` 的配置下也照样生成（执行者定，主会话认可）。M13 在各文档配置里都是错误，转 Word 之前就挡住了（out/references/word.md 第 3 节）。
- 两个代码块之间只有空行时，两段的框线设置相同，Word 可能把它们框成一个，转的时候预警，让写作者中间写一句正文（执行者定，主会话认可，out/references/word.md 第 6 节）。
- 列表里缩进写的代码块，每行去掉围栏行缩进的那几格（同 CommonMark）；行尾的空白不排（执行者定，主会话认可）。制表符按任务书一个换成 `tab_spaces` 个空格，不按制表位对齐：行中间的制表符对齐的列会错开。
- 已做：“代码”样式关掉了中文与西文、中文与数字之间自动加的空隙（`w:autoSpaceDE`、`w:autoSpaceDN` 为 0），检查也查这两项；spd/config/word.json 的 `_unsupported` 注释去掉了代码块。
- 已做（审计后）：`word` 一节的五个颜色字段（`table.border_color`、`table.header_fill`、`figure_table.border_color`、`code.border_color`、`code.fill`）合并配置后按六位十六进制校验，底纹可以写空串，不对按配置错、退出码 2；`code.border_size_pt` 换成八分之一磅取整后要在 2～96，左右缩进按取整后的线宽算；转后检查加查代码段里首尾有空格的 `w:t` 写了 `xml:space="preserve"`、代码段上没有直接设对齐、“代码”样式西文字体的 `hAnsi`。

## 以后改出稿工具时（归谁未定）

- 改了缺省版式里代码块的样子（`out/scripts/lib/config.py` 的 `word.code`、`out/scripts/word/build.py` 的“代码”样式），样张的 .docx 要重新生成：`<工具目录>/venv/bin/python skills/doc-output/scripts/to_word.py tests/doc-output/word/samples/code-block/代码块样张.md`。`tests/doc-output/word/run_word.py` 第七部分比样张与现在的脚本生成的，不同就报。
- to_word.py 写出的 .docx 权限是 600（先写到 `tempfile.mkstemp` 建的临时文件再改名，这是原来就有的做法）：别的用户读不了。要改就在换名之前按目录的缺省权限设好。
- 样式里段落属性的次序（审计的待确认第 1 条，提交 ⑬ 之前就有）：`out/scripts/word/build.py` 的 `setup_styles` 里正文、Body Text、文档名、标题 1～6、前置标题、表注图注、图段落、公式段落、表格文字和表头、列表各样式（第 165、179、187、201、211、238、245、251、262、270、302、307 行）把 `w:jc` 写在 `w:ind` 前面；ECMA-376 的 `CT_PPrBase` 规定 `ind` 在 `jc` 前。审计用 `wml.xsd` 校验，样张的 `styles.xml` 报 20 处，成套手册配置报 3 处（它不写为 0 的缩进）。改法：把 `ind` 移到 `jc` 前；审计在临时副本里只调次序后校验通过。“代码”样式和目录样式已经是 `ind` 在前。
- 图框表 `w:tblPr` 的次序（审计的待确认第 2 条，提交 ⑬ 之前就有）：`build.py` 的 `add_figure`（第 1010～1030 行）删掉 python-docx 建表时带的几项后再在末尾追加，实际次序是 `tblLook → tblW → tblLayout → tblBorders → tblCellMar`；`CT_TblPrBase` 规定 `tblW → tblBorders → tblLayout → tblCellMar → tblLook`。审计用 `manual-shot.md` 新旧两版都在 `tblW` 报错。改法：照规定的次序插入；审计在临时副本里重排后通过。
- 上面两处的写法是从旧的转换脚本沿用下来的，用旧脚本出的文档在 Word 里打得开。要改的话，`tests/doc-output/word/run_word.py` 第一部分与旧生成脚本的逐部件比较（`differences.md`“缺省版式”表）和第二部分的有效格式比较，要跟着认这个差别，如在差别表里加一条归一。
- `table.border_size_pt`、`figure_table.border_size_pt` 也写成表格框线的八分之一磅，规范同样要求单线在 2～96 之间，现在只查不是负数；这次只给代码块加了范围，这两项没改。
