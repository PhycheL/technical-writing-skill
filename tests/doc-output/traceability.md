# 清点项的去处

第一阶段清点（work/script-inventory/assemble-renumber-check.md）里每一项的去处。
“⑧”指投标技术方案的工作包，“⑨”指软件项目文档的工作包，“⑩”指单独用户手册的工作包，“①”指画图的工作包，“⑤”指写作原则的工作包。
检查编号的含义见 skills/doc-output/references/checks.md，字段见同目录的 config.md。
留给别的工作包的事，另记在 work/handover/02-doc-output.md。

## C01～C59：检查项

| 清点编号 | 去处 |
|---|---|
| C01 | F01 |
| C02 | F02 |
| C03 | F03（图）、T02（表） |
| C04 | F04 |
| C05 | F05 |
| C06 | F06 |
| C07 | T01 |
| C08 | T03 |
| C09 | N01 |
| C10 | N02；另加 N03 |
| C11 | N05；另加 N06 |
| C12 | M01；另加 M13 |
| C13 | M02 |
| C14 | M03、M04 |
| C15 | M05 |
| C16 | M06（标签）、M07（注释） |
| C17 | V01 |
| C18 | F12 |
| C19 | F13 |
| C20 | R01；另加 R02；试写后（工作包 ⑭）另加 R03，核对引用后面接的标题，缺省不开 |
| C21 | I01 |
| C22 | I02，只留全文的字数（不含图片行、表格分隔行）、图数、表数，配了 `page_estimate` 时估页数（B63、D23）。舍弃：按功能小节列的字数、图数、分段标题（D22），全文统计里的界面图数（D23）；分系统检查的 `--func-*` 不在对照范围，见 compare/differences.md“不在对照范围”。试写后（工作包 ⑭）：表数分开报带表注的、不带表注的，另报章、节、小节各几个 |
| C23 | L01～L04 |
| C24 | M08 |
| C25 | M09 |
| C26 | M10 |
| C27 | V06 |
| C28 | ⑧（条款报幕），经 extensions 接入 |
| C29 | V02 |
| C30 | V03 |
| C31 | V04（英文咨询黑话）、V05（节尾预告） |
| C32 | ⑧（进度章检查） |
| C33 | ⑧（可行性分析里的性能算术） |
| C34 | V01 的 `words.forbid_patterns` |
| C35 | V07 |
| C36 | `words.allow`，不单设检查 |
| C37 | F08 |
| C38 | 图定义能解析 → F10；图定义文字查禁用词 → F11；需求章不用时序图 → ⑧；构造型不写中文 → ① |
| C39 | F09（图题）、T06（表题） |
| C40 | T05 |
| C41 | T04 |
| C42 | V08 |
| C43 | N04 |
| C44 | M11 |
| C45 | F07 |
| C46 | ⑨（Mermaid 图源的写法） |
| C47 | N08 |
| C48 | V09（产品名）、V10（实现标识） |
| C49 | ⑨（需求编号） |
| C50 | ⑨（需求与设计映射） |
| C51 | ⑨（映射表章的有无） |
| C52 | ⑧（照抄技术要求逐字核对） |
| C53 | ⑧（对照层次框图） |
| C54 | ⑧（功能小节的通用分段标题）；功能小节的配图下限归 F12 |
| C55 | ⑧（原型图名以“（原型）”结尾） |
| C56 | 三个命令各自的参数校验，退出码 2 |
| C57 | N07 |
| C58 | M12 |
| C59 | I03 |

refresh_toc.py 和 check_schedule.py 生成“需求与设计映射表”、进度表的部分，分别归 ⑨、⑧。

## P01～P49：配置参数

| 清点编号 | 字段或做法 |
|---|---|
| P01 | `numbering.style`、`numbering.placeholder` |
| P02 | `numbering.kinds` |
| P03 | 不设字段：图注、表注里一律一个空格；认的时候放宽（skills/doc-output/references/recognition.md 图注和表注） |
| P04 | `numbering.ref_space` |
| P05 | `figures.caption_gap` |
| P06 | `checks.T01.params.blank_line` |
| P07 | `structure.front_sections` 和按位置的前置部分 |
| P08 | `checks.F05` 的参数 |
| P09 | `checks.F06` 的参数和级别 |
| P10 | `checks.T03`、`checks.T04` |
| P11 | `checks.V06` |
| P12 | `assemble.image_base`、`checks.F07.params.dir`、`--image-base` |
| P13 | `checks.F07.params.name_pattern`、`assemble.asset_prefix` |
| P14 | `figures.source.exempt_prefixes`、`assemble.keep_first_prefixes` |
| P15 | `figures.source`、`figures.definition`、`assemble.asset_siblings` |
| P16 | ⑧（C55），不设共用字段 |
| P17 | `checks.F08.params` |
| P18 | `checks.F12.params` |
| P19 | `words.forbid` |
| P20 | `scopes.*.words` |
| P21 | 项目配置：普通列表换掉，`{"add": ...}` 追加；`--forbid` 一律追加 |
| P22 | `words.forbid_patterns`、`--forbid-regex` |
| P23 | `words.allow`、`--allow` |
| P24 | `words.allow`（V09、V10 的放行）；I01 列出英文词 |
| P25 | `words.products`、`checks.V09`、`checks.V10.params` |
| P26 | `words.order_pairs`、`checks.V07.params.distance` |
| P27 | `checks.M03.params`、`checks.M04`、`scopes` 里性能节的放行 |
| P28 | `checks.M01.params` |
| P29 | `checks.M02` |
| P30 | `checks.M06`、`checks.M07` |
| P31 | `checks.M05.params.ranges` |
| P32 | `checks.M09.params.forbid` |
| P33 | `checks.M10.params` |
| P34 | `checks.M08` |
| P35 | `checks.V08.params.max_chars` |
| P36 | `checks.F09`、`checks.T06` 的 `max_chars` |
| P37 | `checks.M12` |
| P38 | `checks.V03.params.words` |
| P39 | `checks.V02.params.patterns` |
| P40 | `checks.V01.params.include_headings`，以及 M02、M03 的 `include_headings` |
| P41 | `structure.chapter_level` |
| P42 | `structure.start_chapter` |
| P43 | `references.section_forms` |
| P44 | `references.standard_codes`、`clause_words`、`sibling_docs`、`external_docs` |
| P45 | `structure.verbatim_sections`；清单每项的 `verbatim_sections` |
| P46 | `structure.front_sections` |
| P47 | `toc.*` |
| P48 | `checks.F13` |
| P49 | `checks.*.level`、`--strict` |

Q01～Q11：Q01 → `scopes`；Q03 → bid.json 的 `scopes.perf`；Q08 的配图下限 → `checks.F12`，通用分段标题 → ⑧；Q11 → `references.sibling_docs`；Q09 的编号前缀 → I01 的 `skip_prefixes`，编号检查归 ⑨；Q02、Q04～Q07 → ⑧；Q10 → ⑨。

## H01～H48：投标三个脚本里写死的内容

| 清点编号 | 去处 |
|---|---|
| H01 | 去掉：分稿作用域取代“× 1000”临时号（skills/doc-output/references/recognition.md 合稿时的引用） |
| H02 | `assemble.keep_first_prefixes`，bid.json 写 `["ui-"]` |
| H03 | `assemble.asset_siblings` |
| H04 | `assemble.assets_dir` |
| H05 | `structure.chapter_level`、`structure.start_chapter`、`toc.depth` |
| H06 | `toc.title`、`toc.level` |
| H07 | bid.json 的 `structure.verbatim_sections` |
| H08 | `assemble.asset_prefix` |
| H09 | 去掉：三个命令共用一个库，不再按文件名互相调用 |
| H10 | `references.standard_codes`；缺省只留国家和国际代号，GJB、SJ、HB、YD/T 由项目配置追加 |
| H11 | `references.clause_words`；“技术要求”“招标文件”写在 bid.json |
| H12 | `structure.front_sections` |
| H13 | `toc.title` |
| H14 | 改规则：第一章之前是前置部分，不编号；文件里没有编号标题时用 `start_chapter`（skills/doc-output/references/recognition.md 前置部分） |
| H15 | `numbering.style` |
| H16 | `structure.start_chapter` |
| H17 | bid.json 的 `structure.verbatim_sections` |
| H18 | `toc.depth` |
| H19 | bid.json 的 `words.forbid`；删掉的词见下面“词表”一节 |
| H20 | bid.json 的 `scopes.requirements.words` |
| H21 | bid.json 的 `scopes.schedule.words` |
| H22～H24 | ⑧（C32）；其中 H23（进度章的“里程碑”和 M1～M9）后来照用户的决定不再查，见 `tests/bid-technical-proposal/coverage.md` 第 12 节 |
| H25 | bid.json 的 `checks.V02.params.patterns`，去掉“外部契约适配层” |
| H26 | ⑧（C28） |
| H27 | ⑧（C33） |
| H28 | bid.json 的 `checks.V04.params.patterns`，在 `scopes.requirements` 里开 |
| H29 | bid.json 的 `checks.V05.params.patterns`，全书开 |
| H30 | bid.json 的 `checks.V03.params.words`，技能名换成现在的六个名字（含 doc-writing-principles），去掉 disclosure_draft |
| H31 | bid.json 的 `checks.M09.params.forbid` |
| H32 | bid.json 的 `checks.M03.params` 和 `scopes.perf` |
| H33 | bid.json 的 `checks.T05.params.words` |
| H34 | bid.json 的 `figures.definition.text_keys`；补上了层次框图、组成图、甘特图定义里放文字的键（atoms、sources、support、side、root、modules、children、gantt_label、node_label、project_name），键下面是字符串或字符串数组都查 |
| H35 | ⑧（C33） |
| H36 | bid.json 的 `scopes.perf.match` |
| H37 | ⑧（C32） |
| H38 | `toc.title`（目录正文跳过） |
| H39 | ⑧（C38 的需求章一项） |
| H40 | ①（C38 的构造型一项） |
| H41 | `structure.front_sections` |
| H42 | `scopes`；bid.json 设 requirements、schedule、perf 三个；旧的 overall、subsystem 没有专门规则，不再设 |
| H43 | bid.json 的 `structure.verbatim_sections` |
| H44 | `figures.source.exempt_prefixes` |
| H45 | ⑧（C32）；`--allow-milestones` 后来连同 H23 一起去掉，见 `tests/bid-technical-proposal/coverage.md` 第 12 节 |
| H46 | `checks.F08.params` |
| H47 | `checks.V08.params.max_chars` |
| H48 | `checks.F09`、`checks.T06` 的 `max_chars` |

## W01～W35：词表（清点第 10 节）

| 清点编号 | 处理 |
|---|---|
| W01 | 需求规格说明、设计方案的 `words.products` 留 29 个：vue、typescript、javascript、vite、node.js、nodejs、express、sqlite、socket.io、websocket、swagger、openapi、cmake、makefile、clang、tailwind、axios、playwright、mermaid、jwt、bcrypt、pnpm、npm、eslint、prettier、uuid、sha-256、gcc、glibc。去掉 19 个：sequelize、log4js、ziim、libuv、libpcap、npcap、shadcn、reka、pinia、nunjucks、ajv、jszip、archiver、multer、vitest、ed25519、pkg、mingw、lsof |
| W02 | V10 的 `file_exts` 去掉 njk；vue 拿不准，暂留 |
| W03、W04 | 从 bid.json 去掉 |
| W05 | 从 V02 的正则去掉 |
| W06、W07、W11、W12、W14、W15 | 在画图的脚本里，不在这三个命令里，归 ① |
| W08 | 不进缺省的 `standard_codes` |
| W09、W10 | 在进度章检查里，归 ⑧；按任务书，GJB 改由项目配置给出 |
| W13 | 从 `words.allow` 去掉 QoS |
| W16 | 从 bid.json 去掉 19 个 |
| W17 | 大对象引用、事件引用、空间网格、四叉树、强连通分量去掉（placement.md 4.16）；环形缓冲、环形缓存、异步队列、防抖、深拷贝、乐观锁暂留（拿不准） |
| W18 | 收敛、契约暂留在需求范围，收敛另留在进度范围（拿不准）；“门禁”换成“质量门禁”留在需求范围：“门禁设备”这类是安防、园区项目的正式说法，整词禁用会误报，只禁开发用语“质量门禁”（工作包 ⑭，投标试写 2，改在投标的配置里）；双模、内生照 placement.md 4.16 留 |
| W19 | 需求编号的检查归 ⑨；I01 照旧跳过 XQ 开头的词（拿不准） |
| W20、W21 | 版式取值归转 Word；版面的宽和高写在 bid.json 的 F08；量页数不进技能，bid.json 不配 I02 的 `page_estimate`，任务要估页数时写进项目配置 |
| W22～W35 | 通用，照留在用到它的文档配置里。W25 是实现状态词（暂不支持、尚未实现、后续版本、正在开发），成套手册给未实现功能写的固定提示句可能用到它们，和禁用词冲突，记在交接清单里给 ⑨。“如下图所示”和写作原则的冲突出自 P11、C27，不是 W25，也记在交接清单里给 ⑩、⑤ |
| W23 | 分系统并入投标，用投标的 W22；只在分系统里的“延展”（画层次框图的流程用语）不再单列，需要时项目追加 |

另照 placement.md 4.16：需求范围的“五维”“群落”“针对消解”和全书的“秒级评估”去掉，由项目追加。
去掉的词都可以由项目配置加回。

## 新开的检查

旧脚本没查、这种文档自己的规定写了的检查，主会话同意全开（手册的 F12 用预警）。规定的原话写在各配置这一项的 `_依据` 里；下表给出规定出自 ref/ 的哪里。

| 文档 | 检查 | 依据 |
|---|---|---|
| 投标 | M07 | 投标技术方案 writing-and-guardrails.md:67 不用 HTML |
| 投标 | M12 | writing-and-guardrails.md:71 不留工作底稿路径 |
| 投标 | V01 查标题 | 用词规定对标题同样适用；清点 E11 里标题含“赋能”“抓手”“已实现”能通过 |
| 投标 | V05 全书 | writing-and-guardrails.md:70 全书不写节尾预告 |
| 需求规格说明、设计方案 | L01～L04 | 软件项目文档 SKILL.md:160 规定“## N”的编号标题 |
| 需求规格说明、设计方案 | T01 的空行、T03 | 软件项目文档 SKILL.md:164 表注后空一行、先引用再出表 |
| 需求规格说明、设计方案 | R01 | 软件项目文档 SKILL.md:167 引用章节号 |
| 需求规格说明、设计方案 | M06、M07 | 转 Word 时拦行内 HTML（软件项目文档 build_docx.py:66） |
| 需求规格说明、设计方案 | M09 | 软件项目文档 SKILL.md:163 用“- ”；转 Word 时“*”“+”开头的列表报错（build_docx.py:59-60、69） |
| 设计方案 | V02 | AGENTS.md 已定“设计不留白” |
| 手册 | L01～L04 | 用户手册 brief-template.md:38 编号标题 |
| 手册 | F07 | brief-template.md:34“节号用连字符-英文短名.png” |
| 手册 | F12（预警） | brief-template.md:72 每个编号小节、不编号小标题至少一张截图 |
| 手册 | F13 改为错误 | 用户手册 SKILL.md:126 完成标准要求没有未引用的图片 |
| 手册 | M01 要写语言 | brief-template.md:65 |
| 手册 | M09 | brief-template.md:45 用“- ”写要点 |
