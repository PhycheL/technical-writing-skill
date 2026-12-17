# 软件项目文档技能的去处对照

每行一项：来源里的一条，落在本技能哪个文件哪一节；没收的写明为什么。

- 去处里不带目录的文件名都在 `skills/software-project-docs/references/` 下；`SKILL.md`、`config/`、`scripts/`、`assets/` 指本技能里的。
- `spd/` 是 `ref/software-project-docs/`，`um/` 是 `ref/user-manual/`，`fig/` 是 `skills/doc-figures/`，`out/` 是 `skills/doc-output/`。
- “行文”“标题”“组织”是写作原则的条目号；“甲 3”“乙 2”“丙 1”是 SKILL.md 的步骤。
- 交接清单的条目写成“文件号 所在小节 第几条”，如“05 ⑨ 第 3 条”。

## 1 placement 第 3 节归本技能的条目

| 条目 | 内容 | 去处 | 说明 |
|---|---|---|---|
| M29 | 只提排在前面的文档，不提系列外的上游材料 | suite.md 第 3 节；config/ 三份的 `words.forbid`（V01） | 原样收 |
| M51 | 角色一致 | srs.md 第 4 节 1.6 下第一条；manual.md 第 3 节 1.5；organizer.md 第 2 节第 4 项；figures.md 第 5 节；review.md 第 1 节第 5 条 | 原样收 |
| M87 | 一级标题“<软件名称> <文档名称>” | shared.md 第 1 节；manual.md 第 3 节开头 | 中间空一格，照 spd/SKILL.md:159 和 placement（主会话裁决）；书名号里的《<软件名称>需求规格说明》照旧不空格 |
| M46 | 简称在哪里给出（部分） | shared.md 第 1 节 1.1 一条、第 2 节“行文 6.1”一行；suite.md 第 3 节最后一条 | 通用部分在行文 6.1 |
| M69 | 文档概述说明各章和编号方式（部分） | shared.md 第 2 节“行文 8.1”一行；srs.md 第 4 节 1.3；design.md 第 5 节 1.2；manual.md 第 3 节 1.3 | 通用部分在行文 8.1 |
| M104 | 文档概述里说明 UML 记法（部分，前两份） | shared.md 第 2 节“行文 10.6”一行；srs.md 第 4 节 1.3；design.md 第 5 节 1.2 | 手册讲的是截图标注的意思，同一行 |
| M9 | 需求写“做什么”，写能感知、能验证的内容 | srs.md 第 1、2 节 | 原样收 |
| M12 | 界面按钮、菜单换成界面提供的信息和操作 | srs.md 第 2、3 节；shared.md 第 2 节“行文 6.6”一行；review.md 第 1 节第 1 条 | 原样收 |
| M48 | 需求条目以“本系统应”开头，每条可验证 | srs.md 第 5 节第 4 条；review.md 第 1 节第 3 条 | 开头的简称照 1.1 给出的，样例是“本系统” |
| M89 | 第 3 章章名照依据取 | srs.md 第 4 节“第 3 章 非功能需求” | 原样收；设计方案的第 3 章跟着改名，design.md 第 5 节 |
| M129 | 需求条目表的表注 | srs.md 第 5 节第 4 条 | 原样收 |
| M8 | 需求写做什么，设计是概要设计（部分） | srs.md 第 1、2 节；design.md 第 2 节；suite.md 第 1 节 | 通用部分在行文 2.1 |
| M28 | 不设追踪表；对应关系只在映射表（部分） | srs.md 第 1 节；suite.md 第 4 节；shared.md 第 2 节“行文 3.7”一行；scripts/mapping_table.py 查正文里的需求编号和“覆盖需求” | 通用部分在行文 3.7 |
| M57 | 字段类型、校验算法写中文名（部分） | srs.md 第 2 节第 5 条、第 3 节第 4 行 | 通用部分在行文 2.4 |
| M63 | 功能项概述段写问题和使用者（部分） | srs.md 第 5 节第 1 条；手册一半见本表 M63 手册一行 | 通用部分在行文 7.3 |
| M140 | 依据没给数值：先问，给不了只写能力，章首说明（部分） | srs.md 第 2 节最后一段、第 4 节第 3 章第 2 条；review.md 第 1 节第 6 条 | 通用部分在行文 4.4 |
| M88 | 设计方案功能章节标题加“设计” | suite.md 第 2 节；design.md 第 5 节第 2 章；mapping_table.py 查 | 原样收 |
| M16 | 数据写到概念一级（部分） | design.md 第 2 节第 1 条、第 6 节第 7 条；figures.md 第 2 节选图表 | 画法在 fig/ 的类图规定 |
| M17 | 接口写到功能一级（部分） | design.md 第 2 节第 2 条、第 6 节第 8 条 | 原样收 |
| M64 | 设计要点编号列出，每条带原因（部分） | design.md 第 6 节第 3 条和最后一段；shared.md 第 2 节“行文 7.4”一行 | 与行文 7.4、标题 3.5 的关系写在 design.md 第 6 节（任务书定第 5 条） |
| M66 | 篇幅以讲清思路为准（部分） | design.md 第 6 节第一句 | 字数、图数不进技能 |
| M32 | 成套手册的缺口保留章节，写一句提示（部分） | manual.md 第 6 节；config/manual.json 的 V01 `allow_lines`、F12 `exempt_lines`，扩展检查 SP01（scripts/manual_checks.py）；shared.md 第 2 节“行文 4.1”一行 | 提示句“本节功能尚未实现，实现后补充。”（执行者定）；SP01 查这一节只有这一句 |
| M54 | 叫法对上；界面上的软件名先与用户定（手册部分） | manual.md 第 2 节“叫法”；乙 1 第 4 条 | 通用部分在行文 6.5 |
| M55 | 界面文字照抄加引号（手册部分） | manual.md 第 1 节第 1 条；shared.md 第 2 节“行文 6.6”一行 | 通用部分在行文 6.6 |
| M33 | 只写界面上真有的功能（成套也成立） | manual.md 第 1 节第 1、5 条；review.md 第 3 节第 1 条 | “真实运行的软件”照原则 5 改成“界面：运行的软件或原型” |
| M34 | 缺陷造成的现象写成中性说法（成套也成立） | manual.md 第 7 节第 3 条；review.md 第 3 节第 7 条 | 例子换成会议室清单 |
| M45 | 操作动词统一（成套也成立） | manual.md 第 4 节“本文档的例外和取值”第 5 条 | 原样收 |
| M98 | 代码用带语言标注的代码块（成套也成立） | manual.md 第 4 节“代码块”一条；shared.md 第 2 节“行文 9.1”一行；config/manual.json 的 M01 | 行文 9.1 的例外；转 Word 时照出稿工具的代码块版式排（manual.md 第 4 节同一条的末句） |
| M117 | 截图上的标注（成套也成立） | manual.md 第 5 节“标注”一条 | 样式和用法在 fig/references/screenshot.md |
| M54、M55、M63 手册一半 | 叫法、界面文字、开头写解决什么 | manual.md 第 2 节、第 1 节、第 4 节第 1 条 | 同上几行 |
| M97 | 段落标签“功能说明：”“操作步骤：”“注意：” | manual.md 第 4 节“段落标签”一条；shared.md 第 2 节“标题 3.5”一行 | 成套手册照 um 的格式用段落标签（执行者定） |
| M73（3.5） | 标题编号格式 | shared.md 第 1 节“标题层级”一条；config/common.json、manual.json 的 L01～L04 | 原样收 |

## 2 交接清单归本技能的条目

### 01 画图

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑨ 第 1 条 Mermaid 那一套留在本技能 | scripts/render-mermaid.mjs、check-mermaid.mjs、lib/mermaid.mjs；assets/mermaid/；mermaid.md | diagram-page.mjs 不带，改用 out/ 的 mermaid-page.mjs（03 ⑨ 第 1 条）；diagrams.md 的 Mermaid 语法不搬，见本文件第 5 节 |
| ⑨ 第 2 条 选图表、图源命名、图名不带图号 | figures.md 第 2 节；mermaid.md 第 2 节第 1 条 | 选图表里功能组成改成组成图 |
| ⑨ 第 3 条 英文放行表与 XQ 前缀 | scripts/check-mermaid.mjs；mermaid.md 第 3 节第 2 条 | 放行表照旧，XQ 开头的不算；项目词用 `--allow` |
| ⑨ 第 4 条 拿掉“工作台” | design.md 第 2 节、第 7 节样例；figures.md 第 2 节时序图一条 | 技能里没有这个词，check_project_words.py 零命中 |
| ⑨ 第 5 条 类图操作、复合状态画不了；界面一方当不当参与者 | figures.md 第 4 节；figures.md 第 2 节时序图一条 | 界面部件当参与者，放在角色和服务之间（执行者定，照 spd 原来的做法） |
| ⑥ 第 5 条 包图式功能分解图 | figures.md 第 2 节选图表“功能组成｜组成图”；甲 2 建 figures/composition；figures.md 第 3 节组成图命令 | 任务书定第 10 条：用组成图 |
| ⑩ 第 1 条 截图的内容规定留在手册 | manual.md 第 5 节；依据是界面（运行的软件或原型）见 manual.md 第 1 节 | 截图脚本放 `<工作目录>/shots/<代号>/`，与 fig/references/prototype.md 第 4 节的截图清单放在一起 |
| ⑩ 第 2 条 图题与正文引用、图号写 N | manual.md 第 4 节第 2 条和样例；organizer.md 第 3 节临时号段 | 引出句改成“如图 3 所示”（05 ⑩ 第 1 条）；分稿正文写“图 N”报 N07，所以分写用临时号段 101、201 |
| ⑩ 第 3 条 改过接口返回值看到的“缺陷”要重截 | manual.md 第 5 节“难以走到的状态”、第 7 节第 2 条 | 只在依据是运行的软件时 |
| ⑩ 第 4 条 截图脚本指向 fig/，环境变量改名 | 乙 2；manual.md 第 5 节开头 | 环境变量不重写，照 fig/references/runtime.md |

### 02 合稿、编号、检查

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑨ C46 Mermaid 图源的写法 | scripts/check-mermaid.mjs；mermaid.md 第 2 节 | 查标题不带图号、没有自带样式、引用了 assets 的三个文件 |
| ⑨ C49、C50、C51 需求编号、映射、映射表章 | scripts/mapping_table.py；srs.md 第 6 节；suite.md 第 4 节 | 只查需求规格说明一侧时不给 `--design` |
| ⑨ 映射表另写脚本，在统一编号之后跑 | scripts/mapping_table.py；甲 5；suite.md 第 4 节 | 跑完再统一编号一次，目录才收进映射表一章 |
| ⑨ 固定提示句写进 allow_lines、exempt_lines，改 spd-manual/broken 期望值 | config/manual.json；tests/doc-output/fixtures/spd-manual/broken/expected.json | 第 25～27 行不再报 V01、F12；另加 SP01 查这一节只有这一句 |
| ⑨ 图片和图源放成稿目录，分稿自检加 `--image-base` | 甲 3 第 5 条、甲 4、乙 6；organizer.md 第 4 节；figures.md 第 1 节 | 原样收 |
| ⑨ 29 个产品名、vue 扩展名复核 | config/common.json，保持原样 | 都是通行的技术产品名，不是项目词（执行者定） |
| ⑨ 成套手册 F14 的级别 | config/manual.json 的 F14 定为错误；manual.md 第 4 节最后一条 | 跟着改了 scenarios.json 的 A17 和 compare/differences.md 一行（10 ⑨ 一条） |
| ⑤ 之后按原则看各配置该开哪些检查 | config/common.json 加 F05 上方引出、F06“图 X-Y 中，”、T04、T05、M08、M12、V03～V08、六级标题；config/manual.json 加 F05、F06 段落、M02、M06、M08、N08、V03～V08，F12 改错误 | 需求规格说明、设计方案的样稿跟着在图后说明前加“图 X-Y 中，” |
| ⑧⑨⑩ 旧脚本名、旧参数换成三个命令，命令照抄能跑 | SKILL.md 甲 3、甲 4、甲 5、乙 6、乙 7、丙 2；tests/software-project-docs/run.py 照抄跑 | 原样收 |
| ⑩ 第 1 条 “如下图所示”与 V06 | manual.md 第 4 节第 2 条；config/manual.json 的 V06 | 成套手册照建议改，见 05 ⑩ |
| ⑩ 第 2 条 截图放成稿目录、`--image-base` | 乙 6；organizer.md 第 4 节 | 同 ⑨ 那一条 |
| ⑩ 第 3 条 正文夹小图、F14 | manual.md 第 4 节最后一条；config/manual.json 的 F14 | 同 ⑨ 那一条 |
| ⑩ 第 4 条 F12 的级别 | config/manual.json 的 F12 定为错误，加 `exempt_titles`、`exempt_lines` | 每个没有下级节的编号节至少一张，与 `skip_with_children: all` 一致；第 1 章讲概况的几节和只写固定提示的节不配图，manual.md 第 5 节“数量” |

### 03 转 Visio

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑧⑨ 第 1 条 什么时候转 Visio | 甲 9 第一段 | 用户确认了文档、要 Word 时，先转 Visio 再转 Word（组织 8.1）；只要可编辑的图的直接用出稿工具（走法表下一句） |
| ⑧⑨ 第 2 条 三条旧命令换成 to_visio.py | 甲 9 第一条命令；mermaid.md 第 4 节 | 完成标准写退出码 0、每张“通过” |
| ⑧⑨ 第 4 条 `exempt_prefixes` | config/common.json 保持 `[]` | 需求规格说明、设计方案没有截图和原型图；手册一律嵌 PNG，用不着前缀（执行者定） |
| ⑨ 第 1 条 旧脚本改用 mermaid-page.mjs | scripts/lib/mermaid.mjs | 浏览器照 fig/references/runtime.md，mermaid.md 第 3 节第 3 条 |
| ⑨ 第 2 条 mermaid.min.js、diagram.js、diagram.css 随本技能放 | assets/mermaid/diagram.js、diagram.css；mermaid.md 第 1 节 | spd/assets/ 里实际没有 mermaid.min.js（交接清单与 ref 不符，以 ref 为准）；mermaid.md 第 1 节写怎样装 12.3.0 再复制 |

### 04 转 Word

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑨ 第 1 条 成套手册放行代码块等，与 `unsupported` 为错误冲突 | config/manual.json 关掉行内代码（M02）、HTML（M06），只放行代码块；代码块转 Word 照出稿工具的代码块版式排（工作包 ⑬ 加的），不再报错，乙 12 不用再提 | `unsupported` 仍为 `error`，管别的排不了的写法；manual.json 的 `word` 一节照旧只写 `embed_mode` |
| ⑨ 第 2 条 转 Word 前先统一编号和检查 | 甲 9 第一段“转之前，第 5 步的命令……” | 原样收 |
| ⑨ 第 3 条 六级标题禁不禁 | shared.md 第 1 节“标题层级”；config/common.json、manual.json 的 `forbid_patterns`（V01） | 禁（执行者定） |
| ⑨ 第 4 条 旧命令换 to_word.py、`--export` | 甲 9、乙 12；assets/README-template.md“转 Word” | 原样收 |
| ⑨ 第 5 条 `exempt_prefixes` | 同 03 那一条 | 同上 |
| ⑨ 第 6 条 成套手册写不写修订记录和目录 | shared.md 第 1 节（三份都写）；manual.md 第 3 节开头；config/manual.json 的 `toc.refresh` 改为 true | 执行者定：与另两份一样，合稿、统一编号按标题重建目录 |
| ⑧⑨⑩ 第 1 条 交稿时告诉用户的两件事 | 甲 9 第四条，指向 out/SKILL.md“Markdown 转 Word” | 不重写 |
| ⑧⑨⑩ 第 2 条 本机没有 Word | 甲 9 第四条 | 原样收 |
| ⑧⑨⑩ 第 3 条 先转 Visio 全部通过再转 Word | 甲 9 第一段、第三条和完成标准 | 原样收 |

### 05 写作原则：行文和标题

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑧⑨⑩ 第 1 条 原有规定改成引用条目号 | 各 references；shared.md 第 2 节 | 只写本文档的取值和例外 |
| ⑧⑨⑩ 第 2 条 留给文档技能的 18 处 | shared.md 第 2 节的表 | 逐处见本文件第 4 节 |
| ⑧⑨⑩ 第 3 条 行文 2.6、4.2 只管写设计时 | design.md 第 2 节；srs.md 第 2 节最后一段（缺数值照行文 4.4） | 原样收 |
| ⑧⑨⑩ 第 4 条 配置该开哪些检查 | 同 02“⑤ 之后”一行 | 同上 |
| ⑧⑨⑩ 第 5 条 例子离开原项目也看得懂，项目词零命中 | 样例都换成会议室预约；tests/software-project-docs/run.py 第四部分跑 check_project_words.py | 零命中 |
| ⑨ 第 1 条 拿掉“密级” | shared.md 第 1 节 1.1 的标识信息 | 原样收 |
| ⑨ 第 2 条 缩写例子换成通行的 | srs.md 第 2 节第 5 条“HTTP、CRC” | 原样收 |
| ⑨ 第 3 条 工作台、建模数据库、数据管理、DDS 中间件 | design.md 第 2 节 | 照行文 2.5 的通用说法，本文档只另列浏览器端、接口服务、业务服务、独立进程 |
| ⑨ 第 4 条 图后说明以“图 X-Y 中，”开头 | shared.md 第 2 节“行文 10.4”一行和第 3 节样例；config/common.json 的 F06 | 前两份照原则固定这样开头；手册写明例外 |
| ⑨ 第 5 条 缺数值两处说法对齐 | srs.md 第 2 节最后一段 | 先问，用户也给不了才只写能力、章首说明 |
| ⑨ 第 6 条 设计要点与行文 7.4、标题 3.5 | design.md 第 6 节最后一段 | 任务书定第 5 条 |
| ⑨ 第 7 条 文档概述说明 UML 记法 | 同 M104 | 同上 |
| ⑨ 第 8 条 固定提示句 | manual.md 第 6 节 | 同 M32 |
| ⑨ 第 9 条 简称只写给出的位置 | shared.md 第 1 节；suite.md 第 3 节最后一条 | 同 M46 |
| ⑨ 第 10 条 两份各自写明列不列对应关系 | srs.md 第 1 节；suite.md 第 4 节；shared.md 第 2 节“行文 3.7”一行 | 同 M28 |
| ⑨ 第 11 条 映射表章名的例外 | suite.md 第 4 节最后一段 | 写明是标题 3.3 的例外和理由 |
| ⑨ 第 12 条 设计方案功能章章首一句 | design.md 第 5 节第 2 章第 2 条；shared.md 第 2 节“行文 7.5”一行 | 试写后改成说明本章各节与需求规格说明第 2 章同号对应，见第 9 节 |
| ⑨ 第 13 条 界面上的软件名称先与用户定 | manual.md 第 2 节“叫法”第 1 条；乙 1 | 原样收 |
| ⑩ 第 1 条 “如下图所示”改“如图 N 所示”，开 V06 | manual.md 第 4 节第 2 条；shared.md 第 2 节“行文 10.2”一行；config/manual.json 的 V06 | 照建议改；doc-output 的成套手册样稿跟着改 |
| ⑩ 第 2 条 截图后没有图后说明 | manual.md 第 4 节“图后说明”一条；config/manual.json 的 F06 段落模式 | 写成行文 10.4 的例外 |
| ⑩ 第 3 条 段落标签 | 同 M97 | 同上 |
| ⑩ 第 4 条 代码块例外 | 同 M98 | 同上 |
| ⑩ 第 5 条 “本系统”改照行文 6.1 | manual.md 第 4 节“称谓”一条；shared.md 第 1 节 1.1 | 照建议改 |
| ⑩ 第 6 条 章节互引带标题，加不加“见”“节” | shared.md 第 2 节“行文 12.2”一行；config/manual.json 的 `section_forms` | 三份写法相同 |
| ⑩ 第 7 条 图片行与图注之间空一行 | shared.md 第 2 节“行文 10.3”一行；config/manual.json 的 `caption_gap` | 原样收 |
| ⑩ 第 8 条 分稿模板与原则重复的删去 | organizer.md 第 4 节（先读写作原则两份，不再复述） | 原样收 |
| ⑩ 第 9 条 叫法对上放在该节开头 | manual.md 第 2 节“叫法”第 2 条、第 4 节第 1 条 | 原样收 |
| ⑩ 第 10 条 F12 的级别 | 同 02 ⑩ 第 4 条 | 同上 |

### 06 用例图和部署图

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑨ 第 1 条 功能组成改成组成图 | figures.md 第 2 节 | 同 01 ⑥ 第 5 条 |
| ⑨ 第 2 条 用例图、部署图用新种类，旧 Mermaid 写法不搬 | figures.md 第 2 节；mermaid.md 开头和第 2 节 | 旧图不重画，照样转 Visio |
| ⑨ 第 3 条 组件图、部署图的虚线各按各的 | 不重写，figures.md 开头指向画图技能的规定文件 | 画法归画图技能 |
| ⑨ 第 4 条 用例数上限是错误 | 不重写，figures.md 第 2 节指向 fig/references/uml.md | 同上 |
| ⑨ 第 5 条 旧部署图样例里的“工作台界面” | 技能里没有 | 零命中 |

### 07 写作原则：长文档怎样组织写作

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑧⑨⑩ 十处“由各文档的规定定” | organizer.md 第 1 节的表 | 逐处见本文件第 4 节 |
| ⑧⑨⑩ 其余第 1 条 原有组织做法改引条目号 | SKILL.md 各步；organizer.md | 原样收 |
| ⑧⑨⑩ 其余第 2 条 叫法统一 | 全部用组织者、任务书、分稿、成稿 | 技能里没有“主编”“提示词”“总稿”；“草稿”只在“自动保存草稿”这个产品行为里 |
| ⑧⑨⑩ 其余第 3 条 每一步写完成标准 | SKILL.md 每一步的“做完” | 原样收 |
| ⑧⑨⑩ 其余第 4 条 不写模型名 | 不写 | 照组织 5.6 |
| ⑧⑨⑩ 其余第 5 条 组织 8.1 的次序落到命令 | 甲 5、乙 7 | 原样收 |
| ⑧⑨⑩ 其余第 6 条 汇报特有的项 | organizer.md 第 7 节；甲 8、乙 11 | 规模数照 `--stats` 写字数、图数、表数和章、节、小节数（试写后改，见第 9 节）；另报需求条数、映射表行数 |
| ⑧⑨⑩ 其余第 7 条 对哪种依据都成立，手册补原型 | suite.md 第 1 节；manual.md 第 1 节；乙 1、乙 2；manual.md 第 5 节“备画面” | 见本文件第 3 节 |
| ⑨ 第 1 条 几人分写时写底稿 | organizer.md 第 2 节；甲 4、乙 5 | 原样收 |
| ⑨ 第 2 条 样例小节与组织 3.5 的关系 | 甲 3 第 5 条第一句；organizer.md 第 1 节第一行 | 写明是组织 3.5 提前到拟目录时 |
| ⑨ 第 3 条 材料清单；缺的什么时候问 | 甲 1 第 3、5 条；甲 3 第 6 条；suite.md 第 1 节 | 影响拟目录的先问，其余随目录交确认时问 |
| ⑨ 第 4 条 不分写时出稿从统一编号开始；Visio、Word 什么时候做 | 甲 5；甲 9 | 原样收 |
| ⑨ 第 5 条 正文的源头；样例和骨架放进哪一份分稿 | organizer.md 第 3、5 节；甲 3 第 5 条；丙 1 | 样例写在它所在章的分稿里，组织者预先写好各级标题（执行者定） |
| ⑨ 第 6 条 成套手册独立审阅 | 乙 9；review.md 第 3 节 | 原样收 |
| ⑩ 第 1 条 独立审阅 | 同上 | 同上 |
| ⑩ 第 2 条 材料用途与组织 2.1 对齐；写法参考可能过时 | 乙 1 第 5 条 | 原样收 |
| ⑩ 第 3 条 共用约定分成底稿和任务书 | organizer.md 第 2 节（手册另加三项）、第 4 节“手册另写进去” | 交回报告补上组织 5.4 |
| ⑩ 第 4 条 先复现再采信 | manual.md 第 7 节第 2 条 | 原样收 |

### 10 用户手册

| 条目 | 去处 | 说明 |
|---|---|---|
| ⑨ differences.md 里 F14 一行 | tests/doc-output/compare/differences.md“样稿上没有触发的有意差别”F14 一行 | 改成只有投标用缺省 |

### 11 上色

| 条目 | 去处 | 说明 |
|---|---|---|
| 第 1 条 画图那一步写明主题文件 | figures.md 第 2 节最后一条 | 只一句，指向 fig/references/look.md“颜色” |
| 第 2 条 每个定义目录一份相同的主题文件 | figures.md 第 2 节最后一条 | figures/uml/、figures/composition/ 各一份 |
| 第 3 条 靠“主题色”那一行核对 | 不重写 | 在 fig/SKILL.md 第 2 步的完成标准，figures.md 开头要求先读它 |
| 第 4 条 汇报取的主题色 | organizer.md 第 7 节 | 原样收 |
| 第 5 条 逐个调用生成脚本时跳过主题文件 | 用不着 | 本技能没有逐个调用生成脚本的脚本；figures.md 第 3 节单张给图名，整目录交给 gen-figure.mjs 时它自己跳过 |
| 第 6 条 写死“黑白”的说法 | figures.md 第 2 节最后一条 | 新图缺省黑白、指明颜色时上色 |
| ⑨ 旧 Mermaid 图不上色 | mermaid.md 第 5 节；organizer.md 第 7 节 | 原样收 |
| 第 8 条 截图不归主题 | 乙路没有上色的步骤 | 原样收 |

## 3 outline 里归文档技能的各项

| 条目 | 去处 | 说明 |
|---|---|---|
| 按什么单位分 | organizer.md 第 1 节“5.1”一行 | 前两份按章，第 2 章大时按功能域；手册按整节，5 到 6 人 |
| 框架里有什么 | srs.md 第 4 节；design.md 第 5 节；manual.md 第 3 节；organizer.md 第 1 节“3.1、3.2”一行 | 手册第 2 章跟着需求规格说明第 2 章的节号 |
| 底稿的骨架 | organizer.md 第 2 节 | 九项（试写后加“图的约定”，见第 9 节），手册另加三项 |
| 任务书里本文档特有的部分 | organizer.md 第 4 节 | 原样收 |
| 审阅清单 | review.md | 三份各一节 |
| 本文档才有的步骤 | 甲 3 第 5 条（样例）；甲 5（映射表）；乙 2、乙 3；manual.md 第 6 节 | 原样收 |
| 修改的源头 | organizer.md 第 5 节 | 三种，照主会话定的做法 |
| 以已实现系统为前提：手册 | manual.md 第 1 节；乙 1、乙 2；manual.md 第 5 节“备画面” | 依据是原型时怎样做 |
| 以已实现系统为前提：spd 不以实现为前提 | suite.md 第 1 节第一条；design.md 第 2 节第一句 | 原样收 |
| 做法不同第 2 项：手册也独立审阅 | 乙 9 | 原样收 |
| 做法不同第 3 项：软件项目文档分写时也写底稿 | organizer.md 第 2 节 | 原样收 |
| 做法不同第 4 项：不停下来确认 | 甲 3 完成标准 | 照组织 3.4 |
| 做法不同第 5 项：返工交原写作者 | 甲 7；乙 6 | 照组织 7.5 |

## 4 写作原则留给各文档的每一处

| 条目 | 去处 |
|---|---|
| 行文 2.1 写到哪一层 | shared.md 第 2 节“行文 2.1”一行；srs.md、design.md 第 2 节；manual.md 第 1 节 |
| 行文 3.7 对应关系列不列、列在哪里 | shared.md 第 2 节“行文 3.7”一行；suite.md 第 4 节 |
| 行文 4.1 还没有的功能 | shared.md 第 2 节“行文 4.1”一行；manual.md 第 6 节 |
| 行文 6.1 在哪一章给出简称、几级对象各用什么称谓 | shared.md 第 2 节“行文 6.1”一行、第 1 节 |
| 行文 6.6 写不写界面上的名称 | shared.md 第 2 节“行文 6.6”一行 |
| 行文 7.4 原因写在同一句还是逐条列 | shared.md 第 2 节“行文 7.4”一行；design.md 第 6 节 |
| 行文 7.5 导语写几句 | shared.md 第 2 节“行文 7.5”一行 |
| 行文 8.1 在哪一节交代读法 | shared.md 第 2 节“行文 8.1”一行 |
| 行文 9.1 放行哪些标记 | shared.md 第 2 节“行文 9.1”一行；manual.md 第 4 节 |
| 行文 9.2 并列项用不用项目符号 | shared.md 第 2 节“行文 9.2”一行 |
| 行文 10.2 引出句的句式 | shared.md 第 2 节“行文 10.2”一行 |
| 行文 10.3 图片放在哪里、图注前空不空行 | shared.md 第 2 节“行文 10.3”一行 |
| 行文 10.4 图后说明的开头（手册的例外） | shared.md 第 2 节“行文 10.4”一行；manual.md 第 4 节 |
| 行文 10.6 记号讲不讲、在哪里讲 | shared.md 第 2 节“行文 10.6”一行 |
| 行文 11.2 规定要有的对照表、章末收束 | shared.md 第 2 节“行文 11.2”一行 |
| 行文 11.4 哪些表不编号 | shared.md 第 2 节“行文 11.4”一行 |
| 行文 12.2 加不加“见”“节” | shared.md 第 2 节“行文 12.2”一行 |
| 标题 3.2 各类标题的字数 | shared.md 第 2 节“标题 3.2”一行 |
| 标题 3.5 固定的段落标签 | shared.md 第 2 节“标题 3.5”一行；design.md 第 6 节；manual.md 第 4 节 |
| 组织开头一段：步骤的先后、本文档才有的步骤 | organizer.md 第 1 节第 1 行 |
| 组织 3.1、3.2 框架里有什么、缺省框架 | organizer.md 第 1 节第 2 行 |
| 组织 4.1 底稿的骨架 | organizer.md 第 1 节第 3 行、第 2 节 |
| 组织 4.5 缺省词表，追加的词怎样交给检查 | organizer.md 第 1 节第 4 行；shared.md 第 4 节 |
| 组织 5.1 按什么单位分 | organizer.md 第 1 节第 5 行 |
| 组织 5.3 另外先读的、本文档特有的内容 | organizer.md 第 1 节第 6 行、第 4 节 |
| 组织 6.1 正文的源头 | organizer.md 第 1 节第 7 行、第 5 节 |
| 组织 7.1 分几份审 | organizer.md 第 1 节第 8 行；甲 7 |
| 组织 7.2 审阅清单 | organizer.md 第 1 节第 9 行；review.md |
| 组织 10.1 汇报里本文档特有的项 | organizer.md 第 1 节第 10 行、第 7 节 |

## 5 旧技能 spd 的步骤、规定和文件

### SKILL.md

| 条目 | 去处 | 说明 |
|---|---|---|
| description | SKILL.md 开头 | 加上用户手册和带 Mermaid 图的旧文档；只画图、只查格式、只转 Word 不再归本技能 |
| 文档类型表 | SKILL.md“三份文档” | 加用户手册一行；“图源前缀、类型键”换成配置、规定两列 |
| 走法表：写一份或全套 | 走法表“写需求规格说明”“写设计方案”“全套”三行，甲路 | 原样收 |
| 走法表：修订已有文档 | 丙路 | 原样收 |
| 走法表：只画图或只检查格式 | 走法表下一句，指向画图技能和出稿工具 | 任务书定第 1 条 |
| 走法表：生成 Word | 甲 9、乙 12 | 原样收 |
| 材料 | 甲 1；suite.md 第 1 节 | 缺的影响拟目录的先问（组织 2.5） |
| 产出目录 | figures.md 第 1 节 | 加 figures/；tools/ 改放导出的转 Word 工具；diagrams/assets/ 只给旧 Mermaid 页面 |
| 脚本一节（PLAYWRIGHT_CORE 等环境变量） | 甲 2 指向 fig/references/runtime.md | 新脚本多数情况下不用设环境变量 |
| refresh_toc.py | 目录由 out/ 的 renumber.py、assemble.py 重建（config 的 `toc.refresh`）；映射表由 scripts/mapping_table.py 生成 | 02 ⑨ 第 3 条 |
| renumber.py | out/scripts/renumber.py；甲 5 | 临时号段见 organizer.md 第 3 节 |
| render.mjs | 新图用 fig/ 的 render-figures.mjs（figures.md 第 3 节）；旧 Mermaid 图用 scripts/render-mermaid.mjs | 打印宽高、过宽过扁警告照旧 |
| check_docs.py（含 `--file`、`--forbid`、`--allow`、`--vocab`） | out/scripts/check.py 加 config/ 的配置；`--part` 代替 `--file`；项目配置代替 `--forbid`、`--allow`；`--vocab` 照旧 | shared.md 第 4 节；甲 5 |
| check-diagram-text.mjs | scripts/check-mermaid.mjs | 另查页面的写法（C46） |
| contact_sheet.py | 新图用 render-figures.mjs 的 `--sheet`（figures.md 第 3 节） | 旧 Mermaid 图不拼总览：修订时改的图少，逐张看（mermaid.md 第 3 节完成标准） |
| 第 1 步 确定范围 | 甲 1 | 加依据、材料用途、用户的规定、项目配置 |
| 第 2 步 准备 | 甲 2；旧 Mermaid 的三个文件见 mermaid.md 第 1 节 | 不再往文档目录复制出图脚本 |
| 第 3 步 拟目录、写样例、交确认 | 甲 3 | 加对应表、分工；“为什么先做样例”的理由压成甲 3 第 5 条开头；样例按目录估号、只自检，统一编号到甲 5（与旧技能相同） |
| 第 4 步 写正文与图 | 甲 4；分写见 organizer.md | 分写时分稿是源头，不再并进文档文件后改文档文件（07 ⑨ 第 5 条） |
| 第 5 步 生成与检查 | 甲 5；出图在甲 4 逐张做（figures.md 第 3 节）；旧 Mermaid 图在丙 4 | `--vocab` 的判断照行文 5.5 |
| 第 6 步 看图与通读、独立审阅 | 甲 6、甲 7；figures.md 第 5 节；review.md | 三次审阅查出多少处的数字不收，道理在组织 7.1 |
| 第 7 步 Visio | 甲 9 | 03 ⑧⑨ 第 1、2 条 |
| 第 8 步 交付 | 甲 8；organizer.md 第 7 节 | README 照 assets/README-template.md |
| 第 9 步 生成 Word | 甲 9 | 04 ⑨ 第 4 条 |
| 系列与依据第 1 条 成系列有先后 | suite.md 第 1 节 | 手册的依据加“界面” |
| 第 2 条 写到本阶段的层次 | suite.md 第 1 节；行文 2.1；srs.md、design.md 第 2 节 | 用户原话不搬，道理在行文 2.1 |
| 第 3 条 只引用在前的文档 | suite.md 第 3 节 | 同 M29 |
| 第 4 条 章节跟着依据走 | srs.md 第 4 节第 2 章；suite.md 第 2 节 | 原样收 |
| 第 5 条 每项要求都写成需求和设计，不标实现状态 | 行文 3.2、4.1；甲 4 完成标准 | 原样收 |
| 第 6 条 需求只写材料要求的；支撑功能在第 1 章 | srs.md 第 4 节 1.6 下第二条；design.md 第 4 节最后一条；行文 3.4 | “导出 Excel”的例子不搬 |
| 第 7 条 事实只来自材料 | 甲 1 第 5 条（组织 2.5）；行文 4.3、4.4；srs.md 第 4 节 1.5 | 原样收 |
| 第 8 条 （待填写） | shared.md 第 1 节 | 去掉“密级” |
| 格式第 1 条 一级标题、修订记录、目录 | shared.md 第 1 节 | 标题中间空一格，见 M87 |
| 格式第 2 条 标题层级 | shared.md 第 1 节 | 加“不用六级标题” |
| 格式第 3 条 简称 | shared.md 第 1 节；行文 6.1 | 缺省按对象性质取，不再缺省“本工具” |
| 格式第 4 条 不用加粗等标记 | 行文 9.1；shared.md 第 2 节“行文 9.1”一行 | 原样收 |
| 格式第 5 条 列表；同类内容写法一致 | 行文 9.2；shared.md 第 2 节“行文 9.2”“标题 3.5”两行 | 原样收 |
| 格式第 6 条 表 | shared.md 第 3 节；行文 11.4、11.5 | 原样收 |
| 格式第 7 条 图 | shared.md 第 3 节；行文 10.1～10.4 | 图后说明固定以“图 X-Y 中，”开头（05 ⑨ 第 4 条） |
| 格式第 8 条 编号 | shared.md 第 3 节 | 原样收 |
| 格式第 9 条 引用 | suite.md 第 3 节；行文 12.2、12.3 | 原样收 |
| 格式第 10 条 配图 | shared.md 第 3 节 | 用户原话不搬 |
| 格式第 11 条 术语 | suite.md 第 3 节；organizer.md 第 2 节第 3 项；行文 6.2、6.3 | 原样收 |
| 格式第 12 条 角色 | 同 M51 | 原样收 |
| 格式第 13 条 图与正文一致 | figures.md 第 5 节；行文 10.8 | 原样收 |
| 扩展：新增文档类型的四步 | 不收 | 用户手册已经纳入，文档类型改由 config/ 的配置表达 |
| 扩展：改了脚本跑测试 | tests/software-project-docs/run.py | 测试放在仓库的 tests/ 下 |
| 扩展：用户手册的已知要求三条 | manual.md 第 6 节；manual.md 第 2 节“叫法”；manual.md 第 1 节和 config/manual.json | 原样收 |

### references 和 assets

| 条目 | 去处 | 说明 |
|---|---|---|
| srs.md 定位 | srs.md 第 1 节 | 用户原话不搬 |
| srs.md 写到什么程度 | srs.md 第 2 节 | 缩写例子换成 HTTP、CRC；输出物例子换成 Excel、PDF |
| srs.md 改写对照 8 行 | srs.md 第 3 节 6 行 | 六类改法照留，例子换成会议室预约；原来几行属于那个项目的改法并进同类 |
| srs.md 骨架 | srs.md 第 4 节 | 去掉“密级”；角色图、功能组成图分别改成用例图、组成图；第 3 章名照依据 |
| srs.md 功能项小节写法 | srs.md 第 5 节 | 原样收 |
| srs.md 需求编号 | srs.md 第 6 节 | 加查编号的命令 |
| srs.md 样例 | srs.md 第 7 节 | 换成会议室预约，原样例的业务属于那个项目 |
| design.md 写什么 | design.md 第 1 节 | 原样收 |
| design.md 用通用说法 | design.md 第 2 节 | 去掉工作台、建模数据库、数据管理、DDS 中间件；与行文 2.2～2.6 重复的改成引用条目号，补上依据点名的技术照写；用户原话不搬 |
| design.md 改写对照 8 行 | design.md 第 3 节 6 行 | 例子换成会议室预约 |
| design.md 与需求规格说明的关系 | design.md 第 4 节；suite.md 第 4 节 | 映射表改由 mapping_table.py 生成 |
| design.md 骨架 | design.md 第 5 节 | 第 3 章名照需求规格说明改 |
| design.md 功能项小节写法 | design.md 第 6 节 | 加与行文 7.4、标题 3.5 的关系 |
| design.md 样例二、样例三 | design.md 第 7 节 | 换成会议室预约 |
| diagrams.md 方案（Mermaid 离线渲染） | 新图照画图技能；旧图见 mermaid.md | 任务书定第 10、11 条 |
| diagrams.md 样式 | assets/mermaid/diagram.js、diagram.css；mermaid.md 第 2 节第 2 条 | 只给旧 Mermaid 页面 |
| diagrams.md 图源 | figures.md 第 2 节（命名、图名不带图号）；mermaid.md 第 2 节（改页面） | 模板 diagram-template.html 不搬：新图不用 Mermaid |
| diagrams.md 选图 | figures.md 第 2 节 | 功能组成改成组成图；时序图参与者去掉“工作台” |
| diagrams.md 各类图的写法（Mermaid 语法） | 不搬 | 新图照画图技能的规定文件；旧图只改文字，不重画（任务书定第 10、11 条） |
| diagrams.md 尺寸 | 新图见 fig/references/uml.md（figures.md 第 2 节指向）；旧图由 render-mermaid.mjs 警告 | 原样收 |
| diagrams.md 看图 | figures.md 第 5 节；fig/SKILL.md 第 4 步 | 原样收 |
| diagrams.md 转成 Visio 和已知取舍 | 甲 9；mermaid.md 第 4 节；out/references/visio.md | 取舍写在出稿工具 |
| word.md 前提、命令 | 甲 9、乙 12 | 原样收 |
| word.md 依赖 | out/references/word.md 第 2 节；SKILL.md“记号”的 `<工具目录>` | 不重写 |
| word.md md 约定、图的嵌入、版式、校验 | out/ 的 to_word.py 和 config/word.json | 工作包 ④ 已收 |
| word.md 交付 | 甲 9 第四条 | 指向 out/SKILL.md |
| word.md 改动后重新生成 | 甲 9 第三条；README 模板“转 Word” | 原样收 |
| assets/README-template.md | assets/README-template.md | 加用户手册、旧 Mermaid 图一节；命令换成新的 |
| assets/diagram-template.html | 不搬 | 新图不用 Mermaid |
| assets/diagram.js、diagram.css | assets/mermaid/ | 原样搬 |
| assets/examples/*.html | 不搬 | Mermaid 语法的样例；新图样例在画图技能 |
| scripts/doc_types.py | config/common.json、srs.json、design.json、manual.json | 工作包 ② 已收 |
| scripts/diagram-page.mjs | 不搬 | 用 out/ 的 mermaid-page.mjs |
| scripts/visio/、scripts/word/ | out/ 的 to_visio.py、to_word.py | 工作包 ③④ 已收 |

## 6 um 的步骤和共用约定（手册一路）

| 条目 | 去处 | 说明 |
|---|---|---|
| 开头：主编的职责 | 组织者，照组织写作和乙路 | 叫法照 07 其余第 2 条 |
| 规则一：只写真实存在的功能 | manual.md 第 1 节第 1 条 | 同 M33 |
| 规则二：缺口由用户定 | manual.md 第 6 节 | 成套手册缺省写固定提示，用户另定的照用户 |
| 第 1 步 分清依据的分量 | 乙 1 | 基准就是需求规格说明第 2 章；材料用途照组织 2.1 |
| 第 2 步 逐条对照软件 | 乙 3；manual.md 第 2 节 | 证据可以是操作路径和画面；依据是原型时对照原型 |
| 第 3 步 拟提纲、定框架 | 乙 4；manual.md 第 3 节 | 小节编号跟需求规格说明第 2 章 |
| 第 3 步 缺口的三种处理 | manual.md 第 6 节 | 成套手册缺省“保留同名节、写固定提示”（AGENTS.md 已定）；“写一段文字”不再是选项 |
| 第 3 步 “其实已经实现” | manual.md 第 6 节最后一条 | 原样收 |
| 第 4 步 备环境 | 乙 2；manual.md 第 5 节“备环境” | 依据是原型时见“备画面” |
| 第 4 步 演示数据、开发痕迹 | manual.md 第 5 节“画面干净” | 只引画图技能 prototype.md 第 2 节第 3 条；名称和操作以界面原文为准 |
| 第 4 步 截图工具 | 乙 2 | 改用 fig/scripts/shot.mjs |
| 第 4 步 共用约定 | organizer.md 第 2 节（底稿）、第 4 节（任务书） | 07 ⑩ 第 3 条 |
| 第 5 步 按整节分、5 到 6 个 | organizer.md 第 1 节“5.1”一行；乙 5 | 原样收 |
| 第 5 步 自起实例、自造数据、逐张看图 | manual.md 第 5 节“备环境”第 3 条、“看图” | 原样收 |
| 第 5 步 代码生成的章节在仓库副本里真实构建 | manual.md 第 4 节“代码块”（内容取自真实输出）；organizer.md 第 4 节“约束” | “导出副本再构建”是那个项目的做法，由组织者按项目写进任务书 |
| 第 5 步 模型与推理强度 | 不写 | 照组织 5.6 |
| 第 6 步 审稿 | 乙 6；manual.md 第 7 节 | 原样收 |
| 第 7 步 写缺口文字段 | 不收 | 成套手册的缺口只写固定提示句（任务书定第 7 条） |
| 第 8 步 合并与检查 | 乙 7 | assemble.mjs 换成 out/ 的 assemble.py |
| 第 9 步 收尾 | 乙 10 | 原样收 |
| 第 9 步 汇报 | 乙 11；organizer.md 第 7 节 | 原样收 |
| scripts/assemble.mjs | out/scripts/assemble.py | 工作包 ② 已收 |
| scripts/shot.mjs | fig/scripts/shot.mjs | 工作包 ① 已收 |
| 约定：背景、依据的分量 | organizer.md 第 2 节第 1 项 | 写法参考可能过时，见乙 1 |
| 约定：只写真实存在的功能、缺口清单 | manual.md 第 1 节；organizer.md 第 4 节“手册另写进去”第 3 条 | 分给自己的节里缺口写固定提示 |
| 约定：叫法对上 | manual.md 第 2 节“叫法” | 原样收 |
| 约定：提纲与分工、边界 | organizer.md 第 2 节第 5 项；组织 5.1 | 原样收 |
| 约定：文件（分稿、图片文件名） | organizer.md 第 3 节；manual.md 第 4 节 | 分稿在 `parts/用户手册/` 下 |
| 约定：标题 | shared.md 第 1 节 | 原样收 |
| 约定：每节的写法 | manual.md 第 4 节 | 原样收 |
| 约定：图片与图题、图号写 N | manual.md 第 4 节；organizer.md 第 3 节 | 改成临时号段和“如图 3 所示”，见 01 ⑩ 第 2 条 |
| 约定：章节互引 | shared.md 第 2 节“行文 12.2”一行 | 带上标题 |
| 约定：文字各条 | 动词见 manual.md 第 4 节；其余在行文 1.2、6.1、6.2、6.6、7.1、8.3、9.3 | 05 ⑩ 第 8 条 |
| 约定：截图的数量、标注 | manual.md 第 5 节 | 原样收 |
| 约定：视口、裁剪、时机 | fig/references/screenshot.md“截图怎样截” | 不重写 |
| 约定：演示数据、复查、脚本位置、改接口返回值 | manual.md 第 5 节 | 原样收 |
| 约定：运行系统 | manual.md 第 5 节“备环境”；organizer.md 第 4 节 | 原样收 |
| 约定：禁止事项 | organizer.md 第 4 节“约束” | 原样收 |
| 约定：交回的报告 | organizer.md 第 4 节“手册另写进去”最后一条 | 加组织 5.4 |

## 7 审计后的修订清单

主会话照审计报告定的修订清单，各条改在哪里。

| 条目 | 去处 | 说明 |
|---|---|---|
| A 一级标题空一格 | shared.md 第 1 节；manual.md 第 3 节开头；样稿三份的标题 | 样稿标识信息里的“文档名称”改写成文档自己的名称 |
| 1 只写一份、只改一份 | SKILL.md 甲 1、甲 5、甲 9、乙 1、丙 1、丙 2、丙 4、丙 6；suite.md 第 3、5 节；design.md 第 4 节、organizer.md 第 4 节、review.md 开头各一句 | 直接依据需求材料写设计方案、手册的办法集中在 suite.md 第 5 节；去掉禁用词的项目配置在 run.py 里试过 |
| 2 一个人先写样例时重号 | SKILL.md 甲 3 第 5 条、甲 4；shared.md 第 3 节 | 甲 3 只自检（`--part --skip F12`），到甲 5 才统一编号；run.py 第四部分是回归 |
| 3 需求条目漏填、写错前缀 | scripts/mapping_table.py；srs.md 第 6 节；suite.md 第 4 节 | 按表头“需求编号”认需求条目表，每一行的第一格都要是完整编号，带行号报 |
| 4 给了 `--design` 时反查 | scripts/mapping_table.py；suite.md 第 4 节；srs.md 第 6 节 | 需求一侧照查照报；每条编号都要落进映射表的某一行；章自己有需求又有下级节时章也出一行 |
| 5 固定提示所在的节只有这一句 | scripts/manual_checks.py（SP01）；config/manual.json 的 `extensions` 和 SP01；manual.md 第 6 节 | 提示句取 F12 的 `exempt_lines`；tests/doc-output/word/run_word.py 两处建配置时载入扩展 |
| 6 手册截图的数量 | manual.md 第 3 节第 2 章、第 5 节“数量”；shared.md 第 3 节末句；config/manual.json F12 的 `_依据` | 没有下级节的编号节才要求配图，与 `skip_with_children: all` 一致；`exempt_titles` 按整个标题匹配，列的是骨架里不配图的节的完整标题 |
| 7 手册不写另两份的表号、需求编号 | config/manual.json 的 `words.forbid_patterns` | 按表名写的照样通过；run.py 有三反一正 |
| 8 禁用词补“已实现” | config/srs.json、design.json | “待定”不加，留给审阅 |
| 9 图的数量上限不抄 | figures.md 第 2 节；design.md 第 5 节 1.6 | 指向画图技能 uml.md“一张图画多少”和各图的规定文件 |
| 10 检查放过的写法 | config/common.json 的 F05、F06、M03；config/manual.json 的 F02、F05、M03 | 引出句的句式、图后说明带空格、下划线加粗、替代文字一字不差；run.py 各有反例；配置快照 tests/doc-output/fixtures/configs/ 两份跟着改 |
| 11 手册与原型的界限 | manual.md 第 1 节、第 2 节“叫法”、第 5 节“画面干净”；样稿原型、手册分稿、manual.md 样例 | 只引清理画面那一条；名称和操作以界面原文为准，原型要改先经用户认可；样稿照乙 8 逐句对过 |
| 12 设计方案的通用说法 | design.md 第 2 节；review.md 第 2 节第 1 条；srs.md 第 2 节 | 与行文 2.2～2.6 重复的改成引用，补上依据点名的技术照写 |
| 13 汇报的规模数 | organizer.md 第 7 节 | 照 `--stats` 写字数、图数、表数和章、节、小节数（试写后改，见第 9 节） |
| 14 两次统一编号的理由 | suite.md 第 4 节 | 统一编号只改图号、表号和目录，章节号由写作者对齐 |
| 15 需求材料的编号不能照搬 | srs.md 第 4 节第 2 章；suite.md 第 2 节；manual.md 第 6 节 | 缺省按次序连续编号、原号记进对应表；保留原号或某节先不留时，项目配置关掉 L04，run.py 试过 |

## 8 汇总

- 第 1 节 32 行，第 2 节 97 行，第 3 节 13 行，第 4 节 29 行，第 5 节 82 行，第 6 节 39 行，共 292 行，每行都有去处或不收的理由；第 7 节是审计后的 16 条修订。
- 没收的：spd 的 Mermaid 语法写法、diagram-template.html、examples/*.html、diagram-page.mjs、contact_sheet.py 对旧图的用法、扩展一节的四步，um 的写缺口文字段；理由见各行。
- 交接清单与 ref 不符一处：03 ⑨ 第 2 条说 spd/assets/ 里有 mermaid.min.js，实际没有。

## 9 试写之后的修订

照 `trial/试写记录.md` 改的各项，条目号是主会话的修订清单（第一部分 34 条、第二部分 6 条）。记录和条目逐一的对应见 `trial/试写记录.md` 末尾的“处理结果”。

### 第一部分：本技能

| 条目 | 内容 | 去处 | 说明 |
|---|---|---|---|
| 1 | 图的大小：F08 打开 | config/common.json、manual.json 的 F08（预警，参数用缺省）；figures.md 第 5 节第一段、manual.md 第 5 节“看图”各用半句指向画图技能 uml.md“一张图画多少”、screenshot.md“截图怎样截” | 配置快照 `tests/doc-output/fixtures/configs/` 两份跟着加 F08 |
| 2 | 1.7 界面上没有的功能，界面入口写“—” | manual.md 第 3 节 1.7 一行、第 6 节第 3 条；scripts/manual_checks.py 的 SP02；config/manual.json 的 SP02 | 另加 SP02 两头查（执行者定）：写了固定提示的节界面入口是“—”，界面入口是“—”的节写了固定提示 |
| 3 | R03 打开，`mode` 取 `quoted` | config/common.json、manual.json 的 R03（错误）；shared.md 第 2 节“行文 12.2”一行 | 级别定为错误（执行者定，与单独的手册相同）；配置快照跟着加 R03 |
| 4 | 用例名与功能项名 | figures.md 第 2 节“用例的名称”一条 | 系统上下文图、功能域总图里的用例用功能域、功能项定下的名称 |
| 5 | 四张用例图各画什么 | srs.md 第 4 节第 1 章表后第 3 条 | 原样收 |
| 6 | 一件事只在一处讲 | srs.md 第 4 节 1.2、1.8 两行和第 2 章第 1 条；shared.md 第 2 节“行文 7.5”一行 | 原样收 |
| 7 | 第 3 章缺省不设编号的节 | srs.md 第 4 节“第 3 章”；design.md 第 5 节“第 3 章”；suite.md 第 2 节第 4 条 | 原样收 |
| 8 | 设计方案开写前改样例和底稿 | SKILL.md 甲路开头、甲 4 第 1 条和完成标准 | 甲路开头只一句，指到甲 4 |
| 9 | 样例所在分稿的修订交给它的写作者 | organizer.md 第 5 节第 1 条 | 原样收 |
| 10 | 全套时手册什么时候开始 | SKILL.md 走法表下面一段；suite.md 第 1 节第 2 条 | 原样收 |
| 11 | 对照界面到需求条目一级 | manual.md 第 2 节第 2 条；SKILL.md 乙 3 和完成标准 | 原样收 |
| 12 | 1.4、1.5 与界面对不上时 | manual.md 第 3 节表后一段 | 原样收 |
| 13 | “画面干净”改指画图技能 prototype.md 2.1；需求规格说明里没有的功能按钮照原样留着 | manual.md 第 5 节“画面干净”“名称和操作以界面原文为准” | 不引 2.2 |
| 14 | 设计方案第 2 章章首一句 | design.md 第 5 节第 2 章第 2 条；shared.md 第 2 节“行文 7.5”一行 | 原样收 |
| 15 | README 写一次；占位怎样换 | SKILL.md 甲 8、乙 11；assets/README-template.md 开头的填写说明、“转 Word”一节 | 甲 9“README 补上转 Word 一节”照旧 |
| 16 | “本章不另设数值指标”管到哪 | srs.md 第 2 节最后一段；review.md 第 1 节第 6 条 | 原样收 |
| 17 | 第 1 章导语不出现软件名称 | shared.md 第 1 节第 6 条 | 原样收 |
| 18 | 部署图不编节点；两可的做法画不出时 | figures.md 第 4 节第 3、4 条 | 原样收 |
| 19 | 行文 10.6 一行 | shared.md 第 2 节“行文 10.6”一行；srs.md 第 4 节 1.3 一行；design.md 第 5 节 1.2 一行 | 原样收 |
| 20 | 底稿的骨架加“图的约定” | organizer.md 第 2 节第 8 项 | 后面各项顺延，手册另加的三项改成第 10～12 项 |
| 21 | 例子的表名；第 3 章不设节时五级标题直接接在章标题下 | shared.md 第 3 节例子；shared.md 第 1 节“标题层级”一条 | 原样收 |
| 22 | 节名“用户与角色”照用，正文写“使用者” | srs.md 第 4 节第 1 章表后第 1 条 | 原样收 |
| 23 | 审阅清单第 2、5 条 | review.md 第 1 节第 2、5 条 | 原样收 |
| 24 | UML 规范写版本；需求编号的前缀不进缩略语表 | srs.md 第 4 节 1.3、1.5 两行 | 原样收 |
| 25 | 组织者的截图脚本放哪里；乙 4 样例自检 | manual.md 第 5 节“截图脚本”；SKILL.md 乙 2、乙 4 第 4 条（命令） | `run.py` 第二部分照抄跑乙 4 的命令 |
| 26 | 功能域的组件图；接口服务交代一次 | design.md 第 5 节第 2 章第 3 条 | 原样收 |
| 27 | 设计要点的原因引用需求规格说明；行文 7.3 一行 | design.md 第 6 节第 3 条；shared.md 第 2 节“行文 7.3”一行和表前一句 | 7.3 不是“由各文档的规定定”的条目，表前一句写明也列在这里 |
| 28 | 1.6“按主题拆”指对地方 | design.md 第 5 节 1.6 一行 | 改指画图技能 class.md“画什么” |
| 29 | 几张截图的步骤编号、段落次序、两段操作 | manual.md 第 4 节第二段下的三条，“段落标签”一条跟着改 | 原样收 |
| 30 | 1.3 只讲用到的标注 | manual.md 第 3 节 1.3 一行；shared.md 第 2 节“行文 10.6”一行 | 原样收 |
| 31 | 1.7 表头“本文档章节” | manual.md 第 3 节 1.7 一行 | 原样收 |
| 32 | 共用功能的参与者写“使用者” | figures.md 第 2 节“时序图的参与者”一条 | 原样收 |
| 33 | 汇报的规模数照 `--stats` | organizer.md 第 7 节“规模” | 本表第 7 节条目 13、第 2 节 07“其余第 6 条”两行跟着改 |
| 34 | 测试账号换掉，演示人名可以留 | manual.md 第 5 节“画面干净” | 与画图技能 prototype.md 2.1 第 2 条一致 |

### 第二部分：测试

| 条目 | 去处 | 说明 |
|---|---|---|
| 1 小样留什么、删什么 | `trial/`：留任务、依据、app、试写记录，工作/ 的源头，文档/ 的三份成稿、figures/、images/、三份 .docx、README.md | 删了 文档/diagrams、vsdx、tools 和 工作/uml，删之前照技能的命令重新生成过一遍 |
| 2 小样合乎改过的技能 | `trial/工作/` 的分稿、底稿、缺口表、截图脚本和清单；`trial/文档/` 的定义、截图和重新生成的成稿 | 逐条见 `trial/试写记录.md`“处理结果”；大纲、任务书、修订说明、待报是当时的记录，不改 |
| 3 run.py 的“试写小样” | `run.py` 第五部分：`trial_walk`、`trial_app` | 约十秒；`--only-trial`、`--skip-trial` |
| 4 正反例 | `run.py` 第三部分 `config_examples`：F08、R03、SP02 | “部分”的样子在 `trial/工作/缺口表.md` 2.2.1 一行；app 的冒烟测试在第五部分 `trial_app` |
| 5 处理结果 | `trial/试写记录.md` 末尾 | 23 条逐条逐点 |
| 6 去处 | 本节 | — |

会议室预约的样稿（`sample/`）照现在的规定对齐，仍当写法的示范，跟着改的：

- 需求规格说明：1.2 只用一句列主要能力，系统上下文图画功能域一级的用例（预约管理、会议室维护）；1.3 写“除功能组成图外”；1.6 的角色图画各角色和它主要使用的功能域，表名改成“角色与职责”，不与图名相同；1.7 的部署图去掉编出来的“消息平台服务器”，图后说明用一句交代；第 2 章章首改成一句，指到 1.8、1.3；功能域总图的用例改用功能项的名称（预约登记、会议签到），图后说明跟着改。
- 设计方案：1.2 加一句组件图、部署图里线的意思；1.7 交代第 2 章的图省去接口服务；第 2 章章首改成一句。
- 用户手册：1.3 去掉箭头那半句；1.4 列出用到的术语；1.7 的表头改成“本文档章节”，会议签到的界面入口由“无”改成“—”（SP02）。
- 截图脚本给主界面一张用宽 1100 的视口（F08）；两张部署图的定义改用 `executionEnvironment`。

`run.py` 里跟着改的断言：“保留原号”的反例把引用 2.1.2 节的地方一起改成原号。

### 审计之后

| 条目 | 去处 | 说明 |
|---|---|---|
| 必须改 4 宽表格截图的 F08 | manual.md 第 5 节“看图”、第 7 节第 2 条；SKILL.md 乙 6、乙 7 的完成标准；config/manual.json F08 的 `_依据` | 引画图技能 screenshot.md“截图怎样截”的例外：宽表格的列表在不折行的最窄宽度仍超宽的，这一种预警可以留，理由记进截图清单，组织者审分稿时复核；按版心宽折算后高过一页的仍要裁或拆 |
| 应该改 2 SP02 认“见”的写法 | scripts/manual_checks.py 的 `SECTION_CELL` 和开头的说明 | “章节”一格写裸号或正文的章节引用写法（前面可以加“见”，“第 N 章”也认）都能找到那一节；`run.py` 第三部分加一反一正 |
| 待确认 会议室预约样稿对齐 | 见上一段 | 主会话定：样稿照现在的规定对齐，不留旧写法当示范 |
