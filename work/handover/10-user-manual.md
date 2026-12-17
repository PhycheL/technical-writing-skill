# 交接清单：工作包 ⑩ 用户手册

工作包 ⑩ 没做、留给后面的事，一条一行，写明出处；归谁看所在的小节。

路径缩写：`um/` 是 `skills/user-manual/`（注意：05、07 号交接清单里的 `um/` 指旧技能 `ref/user-manual/`，这里写旧技能时写全路径），`out/` 是 `skills/doc-output/`，`fig/` 是 `skills/doc-figures/`，`wp/` 是 `skills/doc-writing-principles/`。“任务书”指工作包 ⑩ 的任务书。

标“任务书定”的出自任务书“已定”的各条；标“执行者定，主会话认可”的是执行时拿的主意，审计后主会话看过、认可了，用户还没看过；标“主会话定”的是审计后主会话拿的主意，用户还没看过。有不同意见时照改。各条落在哪里、为什么，逐条见 `tests/user-manual/coverage.md`。

## 主会话、用户要看的

- 功能章与基准怎样对应（执行者定，主会话认可，等用户看）：旧技能要“功能章的小节编号与基准逐条相同”（`ref/user-manual/SKILL.md:44`，outline.md“留在各文档技能里的”第 2 条也这样写）。现在写成一条对应一个编号小节、次序与基准相同，对应关系只在 1.6 节“功能组成”的表里列（`um/references/rules.md` 第 1 节第 2、3 条）。理由：手册的第 1 章是概述，功能章从第 2 章起，基准的条目号多是“3.2.1”这类别的体例，号对不上。要照旧要求号相同，改这两条和第 3 步的提纲写法。
- F12（每节至少一张图）是预警（由 ⑩ 定，执行者定，主会话认可）：缺口文字段按规定不配图，定成错误会挡住合规的稿子；第 1 章讲概况的六节用 `exempt_titles` 放行（`um/config/manual.json` 的 `checks.F12`）。SKILL.md 第 8 步要求预警逐条看、只该落在缺口文字段上。审计后补了两处：框架里的概况节改了名、标题不含放行词的，第 4 步把标题追加进项目配置的 `exempt_titles`；放行按“标题含这个词”认，标题正好含放行词的功能节漏配图机器查不到，由审阅清单第 10 条查（`um/references/review.md` 第 3 节）。
- 正文不夹小图，F14 是错误（由 ⑩ 定，执行者定，主会话认可）：旧技能没说；转 Word 时夹在文字里的图片照原文排成字，所以不放行。只有图标的按钮写提示文字或图标的样子（`um/references/rules.md` 第 2 节第 11 条）。
- 章节引用写成“见 2.2 节“取消预约””，标题加引号（执行者定，主会话认可）：行文 12.2 只要求“章节号加标题”。不加引号时“节”与标题的第一个字可能连读（如“节日”），出稿工具就认不出这处引用（`out/references/recognition.md` 5.1），R01 查不到它。`tests/user-manual/run.py` 第三部分有一例验证这个原因。
- 配置照原则对过一遍（执行者定，主会话认可）：新开 V06、F05、F06（图注后接正文或段落标签即可）、F14、M02、M06、V07、V08；不开的写在 `um/config/manual.json` 的 `_未开`，带原因。V08 是预警，其余是错误。审计后照主会话的改法又改了四处：F02 整句比（替代文字也要带图号）；F05 只认“如{ref}所示”；M03 连“__”也查；`part.checks_off` 加上 L03、L04、R01，一章分给几个写作者时这三项在分稿里查不准，合稿后查。机器查不到、靠审阅的几样列在 `um/references/rules.md` 第 6 节。
- 缺省禁用词加了“待开发”“已实现”（执行者定，主会话认可）：行文 4.1 点名的状态词；旧技能只有 4 个。界面原文里正好有这类词时，在项目配置里 `remove`（`um/references/rules.md` 第 3 节第 2 条）。07 号交接清单写的“两份 manual.json 各 4 个”，单独手册这份现在是 6 个。
- 缺口文字段只写进这一节所在的分稿（执行者定，主会话认可）：旧技能还允许单成一份分稿（`ref/user-manual/SKILL.md:112`）。分稿要在提纲里连续，单成一份会打乱合稿的次序，所以去掉。
- 截图脚本的目录从 `<工作目录>/work/<代号>/` 改成 `<工作目录>/shots/<代号>/`（执行者定，主会话认可）：目录名说明里面是什么。
- 卷首信息写在第一份分稿的开头，书名由合稿清单的 `title` 生成（执行者定，主会话认可，`um/references/rules.md` 第 1 节第 4 条）。
- 1.6 节“功能组成”的表只列手册写了的条目，定为不写的缺口不列，它们的去处只在对照表和第 10 步的汇报里（主会话定，`um/references/rules.md` 第 1 节第 3 条、`um/references/review.md` 第 3 节第 3 条）。

## 收尾：试写小样稿

- `tests/user-manual/sample/` 的界面是 HTML 原型，测试走的是原型一路：起实例、端口段、`page.route`、干净会话重截这些只在运行着的软件上才有的做法，测试没有跑到。试写时最好找一个能运行的小软件走一遍第 1～11 步。
- `tests/user-manual/run.py` 从技能正文的代码块里取命令，按 `classify` 归到各步再跑；SKILL.md 加了新命令时，`classify` 和 `STEP_NAMES` 跟着改，否则测试报“命令归不到某一步”。
- 改了样稿的分稿或截图脚本，用 `python3 tests/user-manual/run.py --update` 改写 `sample/expected/` 的成稿，再不带 `--update` 跑一遍。

## ⑨ 软件项目文档

- `tests/doc-output/fixtures/regressions/scenarios.json` 的 A17：⑩ 把用单独手册配置那一步的两处期望改成了 `error`（任务书定，第 9 条）。成套手册的 F14 由 ⑨ 定；⑨ 已定成错误，A17 的说明和成套手册那一步的期望已跟着改。`tests/doc-output/compare/differences.md`“样稿上没有触发的有意差别”里 F14 那一行还写着“投标和成套手册用缺省”，要改成只有投标用缺省。

## 以后改出稿工具时（归谁未定）

- `to_word.py --include-toc` 把目录插在文档名后面（`out/scripts/word/build.py:1127`），`assemble.py --include-toc` 也插在总标题后面。手册书名下的卷首信息因此排在目录之后（`um/SKILL.md` 第 11 步写明了）。用户要卷首信息在目录之前时，出稿工具要加一种插法，如插在第一个编号标题之前。
- 手册要代码块的样式时，转 Word 要加代码块的版式（`work/handover/04-to-word.md`“⑩ 用户手册”第 2 条），先与用户讨论。
- `words.allow` 对 V06 不生效（`out/references/config.md` 3.7 列了它对哪些检查生效）。界面原文里正好含“上表”这类词的名称（如菜单“线上表单”），照抄后 V06 报错，加进项目配置的 `words.allow` 也放不过。主会话定：改出稿工具，让 `words.allow` 对 V06 也生效，等三个文档技能做完后由主会话安排。在那之前这一例过不了：`um/SKILL.md` 第 5 步写的做法（组织者把完整的名称加进 `words.allow`）对 V01、V07 管用，对 V06 不管用；`tests/user-manual/run.py` 没有加这一例。
- `tests/doc-output/fixtures/regressions/scenarios.json` 的 A08：单独手册的 F02 改成整句比（`compare` 为 `full`）以后，第 1 步用场景里的 `proj.json` 设回按图题比，保住“按图题比时号不同”那条说明的测试；期望值没有改。改 F02 的说明或这一例时一起看。

## 以后改画图时（归谁未定）

- `fig/scripts/shot.mjs` 的 `annotate`：标签在框下（`label_side: 'bottom'`）和框上时，横坐标取框的左边。框贴着视口左边时（如全宽的侧边菜单），框的左边是负数，标签的第一个字被裁掉。样稿把框往里收几个像素绕过去（`tests/user-manual/sample/work/shots/A/shoot.mjs` 的 `menu_rect`）。要改的话，把标签的横坐标限在 0 以上，同时核对 `tests/doc-figures/run.mjs` 里截图的逐字节断言。
