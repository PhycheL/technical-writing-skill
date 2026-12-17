# 交接清单：工作包 ⑧ 投标技术方案

工作包 ⑧ 没做、留给后面的事，一条一行，写明出处；归谁看所在的小节。

路径缩写：`btp/` 是 `skills/bid-technical-proposal/`，`out/` 是 `skills/doc-output/`，`fig/` 是 `skills/doc-figures/`。旧技能写全路径（`ref/bid-technical-proposal/`、`ref/subsystem-design/`）。“任务书”指工作包 ⑧ 的任务书，“修订清单”指审计后主会话给的修订清单。

几种标注：“任务书定”出自任务书“已经定下的”各条；“主会话定”是主会话拿的主意，用户还没看过；“执行者定，主会话认可”是执行时拿的主意，主会话认可了，用户还没看过；“执行者定”是执行者拿的主意，主会话和用户都还没看过，有不同意见时照改。各条落在哪里、为什么，逐条见 `tests/bid-technical-proposal/coverage.md`。

## 用户要看的

用户 2026-12-18 定：本节各条都是细节，照已做的定版，不再过问。

- 分系统的默认简称（执行者定，主会话认可）：placement 4.6 里 bid 的说法是“本工具”。现在写成“按性质取“本工具”或“本分系统””（`btp/references/writing.md` 第 1 节“行文 6.1”一行），样稿用“本分系统”。理由：分系统不都是工具。只要“本工具”的，改这一行和 `btp/references/subsystem.md` 2.1 第 1 条的例子。
- 写全书时分稿不各自统一编号（执行者定，主会话认可）：`work/process-inventory/bid-steps.md` 第 6 步写的是“每份分稿各自统一编号”。现在编号留到第 7 步合稿时统一做；只交一章时，一份分稿的章用 `renumber.py --part`，几份分稿的章写一份只含这一章的合稿清单合成后一次编号（`btp/SKILL.md` 第 6 步第 1 条，`btp/references/framework.md` 第 5 节第 4 条）。理由：各分稿用不同的临时号段，单给一个分稿编号会把它改成从第一个号起，别的分稿按临时号引用它就对不上；几份各自编号会重号。
- V10（实现标识）没开（执行者定，主会话认可）：旧的投标检查不查；开了会把正文里大小写混写的产品名、技术名词都报出来。要开的话在 `btp/config/bid.json` 加 V10，并给放行的词。
- `word.unsupported` 保持缺省的预警（执行者定，主会话认可）：这类写法大多已由格式检查挡在合稿之前（M01、M02、M06、M07、M13 都是错误），第 9 步的完成标准又要求预警逐条看过。
- 目录（前置标题）跟着标题 1 分页，没改（执行者定，主会话认可）：要不要改，等用户在 Word 里看过再定。
- 图文件名带分稿代号、分稿放 `parts/` 用合稿清单、不搬旧检查按功能小节打印字数图数的做法（执行者定，主会话认可）：`btp/references/figures.md` 第 2 节，`btp/references/framework.md` 第 5 节，`btp/references/briefs.md` 第 1 节第 4 条。
- 独立成篇的几份文档各用自己的项目配置（主会话定）：共用的写进 `项目配置.json`，每份文档另有一份 `"extends": "项目配置.json"` 的配置，只写它的 BD08、BD09 参数，这份文档的命令都给它（`btp/references/checks.md` 第 3 节第 8 条、`framework.md` 第 3 节第 2 条）。写几个分系统时共用的口径仍写一份全书基线里用得上的几节，只写一个时写进它的设计基线（`framework.md` 第 3 节第 1 条、`baselines.md` 开头）。
- 3.2.2 的服务表缺省必写，用户的框架明确不要的照用户的（主会话定）：`btp/references/overall.md` 第 2 节第 2 条，`writing.md` 第 1 节“行文 11.2”一行。工作包 ⑭ 照试写记录 25 把它从节末挪到节首（第一个子节之前）。
- 功能小节按内容配图（主会话定）：选了原型的配原型加一张设计图，没选的配两张讲不同侧面的设计图，职责极简的只读查询可以只配一张，它所在的层要放行 F12（`btp/references/subsystem.md` 4.2 第 6 条、`checks.md` 第 3 节第 9 条）。放行写在项目配置的 `checks.F12.params.exempt_titles`，按层的标题放行（执行者定）：F12 数的是层，放行按整个标题认，标题去掉章节号后与它一字不差的层不再查，所以写层名，不写功能名。
- 用户给的、不出自招标文件的进度节点叫“项目进度节点”（主会话定）；数据里写 `"node_source": "rfp"` 加 `"node_label": "项目进度节点"`（执行者定）：`rfp` 表示节点是给定的，脚本不按“自己设计的节点不超过三个”提醒（`btp/references/schedule.md` 第 1 节）。
- 阶段没写 `scope`、`deliverable` 时表里这一格怎样填（执行者定，修订清单第 7 条要执行者定）：范围依次合并各任务的范围，按“、”拆开去重；交付成果取挂在它任务上的进度节点，没有节点的依次列出各任务的交付成果，用“；”隔开（`btp/references/schedule.md` 第 4 节）。合出来不通顺的，在数据里写明。
- BD09 带 `--part` 时怎样算“写到的层”（执行者定）：修订清单写的是“只核对分稿里有的层、分区、功能，不报缺”。现在以层为单位：一层里有一个名称出现在编号标题里，这一层的各级标题都要在，层里少了的照报缺（功能标题丢了编号也报）；没写到的层不报。所以按层分稿时一层只放在一份里（`btp/references/framework.md` 第 5 节第 1 条）。从一层写起、没有功能设计标题的分稿，只认根不是章的文件，免得把整章分稿里碰巧同名的标题当成功能（`btp/references/checks.md` 第 2 节）。
- 只交一章时另跑一次 `--only BD09`（执行者定）：合成的一章要带 `--part` 检查（引用了别的章），这时 BD09 不报没写到的层；不带 `--part` 只跑 BD09，才查得出一章里少了一层（`btp/SKILL.md` 第 6 步第 1 条）。
- BD01 的取舍（执行者定）：认条款号连同前后的说法；“满足第 3 章的要求”这类指本书章节的也会报（错误级，改成章节引用）；“招标文件第 3 章”这类整章的出处不报（编写依据里常写）。`btp/references/checks.md` 第 2 节，差别写在 `tests/doc-output/compare/differences.md`“样稿上没有触发的有意差别”。
- 样稿第 3 章没有层次架构设计和服务间业务协同流程（执行者定，修订清单第 12 条给了两种办法）：取“依据里写明招标文件规定了第 3 章的目录”这一种，见 `tests/bid-technical-proposal/sample/依据/投标文件格式.md`。另一种（照 overall.md 补上，顺带走一次一份定义放几张层次框图的 `--split`）没做。

## 等三个文档技能做完后由主会话安排

- 已做（工作包 ⑮，用户定）：甘特图脚本里写死的禁词去掉了。`fig/scripts/gen_gantt.mjs` 不再查“旬”“春节”“里程碑”和 M1～M9，`--allow-milestones` 删去（传了按未知选项退出 2），`fig/references/gantt.md` 跟着改；用户那句“优先以月、周、日为单位，除非特殊指定不用旬、春节等非书面语”写成写作原则的行文 5.6（`skills/doc-writing-principles/references/prose.md`）。投标这一侧删去 BD04，别的检查号不变；`btp/references/schedule.md` 第 1 节的表改成节点的称呼照招标文件或用户给的叫法，表后写明招标文件不许用某个叫法时，由那次任务的项目配置把它加进本章的禁用词（`"scopes": {"schedule": {"words": {"forbid": {"add": ["里程碑"]}}}}`），分稿和成稿的检查（正文 V01，甘特图的进度数据 F11；为此 `btp/config/bid.json` 的 `figures.definition.text_keys` 加了印在图上的节点显示名 `display_id`）、`btp/scripts/check_schedule.py` 都报，完全不给项目配置时三处都不报，`tests/bid-technical-proposal/run.py` 第四部分逐一验过；“旬”和节假日照旧由本章的禁用词、BD02 和 check_schedule.py 查，`btp/references/writing.md` 第 1 节的表、schedule.md 第 2 节第 4 条和第 3 节第 1 条引行文 5.6。还剩：进度节点的缺省称呼“招标进度节点”“项目进度节点”（`fig/scripts/gen_gantt.mjs` 第 253 行，`fig/references/gantt.md` 的 `node_label`）这次没动，改不改成“进度节点”仍待定。
- 进度数据的检查不认正则写的禁用写法：`btp/scripts/check_schedule.py` 查用词时只读项目实施计划章的 `words.forbid`、`words.allow`，不读 `words.forbid_patterns`。项目配置用正则给这一章加的禁用写法，分稿和成稿的检查照报（正文 V01，甘特图的进度数据 F11），单跑进度数据的检查不报。`btp/references/schedule.md` 第 1 节教的办法用的是 `forbid`，不受影响。工作包 ⑮ 的执行者发现，原来就有，没有改。
- 已做（工作包 ⑫）：`fig/scripts/render-figures.mjs` 直接认以“-”开头的文件名关键字（如投标自检用的“-s1-”）：脚本只有“--”开头的选项，单个“-”开头、又不是选项取值的参数都当关键字；关键字前加 `--` 照样认，所以 `btp/references/figures.md` 第 3 节第 3 条的命令照旧，说明改成“`--` 可写可不写”。参数写错时退出码 2、打印用法（原来抛栈、退出码 1）；`--per-sheet` 只认 4、5、6（审计后主会话定，原来 4.5 也放过）。`fig/references/uml.md`“命令”一节和“render-figures.mjs”一节写明了。测试在 `tests/doc-figures/run.mjs` 第十三节。
- F12 只数到功能设计的直接下级（层）：`btp/config/bid.json` 的 F12 是 `"targets": "children_of"` 加 `"unit": "subtree"`，“每个功能小节至少两张图”检查管不到每个功能小节，由审阅查，放行也只能按层（见上）。要管到功能小节，F12 要加一种取法，如“`parent_titles` 下面没有编号下级的各节”。
- 已做（工作包 ⑫）：`ExtensionContext` 有了公开的 `ctx.image_path(image)`，从图片基准目录起算；`out/references/checks.md` 第 9 节把扩展能用的接口列成一张表。`btp/scripts/bid_checks.py` 的 BD07 改用它，不再碰内部属性。bid_checks.py 和 `spd/scripts/manual_checks.py` 用到的其余属性也照这张表核对过：`doc_headings`、`images`、`skip_content`、`table_row`、`cfg`（取一节、`cfg.params`、`cfg.files`）写进了表；`doc.headings`、`doc.numbered`、`doc.lines`、`doc.n`、`doc.path` 改用表里有的；`doc.zones` 不公开，SP01 不再跳过整行的 HTML 注释，把它也当这一节里别的内容报（主会话定，M07 同时报它）。测试在 `tests/doc-output/run_tests.py` 第 3 部分（`extension/image_check.py`）。
- 扩展参数里的相对路径：BD08、BD09 参数里的 `file` 相对最后载入的那份配置所在的目录（`cfg.files[-1]`）。项目配置用 `extends` 叠在别的目录里的配置上时，写在被叠的那份里的路径也按最后一份的目录算；所以独立成篇时每份文档自己的项目配置与共用的放在同一个目录（`btp/references/checks.md` 第 3 节第 8 条）。要精确，得在合并配置时记下每个参数出自哪一份。

## 收尾：试写小样稿

- `tests/bid-technical-proposal/sample/` 是缩小的一本全书：七章、一个分系统、三张界面原型，界面是 HTML 原型，走的是原型一路。`run.py` 第五部分另把它拆成按层分的两份分稿、改写成独立成篇的三章各走了一次。两个分系统的全书、招标文件给了进度节点这两条路，由工作包 ⑭ 整理进来的试写小样 `tests/bid-technical-proposal/trial/` 走到（`run.py` 第三部分）；用户给的、不出自招标文件的进度节点（`"node_source": "rfp"` 加 `"node_label": "项目进度节点"`）仍没有走到。
- `tests/bid-technical-proposal/run.py` 第一部分从技能正文的代码块和行内代码里取命令，把占位名换成样稿里的文件（`SUBS`）再核对脚本和参数；第二部分照 SKILL.md 的步骤在样稿上逐条跑，第三部分在试写小样上跑（`TRIAL_SUBS`）。技能里加了新的占位名或新命令，`SUBS`、`TRIAL_SUBS`、`classify` 和第二、三、五部分跟着改。
- 改了样稿或小样的分稿、图，或技能里的命令后，用 `python3 -B tests/bid-technical-proposal/run.py --update` 改写 `sample/expected/` 的成稿和 `trial/交付/` 的成稿、`images/`、Word，再不带 `--update` 跑一遍。只跑或跳过试写小样用 `--trial only`、`--trial skip`。缺运行环境（Node 和本机 Chrome、playwright-core、转 Word 的虚拟环境）时退出码为 2，要什么见 run.py 开头的说明。
