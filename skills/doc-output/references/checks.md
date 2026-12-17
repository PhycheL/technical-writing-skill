# 检查项

check.py 按配置做下面的检查；renumber.py、assemble.py 只做和编号、拼接有关的几项（第 8 节）。
级别和参数写在配置的 `checks` 里（[config.md](config.md) 3.9），没写的检查不做（F14 除外，缺省是预警），没写的参数用下表的缺省值。
“图表引用”“确定引用”“照录区”这些词的含义见 [recognition.md](recognition.md)。

## 1 问题和级别

- 每个问题带：检查编号、级别、文件、行号、说明、原文片段。行号为空的问题不落在某一行（F13、M11）。
- 级别：错误（`error`）、预警（`warning`）、提示（`info`）；`off` 不做。
- 一处错只报一项：图片文件不存在时只报 F01，不再查 F04、F08、F10、F11；重号的标题只报 L02，重号的图注只报 N01。

## 2 L：标题和章节编号

| 编号 | 查什么 | 报在 | 参数 |
|---|---|---|---|
| L01 | 编号标题的级别 = 章级 + 段数 − 1 | 标题行 | 无 |
| L02 | 章节号不重复 | 后出现的标题行 | 无 |
| L03 | 前面最近一个段数更少的编号标题是它的上级号；根除外 | 标题行 | 无 |
| L04 | 同一上级下的号依次加 1，第一个下级从 1 起；章从 `structure.start_chapter` 起；重号的标题不参与 | 标题行 | 无 |

L01 只看级别，L03 只看号，一处错不连带另一项。

## 3 F：图

| 编号 | 查什么 | 报在 | 参数和缺省 |
|---|---|---|---|
| F01 | 图片文件存在（网址除外） | 图片所在行 | 无 |
| F02 | 图片后面有图注，间隔正好是 `figures.caption_gap` 个空行；图注和替代文字一致 | 图片行 | `compare`：`"full"` 比整句，`"title"` 比图题，替代文字带号时也比号；`"full"` |
| F03 | 图注写成“图”、一个空格、号、一个空格、图题 | 图注行 | 无 |
| F04 | 有图源（`figures.source`），文件名前缀在 `exempt_prefixes` 里的除外 | 图片行 | 无 |
| F05 | 图前有引出句 | 图片行 | `mode`：`"above"` 看图片上方，`"section"` 看本节图片之前的全部；`window`：4；`nearest_only`：`true` 只看上方第一个非空行；`phrases`：`["{ref}"]` |
| F06 | 图后有说明 | 图注行 | `mode`：`"phrase"` 图注后第一个非空行以某个说法开头，`"paragraph"` 是一段正文即可；`window`：4，`null` 不限；`phrases`：`["{ref}中，"]` |
| F07 | 图片在规定目录下，文件名合规 | 图片所在行 | `dir`：`null`；`name_pattern`：`null`（正则） |
| F08 | PNG 的像素尺寸 | 图片行 | `max_width`：2200；`page_width`：620；`scale`：2；`max_height`：850 |
| F09 | 图题长度 | 图注行 | `max_chars`：28 |
| F10 | 同名的图定义（`figures.definition`）能按 JSON 解析 | 图片行 | 无 |
| F11 | 图定义里 `text_keys` 下的文字不含禁用词（用 `words`） | 图片行 | 无 |
| F12 | 每节配图下限 | 节标题行 | 见下 |
| F13 | 目录里没被引用的文件 | 行号为空 | `dirs`：`[]` |
| F14 | 图片独占一行：和文字写在同一行、或一行里有几个的图片报一条 | 所在行 | 无 |

- 图片指跳过区以外的每个图片。F01、F07、F14 查全部图片；其余各项只查独占一行的图片（recognition.md 第 3 节），只有它们参加编号、配图注。
- F01：`--part`、配置的 `assemble.image_base` 为 `output`、又没给 `--image-base` 时，说明里提示用 `--image-base` 给出成稿目录（commands.md 4.2）。
- F02：替代文字以“图 + 号”开头时，统一编号让它随下面的图注改号；改号前两处的号不同，照报 F02。
- F05、F06 的说法里，`{ref}` 指本图的确定引用，号要完全相同（“图 1-10”不算“图 1-1”）；比较时不计空格，`"{ref}中，"` 和“图 2-1 中，”“图2-1中，”都相符。
- F06 的 `paragraph`：图注后第一个非空行不是标题、图片、表格、图注表注、代码块，就算正文。
- F08：折算宽 = min(`page_width`, 宽 ÷ `scale`)，折算高 = 折算宽 × 高 ÷ 宽；宽超 `max_width`、折算高超 `max_height` 各报一条。
- F12 的参数：

| 参数 | 含义 | 缺省 |
|---|---|---|
| `min` | 至少几张图 | 1 |
| `unit` | `"own"` 只数本节自身内容，`"subtree"` 连下级一起数 | `"own"` |
| `targets` | `"numbered"` 每个编号小节；`"children_of"` 标题在 `parent_titles` 里的小节的直接下级 | `"numbered"` |
| `parent_titles` | 见上 | `[]` |
| `skip_with_children` | `"never"`；`"chapters"` 跳过有编号下级的章；`"all"` 跳过所有有编号下级的节 | `"never"` |
| `include_unnumbered` | 不编号的小标题也算一节 | `false` |
| `exempt_titles` | 标题去掉章节号后与其中一项完全相同的节不查：“标识”放行“1.1 标识”，不放行“2.1.1 维护会议室标识” | `[]` |
| `exempt_lines` | 本节自身内容里有一行整行等于其中一项时不查 | `[]` |

  “本节自身内容”从标题下一行到下一个同级或更高级标题、或下一个编号标题之前；不编号的下级标题算本节内容。
- F13 的 `dirs` 是 `[{"dir": "images", "pattern": "^a-.*\\.png$", "match": "name"}]` 这样的列表：目录相对图片基准目录（config.md 3.4），`pattern` 选出要查的文件；`match` 为 `"name"` 时文件本身要被引用，为 `"stem"` 时有同名（不计扩展名）的文件被引用即可（图源配图片）。被引用指代码块以外出现在“](路径)”里。

## 4 T：表

| 编号 | 查什么 | 报在 | 参数和缺省 |
|---|---|---|---|
| T01 | 表格上方有表注；`blank_line` 为真时表注和表格之间正好空一行，为假时容许 0～1 行 | 表格首行 | `blank_line`：`true` |
| T02 | 表注写成“表”、一个空格、号、一个空格、表题 | 表注行 | 无 |
| T03 | 出表前引用了本表 | 表注行 | `mode`：`"above"` 表注上方 `window` 行里第一个非空行，`"section"` 本节表注之前，`"before"` 表注之前的全文；`window`：9 |
| T04 | 表注上方第一个非空行不以本表的号开头 | 表注行 | 无 |
| T05 | 表题不含复述型汇总表的词，一个表注最多报一条 | 表注行 | `words`：`[]` |
| T06 | 表题长度 | 表注行 | `max_chars`：28 |

前置部分和照录区里的表格不查 T01～T06。

## 5 N：图表编号；R：章节引用

| 编号 | 查什么 | 报在 |
|---|---|---|
| N01 | 同一类里图表号不重复 | 后出现的图注、表注 |
| N02 | 图表号连续：按章编号时每章从 1 起，单级时全文从 1 起；重号的不参与 | 图注、表注 |
| N03 | 按章编号时，号的章等于所在的章 | 图注、表注 |
| N04 | 图注、表注的写法和 `numbering.style` 一致 | 每一类第一处不符的图注、表注，说明里给出个数 |
| N05 | 确定引用指向存在的图表号，写法相符 | 引用所在行 |
| N06 | 拿不准的图表引用 | 候选所在行 |
| N07 | 还有占位号“图 N”；`--part` 时图注和它的替代文字里的不报 | 所在行 |
| N08 | 引用了同套其他文档的图表号 | 所在行 |
| R01 | 章节引用指向存在的章节（写法由 `references.section_forms` 定） | 所在行，每个不存在的号一条 |
| R02 | 拿不准的章节引用 | 所在行 |

- N02、N03、N04 的分工：写法不符的只报 N04；章号不符的只报 N03，它照样计入所在章的序号。
- N、R 两组都没有参数。

## 6 M：格式

| 编号 | 查什么 | 报在 | 参数和缺省 |
|---|---|---|---|
| M01 | 代码块 | 开头的围栏行 | `allow`：`false`，为假时有代码块就报；`require_language`：`false`，为真时代码块要写语言 |
| M02 | 反引号（行内代码） | 所在行 | `include_headings`：`true` |
| M03 | 加粗 | 所在行 | `match`：`"marker"` 出现“**”就报，`"pair"` 成对的“**…**”才报；`underscore`：`false`，为真时“__”也算；`include_headings`：`true`；`allow_standalone_item_title`：`false`，为真时放行单独一行的“1. **标题**”且下面 3 行内第一个非空行以“（1）”开头；`allow_top_level_item_bold`：`false`，为真时放行“1. **标题**…”和整行的“**1. 原文**” |
| M04 | “1. **标题**”和“（1）”写在同一行 | 所在行；M04 开着时这一行不再报 M03，关着时照查 M03 | 无 |
| M05 | emoji | 所在行 | `ranges`：`["1F300-1FAFF", "2600-27BF", "2B50", "2B55", "FE0F"]`（十六进制码位或范围） |
| M06 | HTML 标签 | 所在行 | `allow_tags`：`[]` |
| M07 | HTML 注释 | 注释开始的行 | 无 |
| M08 | 公式用普通括号定界，如“(\frac{a}{b})” | 所在行 | 无 |
| M09 | 列表符号 | 所在行 | `forbid`：下面几种的组合，`[]` |
| M10 | “（n）”条目的缩进和空行 | 所在行 | `max_indent`：3；`blank_above`：`true` |
| M11 | 用 Pandoc 实测 | 行号为空 | `command`：`"pandoc"`；`missing`：找不到程序时 `"error"`、`"warning"` 或 `"skip"`，`"error"`；`forbid`：`["ul", "pre", "folded_paren"]` |
| M12 | 本机绝对路径 | 所在行 | `pattern`：以 /Users、/Volumes、/home、/private、/tmp 开头或以盘符开头的路径（正则） |
| M13 | 多行跳过区（代码块、公式块、HTML 注释）到文末没有闭合；合稿时按分稿查，到分稿末尾没闭合的也报 | 开头的行 | 无 |

M09 的种类：

| 种类 | 认什么 |
|---|---|
| `unordered` | 行首“-”“*”“+”“•”“·”“▪”“◦”“○”“●”“★”“☆”加空白 |
| `circled` | 行首“①”到“⑩” |
| `half_paren` | 行首“(1)” |
| `dun_hao` | 行首“1、” |
| `level4` | 行首“（a）”“(a)”或罗马数字加点 |
| `star_plus_bullets` | 行首“*”或“+”加空白 |

M11 的三种：`ul` 无序列表、`pre` 代码块、`folded_paren` 段落里的“（n）”接在别的行后面（会被并成一段）。每种报一条，说明里给出个数。
送给 Pandoc 的是去掉目录和照录区以后的全文。`command` 含“/”时相对写它的配置文件。

## 7 V：用词；I：只打印

| 编号 | 查什么 | 报在 | 参数和缺省 |
|---|---|---|---|
| V01 | 禁用词（`words.forbid`）和禁用写法（`words.forbid_patterns`） | 所在行，每个词一条 | `include_headings`：`true`；`allow_lines`：整行等于其中一项时不查，`[]` |
| V02 | 设计留白 | 所在行 | `patterns`：`[]` |
| V03 | 过程注记 | 所在行 | `words`：`[]` |
| V04 | 英文咨询黑话（不分大小写） | 所在行 | `patterns`：`[]` |
| V05 | 节尾预告 | 所在行 | `patterns`：`[]` |
| V06 | 上图、下表这类相对说法 | 所在行 | `words`：`[]` |
| V07 | 语序对（`words.order_pairs`）：同一分句里后一个词出现在前一个词之前、相隔不超过 `distance` 个字 | 所在行，每对一条 | `distance`：8 |
| V08 | 段落长度（不查标题、图片行、表格行） | 所在行 | `max_chars`：450 |
| V09 | 技术产品名（`words.products`） | 所在行，每处一条 | 无 |
| V10 | 实现标识（不查图片行和表格分隔行） | 所在行，每个标识一条 | `kinds`：`["api_path", "code_file", "snake", "camel", "pascal", "kebab"]`；`file_exts`：`[]`，`code_file` 要配了扩展名才查 |
| I01 | 正文里的英文词和出现次数 | 不报问题 | `skip_prefixes`：`[]` |
| I02 | 统计：字数、图数、表数，配了 `page_estimate` 时估页数 | 不报问题 | `page_estimate`：`null` 或 `{"chars_per_page": 750, "per_figure": 0.42, "per_table": 0.25}` |
| I03 | 标题大纲 | 不报问题 | 无 |

- 分句按“。”“！”“？”“；”“，”“、”切。
- 照抄的原文（如界面上的名称）里正好有禁用词、过程注记的词或“上表”这类字时，把完整的名称加进 `words.allow`，如菜单“线上表单”、状态“待核实订单”：V01、V03、V06、V07 查之前先遮掉它，同一行里别处的“上表”“待核实”照报。名称与禁用词或注记的词完全相同时（如状态就叫“待核实”），放行了这个词在全文都不报。`allow` 对各项检查的作用见 config.md 3.7。
- I 组总是算出来写进 JSON；文本输出里加 `--vocab`、`--stats`、`--outline` 才打印。I 组不影响退出码。

## 8 统一编号和合稿报的问题

renumber.py、assemble.py 只报和编号、拼接有关的项，级别是固定的，不看配置：

| 编号 | 级别 | 挡不挡写文件 |
|---|---|---|
| M13、N01、N05、N07 | 错误 | 挡 |
| F01（只有合稿报） | 错误 | 挡 |
| N06（统一编号） | 拿不准的号这次要改成别的号时是错误，号不变时是预警 | 错误挡，预警不挡 |
| N06（合稿） | 预警 | 不挡 |
| N08 | 预警 | 不挡 |
| N04（写法转换） | 提示 | 不挡 |

N06 为什么这样定，见 recognition.md 4.8。

## 9 文档技能自己的检查

一种文档才有的检查写成一个 Python 文件，在配置的 `extensions` 里列出（[config.md](config.md) 3.11）。

```python
def check_marks(ctx):
    for i, line in enumerate(ctx.lines):
        if ctx.doc.skip_content[i]:
            continue
        for mark in ctx.params_at(i)['marks']:
            if mark in line:
                ctx.issue(i, f'正文里还有标记“{mark}”', line.strip())
                break


def register(api):
    api.add_check('TS01', check_marks, '正文里还有待办标记', params={'marks': ['待补']})
```

- 文件里提供 `register(api)`，用 `api.add_check(编号, 函数, 说明, params=参数缺省值)` 登记。编号是两个以上大写字母加两位数字（如 `BD01`），不和共用检查重名。
- 检查的级别和参数照样写在 `checks` 里，也能写进 `scopes`；没写级别的不做。
- 扩展发现参数或它要读的文件有错时，抛 `lib.config` 的 `UsageError`（`from lib.config import UsageError`），说明里写明是哪一项、哪个文件：check.py 照配置写错处理，打印说明，退出码 2。
- 扩展只能报问题，不能改文件。

函数拿到的 `ctx` 是下面这些，扩展只用它们。行号 i 从 0 起。

| 接口 | 是什么 |
|---|---|
| `ctx.lines` | 各行 |
| `ctx.part` | 是不是单章自检 |
| `ctx.params` | 本检查在全文生效的参数 |
| `ctx.params_at(i)`、`ctx.level_at(i)`、`ctx.words_at(i)` | 第 i 行生效的参数、级别、词表 |
| `ctx.image_path(image)` | `ctx.doc.images` 里一个图片的文件路径（`pathlib.Path`），从图片基准目录（config.md 3.4）起算 |
| `ctx.issue(i, 说明, 原文片段)` | 报一个问题；i 写 `None` 时问题不落在某一行 |
| `ctx.doc.doc_headings` | 本文档的标题，依次排列，照录区里的标题不算（recognition.md 第 1、2 节）。每个标题有 `line`（行号）、`level`（几级）、`title`（“#”后面的全部文字）、`number`（章节号，不编号的是 `None`）、`parts`（章节号的各段）、`text`（去掉章节号的标题）、`front`（在不在前置部分里） |
| `ctx.doc.images` | 独占一行的图片（recognition.md 第 3 节），前置部分里的也在。每个图片有 `line`、`path`（Markdown 里写的路径）、`alt`（替代文字）、`front` |
| `ctx.doc.skip_content[i]` | 第 i 行在跳过区或前置部分里 |
| `ctx.doc.table_row[i]` | 第 i 行是表格行 |
| `ctx.doc.cfg` | 合并后的配置：`cfg['figures']` 这样取一节（字段见 config.md 第 3 节）；`cfg.params(编号)` 取一项检查在全文生效的参数，缺省值已补上；`cfg.files` 是用到的配置文件，按读的先后排列 |
