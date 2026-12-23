# 配置：怎样写、怎样合并、有哪些字段

本技能的五个命令都读同样的配置：合稿、统一图表编号、检查格式读第 3 节的各项，图转 Visio 只读 `figures.source.exempt_prefixes`，Markdown 转 Word 读 3.12 列的各项。检查项的编号、参数见 [checks.md](checks.md)；认法见 [recognition.md](recognition.md)。

## 1 几层配置

| 层 | 管什么 | 放在哪里 | 怎样给 |
|---|---|---|---|
| 文档配置 | 一种文档的规定：结构、编号、查哪些项、怎样判、什么级别、通用的词表 | 文档技能的 `config/` 下 | `--config` |
| 项目配置 | 一次任务的增删：项目自己的词、放行的词、个别取值 | 任务的工作目录 | `--project` |
| 被继承的配置 | 几份文档配置共用的部分 | 和继承它的配置放在一起 | 配置里的 `extends` |
| 合稿清单 | 只对 assemble.py，只能改几个键，不能写照录区（见 [commands.md](commands.md) 4.1） | 任务的工作目录 | `--manifest` |
| 命令行参数 | 见第 4 节 | — | 命令行 |

- 都是 JSON。文档配置和项目配置的字段完全相同，项目配置通常只写几项。
- 键以“_”开头的是注释，程序不读。
- 出现没有定义的键、未知的检查编号或参数名、取值不合规，命令报出是哪一项，退出码 2。
- 一次任务里每个命令都给同一份文档配置、同一份项目配置。
- 配置里的相对路径（`extensions`，含“/”的 `checks.M11.params.command`）相对写它的那份文件。

### 1.1 先后

从低到高：内置缺省 < 被继承的配置 < 文档配置 < 项目配置 < 合稿清单 < 命令行参数。高的一层按第 2 节的规则改低的一层。

### 1.2 继承（extends）

文档配置、项目配置都可以写 `extends`：值是另一份配置文件的路径（相对本文件），或路径的列表。

- 读配置时先读被继承的，再把本文件盖上去；列表里的几份按先后合并，后面的盖前面的。
- 被继承的文件自己也可以再写 `extends`。
- 循环继承、文件不存在、`extends` 不是路径或路径列表，命令报出文件名，退出码 2。
- 输出里的 `config` 按读的先后列出用到的全部文件。

几份文档配置大半相同时，把相同的部分放进一份公共配置，各份只写自己不同的字段：

```
{
  "extends": "common.json",
  "references": {"sibling_docs": ["乙文档", "丙文档"]},
  "checks": {"F07": {"params": {"name_pattern": "^a-"}}}
}
```

## 2 合并规则

后一层按下面的规则改前一层：

- 对象：逐键合并。`checks`、`scopes` 也是对象，只改级别时写 `{"level": "warning"}` 即可，参数保留。
- 普通列表：整个换掉。
- 写成 `{"add": [...], "remove": [...]}` 的列表：先去掉 `remove` 里的项，再在末尾加上 `add` 里还没有的项。`add`、`remove` 的值要是列表，不是列表时命令报出是哪一项，退出码 2。
- 字符串、数、真假值、null：换掉。

项目配置追加禁用词、放行一个误报的词，降低一项检查的级别：

```json
{
  "words": {
    "forbid": {"add": ["一期系统"]},
    "allow": {"add": ["Excel"]}
  },
  "references": {"not_ref_words": {"add": ["签到表"]}},
  "checks": {"V08": {"level": "warning"}}
}
```

## 3 字段

### 3.1 structure：结构

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `chapter_level` | 章标题是几级 | `"auto"` 或 1～6 | `"auto"` |
| `start_chapter` | 第一章的号 | 整数或 `"auto"` | 1 |
| `front_sections` | 前置小节的标题（去掉编号后完全相同） | 标题列表 | `["修订记录", "目录"]` |
| `verbatim_sections` | 照录区的标题；一次任务的照录区写在项目配置里 | 标题列表 | `[]` |

`auto` 的算法、前置部分和照录区的范围见 recognition.md 第 1、2 节。

### 3.2 numbering：图表编号

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `style` | 编号方式 | `"chapter"`（图 2-1）或 `"flat"`（图 7） | `"chapter"` |
| `kinds` | 编号的对象 | `["图", "表"]` 的子集 | `["图", "表"]` |
| `placeholder` | 分稿里的占位号 | `null` 或 `"N"` | `null` |
| `ref_space` | 正文引用里“图”和号之间的空格 | `"one"` 改成一个半角空格；`"keep"` 保持原样 | `"one"` |

图注、表注里“图”和号之间一律一个空格。

### 3.3 references：引用的认法

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `section_forms` | 认哪些章节引用写法 | `"chapter"`、`"section"`、`"see"` 的组合 | `["chapter", "section"]` |
| `sibling_docs` | 同套文档的名称 | 名称列表 | `[]` |
| `external_docs` | 会被引用的其他文档名称 | 名称列表 | `[]` |
| `standard_codes` | 标准代号 | 代号列表 | `["GB", "GB/T", "GB/Z", "ISO", "ISO/IEC", "IEC", "IEEE", "RFC"]` |
| `clause_words` | 条款词 | 词列表 | `["标准", "规范", "合同", "条款"]` |
| `not_ref_words` | 以“图”“表”收尾、不是图表的词 | 词列表 | 代表、附表、附图、列表、报表、发表、仪表、电表、水表、课表、年表、外表、量表、图表、意图、企图、试图、力图、地图、版图、制表、制图、绘图、填表 |
| `lead_words` | 紧挨在单级写法前面、表明是引用的词 | 词列表 | 虚词和动词：见、如、由、按、据、照、在、与、和、及、或、即、中、的、了、是、为、以、用、将、把、过、给、于、至、从、给出、列出、示出、画出；图表种类：流程、时序、活动、状态、部署、用例、类、组件、架构、结构、示意、框、界面、原型、拓扑、对照、对比、汇总、明细、清单、统计、参数、配置、一览、映射、甘特 |
| `count_words` | 只作量词的字：单级写法的号后面紧跟它（中间可以有空格）时拿不准 | 字或词的列表 | 张、幅、份 |
| `exclude_patterns` | 不算引用的说法（正则，看候选前 20 字到后 10 字） | 正则列表 | `[]` |

- 缺省只有国家和国际标准的代号；行业标准的代号由项目配置追加到 `standard_codes`。
- 这些词表怎样起作用，见 recognition.md 4.2～4.6。

### 3.4 figures：图

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `caption_gap` | 图片行和图注之间的空行数（F02 查） | 0 或 1 | 0 |
| `source.ext` | 图源的扩展名 | 字符串 | `".html"` |
| `source.dir` | 图源放在哪里 | `null` 和图片同目录；字符串是图片基准目录下的子目录，如 `"diagrams"` | `null` |
| `source.exempt_prefixes` | 不要求图源的图片文件名前缀 | 前缀列表 | `[]` |
| `definition.ext` | 图定义的扩展名（和图片同目录、同名） | 字符串 | `".json"` |
| `definition.text_keys` | 图定义里要查用词的键（F11）；键下面是字符串或字符串数组都查，对象和数组逐层往下找 | 键名列表 | `[]` |

图片基准目录是检查时图片路径的起点：缺省是文档所在目录，check.py 的 `--image-base` 可以改（commands.md 4.2）。

### 3.5 toc：目录

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `title` | 目录标题 | 字符串 | `"目录"` |
| `level` | 目录标题的级别 | 1～6 | 2 |
| `depth` | 收几级，章为 1 | 1～6 | 3 |
| `include_unnumbered` | 收不收不编号的章级标题 | 真假 | `false` |
| `insert` | 文档里没有目录时，统一编号把目录插在哪里 | `"never"`、`"after_title"`、`"before_first_chapter"` | `"never"` |
| `refresh` | 统一编号时重建已有的目录 | 真假 | `true` |

- 目录写成：目录标题，空一行，每个条目一行，空一行。条目是“- 章节号 标题”，不编号的是“- 标题”；每深一级行首多两个空格。
- 收编号标题，`include_unnumbered` 为真时再收不编号的章级标题；不收目录标题自己、前置小节和照录区里的标题。
- `after_title` 插在第一行的一级标题之后；`before_first_chapter` 插在第一个章标题之前。

### 3.6 assemble：合稿

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `unnumbered_headings` | 不编号的标题怎样定级 | `"keep"` 不动；`"below_numbered"` 比前面最近的编号标题低一级（只改二级及以下） | `"keep"` |
| `image_base` | 分稿里的图片路径以哪里为准 | `"part"` 分稿所在目录；`"output"` 成稿所在目录 | `"part"` |
| `collect_assets` | 把图片汇集到一个目录 | 真假 | `false` |
| `assets_dir` | 汇集到哪个目录（相对成稿） | 字符串 | `"images"` |
| `asset_prefix` | 汇集时文件名加的前缀 | 模板，可用 `{chapter}`、`{index}` | `"c{chapter}-{index}"` |
| `asset_siblings` | 随图片一起复制的同名文件 | 扩展名列表 | `[".html", ".json"]` |
| `keep_first_prefixes` | 汇集时留在最前面的文件名前缀 | 前缀列表 | `[]` |
| `collapse_blank_lines` | 把连续的空行并成一个（代码块里不动） | 真假 | `false` |

- `image_base` 为 `"part"` 时，图片路径改成相对成稿的路径；要汇集时复制到 `assets_dir` 并改路径。为 `"output"` 时路径不改，只核对文件存在，这时不能汇集。两种放法各怎样放图、单章自检要不要给 `--image-base`，见 commands.md 4.2。
- `{chapter}` 是这个分稿第一个编号标题（平移后）的第一段数字；`{index}` 是它在清单 `sections` 里的序号，从 1 起，标题项也算。
- 汇集后的文件名是“前缀-原名”；原名以 `keep_first_prefixes` 里的前缀开头时，写成“该前缀 + 前缀-其余部分”，如 `ui-register.png` 成为 `ui-c3-4-register.png`。重名时加 -2、-3；同一个文件只复制一次。

### 3.7 words：词表

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `forbid` | 禁用词，字面包含就报（V01） | 词列表 | `[]` |
| `forbid_patterns` | 禁用写法（V01） | 正则列表 | `[]` |
| `allow` | 放行的词 | 词列表 | `[]` |
| `products` | 技术产品名，不分大小写、按词边界匹配（V09） | 词列表 | `[]` |
| `order_pairs` | 语序对，前一个应先出现（V07） | `[["甲", "乙"], ...]` | `[]` |

`allow` 的作用：V01、V03、V05、V06、V07、F11 匹配之前先遮掉命中 `allow` 的文字；V09 遇到和 `allow` 里某个词相同（不分大小写）的产品名不报；V10 遇到和 `allow` 里某个词完全相同的标识不报。

### 3.8 part：单章自检

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `checks_off` | `--part` 时不做的检查 | 编号列表 | `["N02", "F13"]` |

### 3.9 checks：检查项的级别和参数

```json
{
  "checks": {
    "F05": {"level": "error", "params": {"mode": "above", "window": 4}},
    "V08": {"level": "warning"}
  }
}
```

- `level` 取 `"off"`、`"info"`、`"warning"`、`"error"`。没写的检查是 `off`，只有 F14 的缺省是 `"warning"`。
- `params` 里没写的参数用 checks.md 里的缺省值。

### 3.10 scopes：按章节范围另加规则

```json
{
  "scopes": {
    "requirements": {
      "label": "需求分析章",
      "match": {"title": "需求分析"},
      "words": {"forbid": {"add": ["痛点"]}},
      "checks": {"V04": {"level": "error"}}
    }
  }
}
```

- `match` 三选一：`title`（标题去掉章节号后完全相同）、`title_contains`（标题包含这段文字）、`number`（章节号相同）。
- 范围是命中的标题到下一个同级或更高级标题之前；命中几处都算。
- 范围里能改的：`words` 的增删，M01～M10、M12、V01～V10、F11 和文档技能自己的检查的级别和参数。写别的检查算配置错误。
- 检查整本文档时各个范围按 `match` 自动套用；几个范围套在同一行时按 `scopes` 里的次序依次套。
- `--scope 编号` 把这个范围的规则套到整个文件，不再看 `match`，单章自检时用。

### 3.11 extensions：文档技能自己的检查

```json
{
  "extensions": ["../scripts/my_checks.py"]
}
```

- 路径相对配置文件。登记的检查和共用检查一样由 `checks` 定级别和参数，结果在同一次输出里。写法见 checks.md 最后一节。

### 3.12 word：转 Word 的版式和做法

转 Word（to_word.py，见 [word.md](word.md)）读这一节。这一节的缺省值合起来叫“缺省版式”，不给配置时就用它。下面几项也用，取自已有的字段，不在 `word` 里重写：`structure.chapter_level`（哪一级是标题 1）、`structure.front_sections` 和 `toc.title`（排成前置标题）、`toc.depth`（目录收几级）、`numbering.kinds` 和 `placeholder`（认表注、图注）、`figures.caption_gap`（图片和图注之间的空行）、`figures.source.exempt_prefixes`（只嵌 PNG 的图）。

单位看字段名的结尾：`_cm` 厘米，`_pt` 磅，`_twips` 缇（1/1440 英寸，1 厘米约 567 缇），`_chars` 字符。字体写字体名，如“宋体”。对齐取 `"left"`、`"center"`、`"right"`、`"both"`（两端对齐）。颜色写六位十六进制，如 `"8C9BB0"`，不带“#”；底纹（`table.header_fill`、`code.fill`）可以写空串，表示不加。取值栏空着的，类型照缺省值。合并后颜色不是这样写的、版心（纸张减去页边距）的宽或高不大于 0，按配置错，退出码 2。

| 字段 | 含义 | 取值 | 缺省 |
|---|---|---|---|
| `page.width_cm`、`height_cm` | 纸张 | 数 | 21.0、29.7 |
| `page.margin_top_cm`、`margin_bottom_cm`、`margin_left_cm`、`margin_right_cm` | 页边距 | 数 | 2.5、2.5、2.0、2.0 |
| `page.header_distance_cm`、`footer_distance_cm` | 页眉、页脚到纸边 | 数 | 1.5、1.5 |
| `fonts.latin` | 西文和数字的字体，各处共用 | 字体名 | `"Times New Roman"` |
| `line_spacing.rule` | 正文、标题、目录、列表的行距方式 | `"auto"` 倍数；`"exact"` 固定值 | `"auto"` |
| `line_spacing.multiple`、`value_pt` | `auto` 时的倍数、`exact` 时的磅值 | 数 | 1.5、22.0 |
| `body.east_asia`、`size_pt`、`bold` | 正文的中文字体、字号、加粗 | | `"宋体"`、12.0、`false` |
| `body.left_indent_chars`、`right_indent_chars`、`first_line_indent_chars` | 正文的左缩进、右缩进、首行缩进 | 数 | 0、0、2.0 |
| `body.align`、`space_before_pt`、`space_after_pt` | 正文的对齐、段前、段后 | | `"both"`、0、0 |
| `doc_title.east_asia`、`size_pt`、`bold`、`align`、`space_before_pt`、`space_after_pt` | 文档名 | | `"黑体"`、18.0、`true`、`"center"`、12.0、18.0 |
| `doc_title.line_multiple` | 文档名的行距倍数；null 时按 `line_spacing` | 数或 null | null |
| `doc_title.exclude` | 第一行是这些一级标题时不当文档名 | 标题列表 | `[]` |
| `doc_title.fallback` | 没有文档名时文档属性的标题；null 时取 Markdown 的文件名 | 字符串或 null | null |
| `headings."1"`～`"6"` | 标题 1～6：`east_asia`、`size_pt`、`bold`、`space_before_pt`、`space_after_pt`、`page_break_before`（段前分页） | | 见下表 |
| `front_heading.east_asia`、`size_pt` | 前置标题（修订记录、目录这类）的字体、字号；null 时同标题 1 | 字体名、数或 null | null、null |
| `front_heading.bold`、`space_before_pt`、`space_after_pt` | 前置标题的加粗、段前、段后 | | `true`、6.0、6.0 |
| `toc.separate_section` | 目录单独成节：目录页不显示页码，正文从第 1 页起编 | 真假 | `true` |
| `toc.page_break_after` | 目录不单独成节时，目录后面第一个正文标题另起一页，不管它是几级 | 真假 | `true` |
| `toc.break_before_title` | 目录标题另起一页 | `"auto"` 紧跟文档名或在开头时不另起；`"always"` 总是另起 | `"auto"` |
| `toc.entries` | 目录条目怎样预先写 | `"headings"` 按正文标题写，文字去掉加粗记号、公式写成去掉定界符的式子，带估算页码；`"markdown"` 照 Markdown 目录里的条目写，层级照缩进，深过 `toc.depth` 的不写，不带页码 | `"headings"` |
| `toc.indent_step_chars`、`indent_step_twips` | 目录每深一级多缩进多少；前者不为 0 时按字符算。目录 1 到目录 `toc.depth`（至少到目录 3）各有样式 | 数 | 0、0 |
| `toc.leader` | 页码前的前导符 | `"dot"`、`"hyphen"`、`"underscore"`、`"middleDot"`、`"heavy"`、`"none"` | `"dot"` |
| `toc.east_asia`、`size_pt`、`bold` | 目录条目 | | `"宋体"`、12.0、`false` |
| `page_number.east_asia`、`size_pt`、`align` | 页脚的页码；对齐不能取 `"both"` | | `"宋体"`、10.5、`"center"` |
| `page_number.prefix`、`suffix` | 页码前后的字，如 `"— "`、`" —"` | 字符串 | `""`、`""` |
| `caption_style` | 表注、图注用的样式 | `"separate"` 自定义的“表题”“图题”；`"builtin"` 都用 Word 内置的“题注”，格式取 `figure_caption`，`table_caption` 不起作用 | `"separate"` |
| `table_caption`、`figure_caption` | 表注（在表格上方）、图注（在图下方）：`east_asia`、`size_pt`、`bold`、`align`、`space_before_pt`、`space_after_pt`、`line_multiple`（null 时按 `line_spacing`） | | 都是 `"黑体"`、12.0、`false`、`"center"`、null；段前段后表注 4.0、2.0，图注 2.0、4.0 |
| `table.show_all_borders`、`border_color`、`border_size_pt` | 表格框线：画不画、颜色、粗细 | | `true`、`"000000"`、0.5 |
| `table.header_east_asia`、`header_size_pt`、`header_bold`、`header_align` | 表头行 | | `"黑体"`、10.5、`false`、`"center"` |
| `table.header_fill` | 表头底纹；空串不加 | 颜色或 `""` | `""` |
| `table.body_east_asia`、`body_size_pt`、`body_align` | 表头以下的格 | | `"宋体"`、10.5、`"left"` |
| `table.cell_space_before_pt`、`cell_space_after_pt` | 表格里的段前、段后 | 数 | 0、0 |
| `table.cell_line_spacing_rule`、`cell_line_spacing_multiple`、`cell_line_spacing_pt` | 表格里的行距，写法同 `line_spacing` | | `"auto"`、1.0、18.0 |
| `table.cell_margin_top_twips`、`cell_margin_side_twips` | 单元格的上下、左右边距 | 整数 | 50、90 |
| `table.col_char_twips`、`col_base_twips` | 列宽：最长的格不超过 8 个字的列，宽为字数 × `col_char_twips` + `col_base_twips`；其余的列按内容长短分剩下的宽度；都是这种短列时剩下的宽度平分。页码引用表另算 | 整数 | 210、360 |
| `table.col_min_twips`、`col_too_narrow` | 最窄的列宽；不够时 `"widen"` 加宽到它，`"error"` 报错不生成 | 整数；`"widen"` 或 `"error"` | 450、`"widen"` |
| `figure.embed_mode` | 缺 `.vsdx` 的图：`"auto"` 嵌 PNG；`"visio"` 报错不生成；`"png"` 一律嵌 PNG。命令行 `--embed-mode` 盖过它 | | `"auto"` |
| `figure.space_before_pt`、`space_after_pt` | 图所在段落的段前、段后 | 数 | 3.0、3.0 |
| `figure.max_height_cm`、`width_reserve_twips` | 图最高多少；最宽为版心宽减 `width_reserve_twips` | 数、整数 | 21.0、200 |
| `figure.max_scale` | 非免转工程图在 Word 中的最大缩放比（免转截图保持 1.0），用于防止元素少、画布窄的图按原大显示字号过大 | 数，(0, 1] | 1.0 |
| `figure.aspect_tolerance`、`aspect_mismatch` | 预览图与 Visio 页面宽高比的容差（0.03 即 3%）；超了 `"warning"` 预警，`"error"` 报错不生成 | | 0.03、`"warning"` |
| `figure_table.enabled` | 图和图注放进 1 列 2 行的图框表；`false` 时是图段落加图注段落 | 真假 | `true` |
| `figure_table.show_borders`、`border_color`、`border_size_pt` | 图框表的框线 | | `false`、`"000000"`、0.5 |
| `lists.mode` | 编号条目和无序列表 | `"text"` 与正文同格式，无序列表项前写“•”；`"hanging"` 编号写成“N.”加制表符、悬挂缩进，无序列表用 Word 的项目符号 | `"text"` |
| `lists.indent_twips`、`hanging_twips`、`space_after_pt` | `hanging` 时的左缩进、悬挂缩进、段后 | | 840、360、2.0 |
| `lists.bullet`、`bullet_font`、`bullet_size_pt` | `hanging` 时的项目符号和它的字体、字号 | | `"●"`、`"宋体"`、8.0 |
| `code.latin`、`east_asia`、`size_pt` | 代码块的西文字体、中文字体、字号；不加粗 | | `"Consolas"`、`"宋体"`、10.5 |
| `code.line_multiple` | 代码块的行距倍数 | 数 | 1.0 |
| `code.border_size_pt`、`border_color` | 代码块四周框线的粗细、颜色。粗细换成八分之一磅取整后要在 2～96 之间（0.25～12 磅），左右缩进按取整后的线宽算 | | 0.5、`"000000"` |
| `code.padding_pt` | 框线离字多远（框内留白），左右缩进跟着它和线宽变（word.md 第 6 节） | 整数，0～31 | 4 |
| `code.fill` | 代码块的底纹；空串不加 | 颜色或 `""` | `""` |
| `code.space_before_pt`、`space_after_pt` | 块前、块后的空白，即代码块这一段的段前、段后 | 数 | 6.0、6.0 |
| `code.tab_spaces` | 代码里的一个制表符换成几个空格 | 整数 | 4 |
| `after_table_space_pt` | 紧跟在表格后面的段落（标题、代码块除外）的段前 | 数 | 0 |
| `default_tab_stop_twips` | 默认制表位；null 时不改 | 整数或 null | null |
| `explicit_zero_indent` | 样式里为 0 的缩进也写出来 | 真假 | `true` |
| `explicit_char_spacing` | 各样式写明字符间距为 0、不调整字距（文档默认写成 1 磅以上的字调整字距） | 真假 | `false` |
| `unsupported` | 排不了的写法（word.md 第 4 节） | `"warning"` 照原文排并预警；`"error"` 报错不生成 | `"warning"` |
| `page_refs.enabled` | 页码引用表，见本节末尾 | 真假 | `false` |
| `page_refs.page_columns` | 页码列的表头 | 列表 | `[]` |
| `page_refs.heading_keywords`、`header_keywords` | 所在标题含前者之一、或表头含后者之一的表格才算 | 列表 | `[]`、`[]` |
| `page_refs.prefix` | 页码单元格开头的字，如 `"详见："`。原稿里整串比，可以不写；生成时写在第一行 | 字符串 | `""` |
| `page_refs.cite` | 原稿里一处引用的写法，`{section}` 是节号，如 `"{section}节"`、`"第{section}节"` | 字符串，正好一个 `{section}` | `"{section}节"` |
| `page_refs.item` | 生成时每节一行的写法：`{section}` 节号，`{start}`、`{end}` 起止页码 | 字符串，`{start}` 在 `{end}` 前面 | `"{section}节，p{start} - p{end}"` |

标题 1～6 的缺省：

| 级 | `east_asia` | `size_pt` | `bold` | `space_before_pt` | `space_after_pt` | `page_break_before` |
|---|---|---|---|---|---|---|
| 1 | `"黑体"` | 12.0 | `false` | 6.0 | 3.0 | `true` |
| 2 | `"黑体"` | 12.0 | `false` | 4.0 | 2.0 | `false` |
| 3 | `"黑体"` | 12.0 | `false` | 3.0 | 1.0 | `false` |
| 4 | `"黑体"` | 12.0 | `false` | 2.0 | 0 | `false` |
| 5 | `"宋体"` | 12.0 | `true` | 1.0 | 0 | `false` |
| 6 | `"宋体"` | 12.0 | `true` | 0 | 0 | `false` |

- 标题 1 段前分页时，紧跟文档名、在文档开头或在目录那一节之后的第一个标题 1 不再分页。前置标题的样式基于标题 1，标题 1 段前分页时它们也各自另起一页。
- 页码引用表：`page_refs.enabled` 为真时，有一格表头正好是 `page_columns` 之一、并且所在标题含 `heading_keywords` 之一或表头含 `header_keywords` 之一的表格算页码引用表。它的页码列里，写成“可有可无的 `prefix`，接一处或几处按 `cite` 写的引用”的单元格（缺省配置下如“3.2节”“2.1节、3.4节”，引用之间用顿号、逗号、分号或空白隔开）改写成：第一行 `prefix`，下面每节一行，按 `item` 写，`{start}`、`{end}` 是指向这一节起止处的页码域。没有节号或夹着别的说明的单元格（如“—”“3.2节附近”）照原文。
- 全文没有编号的节时（单独成文、引用另一份文档的对照表），页码列照原文排并预警；有编号的节而引用了正文里没有的节时报错，不生成。

项目配置改版式，只写要改的几项：

```json
{
  "word": {
    "page": {"margin_left_cm": 2.5, "margin_right_cm": 2.5},
    "headings": {"1": {"size_pt": 16.0, "bold": true}, "2": {"size_pt": 14.0, "bold": true}},
    "line_spacing": {"rule": "exact", "value_pt": 22.0},
    "figure_table": {"show_borders": true}
  }
}
```

## 4 命令行里的等价写法

下面的参数等于在项目配置之上再加一层：

| 参数 | 等于 |
|---|---|
| `--forbid 甲,乙` | `words.forbid` 追加 |
| `--forbid-regex '甲;;乙'` | `words.forbid_patterns` 追加，用“;;”分隔 |
| `--allow 甲,乙`（也可写 `--allow-words`） | `words.allow` 追加 |
| `--order-pairs 甲:乙,丙:丁` | `words.order_pairs` 追加 |
| `--chapter-level N` | `structure.chapter_level` |
| `--start-chapter N`（或 `auto`） | `structure.start_chapter` |

要整个换掉文档配置里的词表，写项目配置。
