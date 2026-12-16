# 配置：怎样写、怎样合并、有哪些字段

三个命令都读同样的配置。检查项的编号、参数见 [checks.md](checks.md)；认法见 [recognition.md](recognition.md)。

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
- 一次任务的三个命令给同一份文档配置、同一份项目配置。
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

`allow` 的作用：V01、V07、F11 匹配之前先遮掉命中 `allow` 的文字；V09 遇到和 `allow` 里某个词相同（不分大小写）的产品名不报；V10 遇到和 `allow` 里某个词完全相同的标识不报。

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
