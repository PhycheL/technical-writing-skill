---
name: doc-output
description: 出稿工具：技术文档的合稿、统一图表编号、检查格式、图转 Visio、Markdown 转 Word，照文档技能给的配置执行。要把分稿合成一本，要给图注表注和正文引用统一编号，要按某种文档的规定查格式，要把图转成 Visio 或把 Markdown 转成 Word 时使用。
---

# 出稿工具

五个命令照一份文档配置执行，都在本技能的 `scripts/` 下：合稿 `assemble.py`、统一图表编号 `renumber.py`、检查格式 `check.py`、图转 Visio `to_visio.py`、Markdown 转 Word `to_word.py`。前三个只用 Python 标准库；后两个另要的运行环境写在各自的一节。
下文 `<出稿工具>` 指本技能的目录，`<文档技能>` 指那份文档所属技能的目录。

## 开工前备齐

- 文档配置：`<文档技能>/config/` 下这种文档的那份，用 `--config` 给。文档技能的步骤里写明用哪份；找不到对应的配置时问用户。
- 项目配置（需要时）：这次任务自己的增删，如照录区的标题（`structure.verbatim_sections`）、项目里的禁用词、放行的词、误判的复合词，写成一个 JSON 放在任务目录，用 `--project` 给。写法见 [references/config.md](references/config.md) 第 2 节。文档配置不为一次任务改动。
- 一次任务里每个命令都给同一份 `--config`、同一份 `--project`。配置不同，认出的跳过区和引用就不同，分稿自检、合稿、检查成稿的结论对不上；转 Visio 跳过哪些图、转 Word 用什么版式也取自它。
- Pandoc：配置开着 M11（用 Pandoc 实测）时要能运行 `pandoc`，没有就请用户装上。

## 次序

先把 Markdown 定稿：照下面两种走法之一，走到检查通过。出稿时再转 Visio（“图转 Visio”一节），最后转 Word（“Markdown 转 Word”一节）。

### 分章写、再合成一本的文档

1. 分稿自检：每个分稿各跑一次，`--part` 表示它只是全书的一部分。

   ```
   python3 <出稿工具>/scripts/check.py chapters/02-需求分析.md --part --config <文档技能>/config/<文档>.json
   ```

   图片和图源有两种放法，看文档配置的 `assemble.image_base`（[references/commands.md](references/commands.md) 4.2）：

   - `part`：随分稿放，路径相对分稿所在目录。自检不另给参数；合稿时能把图片汇集到成稿目录。
   - `output`：放在成稿所在目录的 `images/`、`diagrams/` 下，路径相对成稿目录，分稿放在哪里都行。自检时加 `--image-base <成稿目录>`；合稿不汇集。

   做完：每个分稿退出码 0。输出里“没有核对的引用”（JSON 里是 `unchecked_refs`）指向这个分稿以外，合稿时核对。

2. 合稿：按清单把分稿合成一本，统一图表编号，按分稿改引用，处理图片路径。清单的写法见 [references/commands.md](references/commands.md) 4.1。

   ```
   python3 <出稿工具>/scripts/assemble.py --manifest manifest.json --out 全书.md --config <文档技能>/config/<文档>.json
   ```

   做完：退出码 0，成稿已写出；报出的 N06、N08 预警逐条到分稿里处理完，再合一次（见下面“拿不准的引用”）。

3. 检查成稿：

   ```
   python3 <出稿工具>/scripts/check.py 全书.md --config <文档技能>/config/<文档>.json
   ```

   做完：退出码 0，预警逐条看过，该改的改完。

### 一个文件写成的文档

1. 统一编号：`python3 <出稿工具>/scripts/renumber.py 文档.md --config <文档技能>/config/<文档>.json`。做完：退出码 0；N06、N08 处理完。
2. 检查：`python3 <出稿工具>/scripts/check.py 文档.md --config <文档技能>/config/<文档>.json`。做完：退出码 0，预警逐条看过。

先编号再检查：图表号不连续这类问题，统一编号就改掉了。改了正文以后，从统一编号（或合稿）重跑。

## 读结果

- 每个问题一行：`文件:行: [检查编号 级别] 说明`，最后一行是错误、预警、提示的个数。检查编号的含义查 [references/checks.md](references/checks.md)。
- 合稿和统一编号有错误时不写文件；照说明改完再跑。退出码 2 是命令行、配置、输入或路径有错，说明里写了是哪一项。
- 要逐项处理时加 `--json`，问题在 `issues` 里，每个候选引用的判定在 `refs` 里。

### 拿不准的引用

N06（图表引用）、R02（章节引用）是命令判不清的地方：不改号，也不核对。

- 统一编号时，N06 的号这次要改成别的号就是错误，不写文件：留着旧号，改完以后它会被当成新号。号不变时是预警，照常写文件。
- 合稿不改分稿，N06 是预警：到分稿里处理，再合一次。

逐条处理：

- 是本文档的引用：改写这一句，让号前面是“见”“如”这类词或标点、空格，如“签到流程见表 2”。同套文档名在这一句前面的分句里时，章节引用也可以在后面接上中文引号里的本节标题，如“本文档 2.1 节“预约登记设计””（recognition.md 5.2）。
- 不是引用（“签到表 1 份”）：把前面的词追加进项目配置的 `references.not_ref_words`；词表管不到的个别说法写进 `references.exclude_patterns`。
- 指别的文档：写明文档名，同套的文档写章节号或图表名称，不写对方的图表号（N08）。

判定的规则见 [references/recognition.md](references/recognition.md)。

## 图转 Visio

出稿时才转。`to_visio.py` 把图的 HTML 页面转成原生可编辑的 Visio，每张图一个 `.vsdx`，与图的 HTML 同名：

```
python3 <出稿工具>/scripts/to_visio.py <图目录> --out <vsdx 目录> --config <文档技能>/config/<文档>.json
```

- 画图技能（doc-figures）画的页面和旧的 Mermaid 页面都能转，命令按页面内容分开压平。画图技能要与本技能并排放着；运行环境与画图相同（Node、playwright-core、本机 Chrome），另要 Python 3.9 或更新。
- 文件名以文档配置 `figures.source.exempt_prefixes` 里的前缀开头的页面（界面原型这类）跳过。多图的层次框图页面不转，由同一个图目录里 `gen-layers.mjs --split` 出的单图页面来转，缺了单图页面报不通过。
- 做完：退出码 0，要转的图每张都是“通过”。没通过的图不写 `.vsdx`，`--out` 里以前转的同名 `.vsdx` 也删掉；提示的意思和处理见 [references/visio.md](references/visio.md) 第 5 节。

## Markdown 转 Word

出稿最后一步。`to_word.py` 把定稿的 Markdown 转成 Word，`.docx` 与 Markdown 同名、在同一个目录，生成后接着检查，检查通过才换掉同名的旧文件：

```
<工具目录>/venv/bin/python <出稿工具>/scripts/to_word.py 文档.md --config <文档技能>/config/<文档>.json
```

- 运行环境：Python 3.9 或更新，加 python-docx 1.2.0，有公式时另要 latex2mathml。`<工具目录>/venv` 是装着它们的虚拟环境，装法见 [references/word.md](references/word.md) 第 2 节。
- 版式取自配置的 `word` 一节；这次任务要改的写进项目配置，用 `--project` 给。
- 有同名 `.vsdx` 的图嵌成可编辑的 Visio 对象，所以先做上一节的图转 Visio，图改过就重转：转 Word 只按文件名找 `.vsdx`，不管它是不是这一次转的。缺 `.vsdx` 时怎样办由配置定（references/word.md 第 5 节）。
- 交稿时告诉用户：在 Word 里打开时选更新域，目录和页码引用的页码才准；装了 Visio 的电脑上双击图能编辑。
- 做完：退出码 0，每份都是“检查通过”，预警逐条看过。没生成或检查不通过时，提示的意思和处理见 references/word.md 第 7 节。

## 参考

- [references/commands.md](references/commands.md)：合稿、统一图表编号、检查格式三个命令的全部参数、合稿清单、输出和退出码。
- [references/config.md](references/config.md)：配置的几层、合并和继承（`extends`）、全部字段和缺省值。
- [references/checks.md](references/checks.md)：每个检查编号查什么、报在哪一行、参数，以及文档技能怎样加自己的检查。
- [references/recognition.md](references/recognition.md)：跳过区、标题和章、图注表注、图表引用和章节引用怎样认，合稿时引用指哪个分稿。
- [references/visio.md](references/visio.md)：图转 Visio 的参数、运行环境、转出的图什么样、哪些图不转、提示的意思和处理。
- [references/word.md](references/word.md)：Markdown 转 Word 的参数、运行环境、认哪些写法、图怎样嵌、版式、检查查什么和提示的处理、导出。
