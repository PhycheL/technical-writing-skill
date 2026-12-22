# 合稿、统一图表编号、检查格式三个命令的参数和输出

本文讲 assemble.py、renumber.py、check.py 三个命令，下文的“三个命令”都指它们；图转 Visio、Markdown 转 Word 的参数见 [visio.md](visio.md)、[word.md](word.md)。
`<出稿工具>` 指 doc-output 技能的目录，`<文档技能>` 指那份文档所属技能的目录。三个命令只用 Python 标准库，Python 3.9 以上都能跑。
配置的写法见 [config.md](config.md)；检查项见 [checks.md](checks.md)。

## 1 共同的参数

| 参数 | 含义 |
|---|---|
| `--config 文件` | 文档配置，必填 |
| `--project 文件` | 项目配置 |
| `--forbid`、`--forbid-regex`、`--allow`、`--order-pairs`、`--chapter-level`、`--start-chapter` | 等于在项目配置之上再加一层，见 config.md 第 4 节 |
| `--json` | 只输出一个 JSON 对象 |

- 一次任务里三个命令给同一份 `--config`、同一份 `--project`。照录区、引用的词表都只写在配置里，配置不同，三个命令认出的跳过区和引用就不同。
- 文档、分稿、清单读不了（不存在、没有权限、不是 UTF-8）时退出码 2，说明里写出是哪个文件。

## 2 check.py：检查格式

```
python3 <出稿工具>/scripts/check.py <文档.md> --config <文档技能>/config/<文档>.json [--project <项目配置>]
    [--part] [--scope 编号] [--image-base 目录] [--only 编号,...] [--skip 编号,...] [--strict]
    [--vocab] [--stats] [--outline] [--json]
```

- 只读文件，不改文件。
- `--part`：这个文件只是全书的一部分（单章自检），见 recognition.md 第 2 节。
- `--scope 编号`：把配置里这个范围的规则套到整个文件。
- `--image-base 目录`：图片路径以哪个目录为准，缺省是文档所在目录。图片放在成稿目录时（4.2），单章自检给成稿目录。
- `--only`、`--skip`：只做、不做哪些检查，不改配置里的级别。
- `--strict`：预警也算不通过。
- `--vocab`、`--stats`、`--outline`：文本输出里另打印英文词、统计、标题大纲（JSON 里总是有）。统计一行写字数、图数，带表注的表和不带表注的表分开报，再写章、节、小节各几个，如“统计：1830 字；图 6 张；带表注的表 2 张、不带表注的表 1 张；章 3 个、节 9 个、小节 14 个”；数法见 checks.md 第 7 节 I02。
- 退出码：0 通过；1 有错误（加 `--strict` 时有预警也算）；2 命令行、配置或输入有错。

## 3 renumber.py：统一图表编号

```
python3 <出稿工具>/scripts/renumber.py <文档.md> --config <文档技能>/config/<文档>.json [--project <项目配置>]
    [--part] [--dry-run] [--no-toc] [--json]
```

- 认图注表注和引用，按 recognition.md 第 3、4 节改号；`toc.refresh` 为真时重建目录；文档里没有目录、`toc.insert` 不是 `never` 时插入目录（`--part` 时不插）。`--no-toc` 不动目录。
- 只报和编号有关的问题（checks.md 第 8 节）。有错误时不写文件。
- 拿不准的候选（N06）不改号。它的号这次要改成别的号时算错误，不写文件，因为改完以后这个旧号会被当成新号；说明里写出这个号改成几号。号不变时是预警，照常写文件。处理办法见 [SKILL.md](../SKILL.md) 的“拿不准的引用”。
- `--part`：本文件自有范围以外的引用不改，列进 `unchecked_refs`（文本输出里是“没有改的引用”）。别的分稿按号引用这个分稿的图表时，单独给它改号会让那些引用对不上；分章写的文档由合稿统一编号。
- 写回时换行统一为 LF，文末留一个换行。没有改动时文件内容不变。
- 退出码：0 写了文件（`--dry-run` 时：可以写）；1 因为有错误没有写；2 命令行、配置或输入有错，或者写文件时出错。

## 4 assemble.py：合稿

```
python3 <出稿工具>/scripts/assemble.py (--manifest <清单.json> | <分稿1.md> <分稿2.md> ...) --out <成稿.md>
    --config <文档技能>/config/<文档>.json [--project <项目配置>]
    [--title 标题] [--include-toc] [--heading-shift N] [--collect-assets] [--assets-dir 目录]
    [--force] [--dry-run] [--json]
```

做的事，依次是：

1. 逐个读分稿，换行统一为 LF，去掉首尾空行；按 `heading_shift` 平移标题（代码块里不动）。
2. 逐个分稿认跳过区。分稿结束时没闭合的代码块、公式块、HTML 注释报 M13，不延到下一个分稿。
3. 依次拼接：总标题、各项，项与项之间空一行；`assemble.unnumbered_headings` 为 `below_numbered` 时给不编号的标题定级。
4. 按全书认图注表注和候选，定章、统一给号，按分稿作用域改引用（recognition.md 第 6 节）。
5. 处理图片路径，独占一行的和夹在文字里的都处理；要汇集时算出每个文件复制到哪里（4.2）。
6. 重建或插入目录；`collapse_blank_lines` 为真时并空行。
7. 查要写的路径（4.3）。没有错误才复制图片、写成稿。

- 合稿只报和拼接、编号有关的问题（checks.md 第 8 节）；合完以后对成稿跑 check.py。
- 合稿不改分稿。拿不准的候选（N06）合稿时是预警，到分稿里处理（SKILL.md 的“拿不准的引用”），再合一次。
- 命令行参数高于清单：`--title`、`--include-toc`、`--collect-assets`、`--assets-dir` 覆盖清单里的同名键；`--heading-shift` 覆盖每一项的 `heading_shift`。
- 退出码：0 写了成稿（`--dry-run` 时：可以写）；1 因为有错误没有写；2 命令行、配置、输入或路径有错，或者写文件时出错。

### 4.1 合稿清单

```json
{
  "title": "某某系统技术方案",
  "include_toc": true,
  "collect_assets": true,
  "sections": [
    {"file": "chapters/01-概述.md"},
    {"file": "chapters/02-需求分析.md", "name": "需求分析"},
    {"heading": "## 3 分系统设计", "intro": "各分系统共用统一身份认证与日志服务。"},
    {"file": "chapters/03-1-甲分系统.md", "heading_shift": 1}
  ]
}
```

| 键 | 值 | 含义 | 缺省 |
|---|---|---|---|
| `title` | 字符串 | 总标题，写成成稿第一行的一级标题 | 无 |
| `include_toc` | 真假 | 在总标题后插入目录 | `false` |
| `collect_assets` | 真假 | 覆盖配置的 `assemble.collect_assets` | 配置的值 |
| `assets_dir` | 非空字符串 | 覆盖配置的 `assemble.assets_dir` | 配置的值 |
| `chapter_heading_level` | 1～6 或 `"auto"` | 覆盖 `structure.chapter_level` | 配置的值 |
| `start_chapter` | 不小于 0 的整数或 `"auto"` | 覆盖 `structure.start_chapter` | 配置的值 |
| `toc_depth` | 1～6 | 覆盖 `toc.depth` | 配置的值 |
| `sections` | 非空列表 | 各项，按次序拼接 | 必填 |

`sections` 里每一项：

| 键 | 值 | 含义 | 缺省 |
|---|---|---|---|
| `file` | 非空字符串 | 分稿文件，相对清单所在目录；和 `heading` 二选一 | — |
| `heading` | 非空字符串 | 只放一行标题的项，如 `"## 3 分系统设计"` | — |
| `intro` | 字符串 | 跟在 `heading` 后面的一段文字 | 无 |
| `name` | 字符串 | 分稿的名称，用来判断跨分稿的引用指哪个分稿 | 分稿里认出的第一个标题，去掉章节号 |
| `heading_shift` | 整数 | 标题平移几级，结果限制在 1～6 级 | 0 |
| `asset_prefix` | 字符串 | 这个分稿汇集图片时的前缀模板 | 配置的 `assemble.asset_prefix` |

- 键以“_”开头的是注释。有没有定义的键、值的类型不对时，命令报出是哪一项，退出码 2，什么都不写。项里的 `target_chapter`、`keep_captions` 不起作用，只记进输出的 `notes`。
- 照录区不写在清单里：写进项目配置的 `structure.verbatim_sections`，三个命令都用 `--project` 给。项里写 `verbatim_sections`、`skip_sections` 时退出码 2。
- 不用清单时，命令行依次给分稿文件，每个文件是一项。

### 4.2 图片放在哪里

两种放法，由文档配置的 `assemble.image_base` 定；文档技能的步骤里写明这种文档用哪种。

| | 图片随分稿放 | 图片放在成稿目录 |
|---|---|---|
| 配置 | `assemble.image_base` 为 `part`（缺省） | `assemble.image_base` 为 `output` |
| 图片和图源放在 | 分稿旁边 | 成稿所在目录下，如 `images/`、`diagrams/`；分稿放在哪里都行 |
| 分稿里的图片路径 | 相对分稿所在目录 | 相对成稿所在目录 |
| 单章自检 | 不用给 `--image-base` | 给 `--image-base <成稿目录>`；没给又找不到图时，F01 的说明里提示 |
| 合稿 | 图片路径改成相对成稿所在目录；`collect_assets` 为真时把图片和它的同名文件（`asset_siblings`）复制到成稿目录下的 `assets_dir`，文件名加前缀（config.md 3.6） | 图片路径不改，只核对文件存在；不能汇集 |

### 4.3 写文件之前查的路径

写任何文件之前先查下面几项，有一项不过就报错退出（退出码 2），什么都不写：

- 成稿和汇集的目标不能是输入：分稿、清单、图片和图片的同名文件（`asset_siblings`）。加 `--force` 也不行。已存在的路径按文件身份比，硬链接、只差大小写的同一个文件都算同一个。
- 汇集图片时，目标不能是来源本身、另一张要复制的图或成稿；两个来源不能复制到同一个目标。
- 要写的路径不能是已有的目录；已有的文件要可写；还不存在的，最近的已有上级要是可写的目录。要复制的图片要可读。
- `assemble.image_base` 为 `output` 时不能汇集图片。
- `--out` 已有一份文件、它的第一个非空行和这次的成稿不同（像是别的文档）时，确认要覆盖再加 `--force`。第一个非空行相同的直接覆盖，重新合稿不用加 `--force`。

查过以后写文件时仍出错（如磁盘满），退出码 2，说明里写出是哪个路径。这时已经复制的图片留在原处，成稿没有写。

## 5 输出

文本输出每个问题一行，最后一行是合计：

```
全书.md:66: [F02 错误] 图注“图 3-2 预约提交过程”和替代文字“图 3-2 预约提交流程”不一致
全书.md:-: [M11 错误] Pandoc 实测有 1 处无序列表
错误 2，预警 0，提示 0
```

`--json` 时只输出一个 JSON 对象。check.py 的：

```json
{
  "command": "check",
  "file": "全书.md",
  "config": ["/…/config/bid.json", "/…/project.json"],
  "summary": {"error": 1, "warning": 0, "info": 0},
  "issues": [
    {"check": "F02", "level": "error", "file": "全书.md", "line": 12, "message": "…", "excerpt": "…"}
  ],
  "unchecked_refs": [{"file": "02.md", "line": 9, "text": "图 3-2"}],
  "stats": {"chars": 1830, "figures": 6, "tables": 2, "tables_uncaptioned": 1, "chapters": 3, "sections": 9, "subsections": 14, "pages": 5.6},
  "english_words": [{"word": "MECE", "count": 1}],
  "outline": [{"line": 7, "level": 2, "number": "1", "title": "概述"}],
  "refs": [{"file": "全书.md", "line": 20, "text": "表 1", "kind": "表", "source": "text", "class": "uncertain", "reason": "…"}]
}
```

- `line` 为 null 的问题不落在某一行。
- `stats`：`tables` 是带表注的表，`tables_uncaptioned` 是不带表注的表；`chapters`、`sections`、`subsections` 是章、节、小节的个数；配了 `page_estimate` 才有 `pages`。
- 三个命令都有 `refs`，列出跳过区以外每个图表候选的判定，check.py 还列出章节引用。`kind` 为“图”“表”或 `section`（章节引用），`source` 为 `text`（正文）或 `alt`（替代文字），`class` 为 `ref`、`not_ref`、`external`、`uncertain`。查误报、漏报时看它。
- `unchecked_refs`：check.py 和带 `--part` 的 renumber.py 有，列出不在本文件范围里、没有核对或没有改的引用。
- renumber.py 另有 `changes`（每处改了号的图注表注和引用：种类、旧号、新号、行号）、`toc_rebuilt`、`toc_inserted`、`changed`、`written`。
- assemble.py 另有 `output`、`parts`（每个分稿在成稿里的起止行）、`assets`（复制的文件）、`changes`、`notes`（清单里写了、但不起作用的键）、`written`。
- 合稿时 `issues`、`refs`、`changes` 里的文件和行号指回分稿；只出现在成稿里的内容（总标题、目录、清单里的标题项）指成稿。
