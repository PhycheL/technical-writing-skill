# 交接清单：工作包 ⑨ 软件项目文档

工作包 ⑨ 没做、留给后面的事，以及要主会话、用户看的决定。一条一行，写明出处；归谁看所在的小节。

路径缩写：`spd/` 是 `skills/software-project-docs/`，`ref-spd/` 是 `ref/software-project-docs/`，`um/` 是 `ref/user-manual/`，`fig/` 是 `skills/doc-figures/`，`out/` 是 `skills/doc-output/`，`wp/` 是 `skills/doc-writing-principles/`。“任务书”指工作包 ⑨ 的任务书，“修订清单”指审计之后主会话给的修订清单；条目号“行文 10.4”“组织 3.5”同 `work/handover/05-doc-writing-principles.md`、`07-organizing.md`。

标“任务书定”的出自任务书“已经定下的”各条；标“主会话定”的出自修订清单；标“执行者定”的是这次执行时拿的主意，主会话和用户都还没看过，有不同意见时照改。各项在技能里的去处见 `tests/software-project-docs/coverage.md`。

## 主会话、用户要看的

用户 2026-12-18 定：本节各条都是细节，照已做的定版，不再过问。

- 成套手册界面上没有的功能，保留同名的节，正文只写“本节功能尚未实现，实现后补充。”（执行者定）。这一节只能有这一句，由 spd/scripts/manual_checks.py 的扩展检查 SP01 查（主会话定，修订清单第 5 条）。改这一句要一起改：spd/references/manual.md 第 6 节；spd/config/manual.json 的 V01 `allow_lines` 和 F12 `exempt_lines`（SP01 读 F12 的这一项，不另抄）；tests/doc-output/fixtures/spd-manual/ 的两份样稿；tests/software-project-docs/run.py 的 `FIXED_LINE` 和样稿 sample/work/parts/用户手册/2-功能使用说明.md；试写小样 trial/工作/parts/用户手册/2-2-维修管理.md 和 trial/文档/用户手册.md。试写之后加的 SP02（功能组成表里这一节的界面入口写“—”）也取 F12 的这一项。
- 接 SP01 时改了 tests/doc-output/word/run_word.py 两处（第 6 项测试和“成套手册与另外两份共用前置小节和目录深度”），建软件项目文档的三份配置时照 to_word.py 一样载入扩展：不载入时 manual.json 里的 SP01 是没登记的检查，配置报错。这两处是工作包 ⑧ 提交之后 ⑨ 改的，⑧ 的执行者没有看过。对照旧脚本的叠加配置 tests/doc-output/compare/configs/assemble_mjs.json 没有关掉 SP01：它同时叠在单独手册的配置上，那边没有 SP01，写进去就报错；SP01 在对照用的样稿上不报，对照结果不变。试写之后加的 SP02 同样没有关，对照用的样稿里没有功能组成表，也不报。
- 成套手册的 F14（图片独占一行）定为错误，与需求规格说明、设计方案相同（执行者定，`work/handover/02-doc-output.md` ⑨ 一条）。跟着改了 tests/doc-output/fixtures/regressions/scenarios.json 的 A17（说明和成套手册那一步的退出码、两处级别）和 tests/doc-output/compare/differences.md 里 F14 一行。A17 不在任务书列出的样稿目录里，是“跟着改的测试期望值”，请主会话确认。
- 一级标题写“<软件名称> <文档名称>”，中间空一格（主会话定，修订清单 A，照 ref-spd/SKILL.md:159 和 placement 的 M87）；书名号里的《<软件名称>需求规格说明》照旧不空格。
- 六级标题禁用，检查报 V01（执行者定，`work/handover/04-to-word.md` ⑨ 第 3 条）：common.json、manual.json 的 `words.forbid_patterns` 各加了一条。
- 成套手册与另两份一样写修订记录和目录，`toc.refresh` 改为 true，合稿和统一编号按标题重建目录（执行者定，04 ⑨ 第 6 条）。
- 成套手册的检查不再放行行内代码（M02）和 HTML（M06），只放行带语言标注的代码块（执行者定，04 ⑨ 第 1 条）。转 Word 时代码块照出稿工具的代码块版式排，不再报错，也不用在项目配置里改 `unsupported`（工作包 ⑬，spd/references/manual.md 第 4 节）；manual.json 的 `word` 一节照旧只写 `embed_mode`。
- 时序图里界面部件当参与者，放在角色和服务之间（执行者定，`work/handover/01-doc-figures.md` ⑨ 第 5 条；照 ref-spd 原来的做法，投标不这样画）。
- `figures.source.exempt_prefixes` 保持 `[]`（执行者定，03、04 的同一条）：需求规格说明、设计方案里没有截图和原型图，手册的图一律嵌 PNG。
- common.json 里 29 个产品名和 vue 扩展名照留（执行者定，02 ⑨ 一条）：都是通行的技术名称，项目词检查零命中。
- 成套手册用段落标签“功能说明：”“操作步骤：”“注意：”，表不编号，图号全书连续、引出句写“如图 3 所示。”（执行者定，placement 3.2 的 M97 和 05 ⑩ 各条）。分写时用临时号段 101、201，不写“图 N”：单章自检时正文里的“图 N”报 N07。
- 分写时样例小节写在它所在章的分稿里，组织者预先写好各级标题（执行者定，07 ⑨ 第 5 条）。一个人写时样例在文档文件里，甲 3 只自检、不统一编号，到甲 5 才统一编号（主会话定，修订清单第 2 条）。
- 只写一份、缺了前一份时的办法集中在 spd/references/suite.md 第 5 节：直接依据需求材料写设计方案或手册时，需求材料就是它的上游，可以在 1.2、1.3 提到，撞上缺省禁用词的在项目配置里去掉；不设映射表（主会话定，修订清单第 1 条）。
- 需求材料的编号不能照搬时，缺省按次序连续编号、原号记进对应表；用户要保留原号、或手册里某节先不留时，在项目配置里关掉 L04（主会话定，修订清单第 15 条）。
- 手册截图的数量照检查写：没有下级节的编号节才要求配图（主会话定，修订清单第 6 条）。
- 底稿的骨架九项，手册另加三项（执行者定，spd/references/organizer.md 第 2 节；第 8 项“图的约定”是试写之后照主会话的修订清单加的）。
- 截图脚本和截图清单放 `<工作目录>/shots/<代号>/`（执行者定）；um 原来是 `<工作目录>/work/<代号>/`。组织者自己试截、截样例的放 `<工作目录>/shots/组织者/`（试写之后主会话定）。
- 文件比任务书建议的多：references/ 下另有 suite.md（三份的关系）、shared.md（共用规定和写作原则的取值）、figures.md、organizer.md、review.md、mermaid.md（执行者定）。
- AGENTS.md“已定的具体规定”里这三条已写进本技能，可以从 AGENTS.md 删去：软件项目文档里的手册保留章节写固定提示（spd/references/manual.md 第 6 节）；旧 Mermaid 图的出图和查英文脚本放在软件项目文档（spd/scripts/、spd/references/mermaid.md）；概要设计写到哪一层各写各的（spd/references/design.md 第 2 节）。

## 收尾：试写小样稿

- tests/software-project-docs/sample/ 已有一套会议室预约的小样稿：需求规格说明分三个分稿，设计方案一人写，手册分四个分稿、截图取自一个原型页面，另有四个 Mermaid 页面。tests/software-project-docs/run.py 照技能里的命令从建目录走到转 Word，另有一个人先写样例、再补齐的回归。
- 样稿没走到的：派写作者和审阅者、用户确认、依据是运行的软件（端口段、起停实例）、修订真实的旧文档、直接依据需求材料写设计方案的整套流程（只试了去掉禁用词的项目配置）。试写小样 tests/software-project-docs/trial/（设备报修系统三份）补上了派写作者和审阅者、依据是运行的软件；run.py 第五部分照技能的命令重跑它。还没走到的：用户确认（试写时用户要求中间不停）、修订真实的旧文档、直接依据需求材料写设计方案。

## 以后改出稿工具时（归谁未定）

- 已做（工作包 ⑫）：F12 的 `exempt_titles` 改成标题去掉章节号后与某一项完全相同才放行，“2.1.1 维护会议室标识”没有图照报。配置照骨架里不配图的节核对过完整标题：common.json 是“标识、文档概述、术语和缩略语、引用文档、需求与设计映射表”（srs.md 第 4 节、design.md 第 5 节），成套手册是“标识、系统概述、文档概述、术语和缩略语、用户与角色、运行环境、功能组成”（manual.md 第 3、5 节）；修订记录、目录是不编号的前置部分，F12 本来不查，两份都去掉；“追踪表”不在任何骨架里，去掉。测试在 `tests/doc-output` 的复现稿 A23 和 `tests/software-project-docs/run.py` 第三部分。
- 已做（工作包 ⑬）：出稿工具加了代码块的版式（out/references/word.md 第 3、6 节，`word.code`），代码块不再算排不了的写法。spd/SKILL.md 乙 12 去掉了“有代码块时报错、经项目配置排成普通段落”一条；spd/references/manual.md 第 4 节代码块一条的末句、本清单“主会话”一节的代码块一条跟着改了。样稿的手册里没有自然该放代码块的内容，没有硬加；tests/software-project-docs/run.py 另用一份带代码块的小稿走乙 12 的命令。
- `check.py --vocab` 把放行了的英文词也照列。spd/SKILL.md 甲 5 已写明；出稿工具要是改成不列放行的词，甲 5 那一条跟着改。

## 以后改画图时（归谁未定）

- 类图的操作、状态图的复合状态画不了，spd/references/figures.md 第 4 节写了替代的写法；引擎补上以后删掉这一节相应的条目。
- `render-figures.mjs` 不读项目配置，放行的英文词要用 `--allow` 再给一遍（spd/references/figures.md 第 3 节、shared.md 第 4 节）。画图脚本认了 `--project` 以后，这两处跟着改。
