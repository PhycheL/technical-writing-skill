# 交接清单：工作包 ⑦ 写作原则：长文档怎样组织写作

写作原则的组织部分（`skills/doc-writing-principles/references/organizing.md`）留给后面工作包的事。一条一行，写明事项、出处；归哪个工作包看所在的小节。

路径缩写同 `work/handover/05-doc-writing-principles.md`：`bid/` 是 `ref/bid-technical-proposal/`，`sub/` 是 `ref/subsystem-design/`，`spd/` 是 `ref/software-project-docs/`，`um/` 是 `ref/user-manual/`，`fig/` 是 `skills/doc-figures/`，`wp/` 是 `skills/doc-writing-principles/`，`out/` 是 `skills/doc-output/`。条目号“组织 3.2”指 `wp/references/organizing.md` 第 3 组第 2 条，“行文”“标题”同 05。`outline.md`、`bid-steps.md` 在 `work/process-inventory/` 下。

## ⑧ ⑨ ⑩ 各文档技能都要做

### 组织部分写了“由各文档的规定定”的十处

各文档技能逐处写明本文档怎样做：

- 开头一段，步骤的先后和本文档才有的步骤：投标照 bid-steps.md 的 10 步，进度章照现在的走法（`bid/SKILL.md:20`）；软件项目文档先写样例小节、随目录交用户确认（`spd/SKILL.md:93-102`）；手册逐条对照界面、备环境、写缺口段（`um/SKILL.md:29-37、64-79、105-114`）。
- 组织 3.1 框架里有什么、3.2 缺省框架：投标缺省七章（`bid/references/framework-and-defaults.md:11-52`），分系统独立成篇时缺省三节（bid-steps.md“走法”）；需求规格说明、设计方案各自的骨架（`spd/references/srs.md`、`design.md`）；手册的提纲跟着基准的条目号（`um/SKILL.md:43-52`）。
- 组织 4.1 底稿的骨架：投标是全书基线七节（`bid/references/subagents-and-audit.md:9-32`）加每个分系统一份设计基线七节（`sub/references/baseline.md:11-23`），两份怎样分照 bid-steps.md“两份基线”；软件项目文档原来没有底稿，几人分写时要写，骨架由 ⑨ 定（outline.md“做法不同”第 3 项）；手册是共用约定（`um/references/brief-template.md`）。
- 组织 4.5 缺省词表、追加的词怎样交给检查：缺省词表就是各配置的 `words.forbid`（bid.json 42 个，srs.json 6 个，design.json 5 个，两份 manual.json 各 4 个）；追加的词写进项目配置，写法见 `out/references/config.md` 第 2 节；步骤里写明在哪一步写。
- 组织 5.1 按什么单位分：投标按章和分系统，大的分系统再按层分（`sub/SKILL.md:76`），都由组织者直接派（bid-steps.md“用户定的”第 2 条）；软件项目文档按章（`spd/SKILL.md:108`）；手册按整节，子代理 5 到 6 个（`um/SKILL.md:83-84`）。
- 组织 5.3 任务书里另外先读哪几份、本文档特有的内容：投标的各章专篇和红线（`bid/references/subagents-and-audit.md:53-64`），分系统的先读九样和截图清单（`sub/references/brief-writer.md:15-27`）；软件项目文档的写法篇、确认过的目录与样例（`spd/SKILL.md:108`）；手册的截图、运行系统、端口段、禁止事项（`um/references/brief-template.md:69-100`）。
- 组织 6.1 正文的源头是哪一份：投标、手册是分稿，成稿由合稿生成（`bid/SKILL.md:45-46`、`um/SKILL.md:118`）。软件项目文档照主会话定的做法，与旧技能不同：这次任务里分写的，分稿是源头，直到这次任务结束，文档文件由合稿生成，修订交回原来的写作者各改各的分稿，再重新合稿（组织 7.4、7.5、8.1）；一个人直接写成一份文件的，那份文件是源头，修订以后从统一编号起重做；修订已有的文档，文档文件是源头，以前留下的分稿不再用。旧做法是草稿并进文档文件以后就改文档文件（`spd/SKILL.md:108、116`），不用：那样修订时几个写作者要同改一个文件。
- 组织 7.1 一份文档要分几份审时怎样分：投标按独立成篇的章和主要分系统分审（`bid/references/subagents-and-audit.md:37`）；软件项目文档一份文档一个审阅者（`spd/SKILL.md:122`）；手册写明审阅怎样分。
- 组织 7.2 审阅清单：投标十项（`bid/references/subagents-and-audit.md:72-83`）与分系统九项（`sub/references/brief-reviewer.md:19-31`）并成投标的一份，行文 2.2、标题 5.1 和各部分之间的不一致已是专项，清单里不再列；软件项目文档现在只有“对照各 references 的层次要求”一句（`spd/SKILL.md:121-122`），要写成清单；手册以对照界面为主（`um/SKILL.md:97-101`）。

### 其余

- 原有的组织写作的做法，组织部分里已有的删去，改成引用条目号，文档技能只写本文档的那一层（AGENTS.md 原则 1、4）。主要在 `bid/references/subagents-and-audit.md` 第二节和第三、四节模板的通用部分，`sub/SKILL.md` 的“子代理”一节、第 8 步裁决和“用户看过提意见时”，`sub/references/baseline.md:3-7`，`sub/references/brief-writer.md:3-5、34-44`，`sub/references/brief-reviewer.md:3、33-48`，`um/SKILL.md` 第 1、5、6 步，`spd/SKILL.md:108、122`。
- 叫法照组织部分统一：总设计、主编改称组织者，提示词改称任务书，草稿改称分稿，总稿改称成稿；全书基线、设计基线、共用约定可以保留各自的名字，写明它们是组织 4.1 的底稿。
- 每一步都写完成标准（组织 1.2）；`bid/SKILL.md:136-144` 第 8 步原来没有。
- 子代理的模型照组织 5.6，不写具体的模型名（任务书定）；`sub/SKILL.md:39` 的写法删去。
- 组织 8.1 只写次序和道理，不写命令（任务书定：写作原则不写脚本名、命令、配置字段）；各文档技能的步骤把这个次序落到出稿工具的命令上。
- 汇报的通用几项在组织 10.1；本文档特有的留在文档技能：投标的 Word、Visio 使用提醒（`bid/SKILL.md:144`），软件项目文档的 README 和需求条数（`spd/SKILL.md:134`），手册的缺口处理结果、打磨项、顺带发现的产品问题（`um/SKILL.md:135-140`）；规模数哪几样也在这里写明。
- 组织部分对哪种依据都成立；以“手里有已实现的系统”为前提的步骤，照 outline.md 同名一节改写，手册补上依据是原型时怎样做（AGENTS.md 原则 5）。

## ⑧ 投标技术方案

- 投标先逐章审、再在合稿后做跨章接缝审阅（bid-steps.md 第 6、7 步），与组织 8.1 合稿后审一次的次序不同；写成投标自己的步骤（`wp/SKILL.md`“怎样用”：文档技能写明的例外照文档技能）。
- 修订说明七项（`sub/SKILL.md:104-114`）里，统一口径、分给各写作者的清单、两边编号的对照已在组织 7.4；压缩目标、图的增删、要重截的截图、交回时报字数和看过改过的图，留在投标的第 6 步（bid-steps.md“sub 写得更细”）。
- 篇幅：组织 8.2 只写目标由任务定、删重复不删内容、删完还超的报给用户；功能小节 800 到 1100 字、至少两张图、八步删减次序（`sub/references/describe.md:150-160`）留不留由 ⑧ 定（placement 4.18；量页数不进技能，AGENTS.md 已定）。
- 照录的技术要求原文由组织者拷出（组织 5.5，`sub/SKILL.md:76`），步骤里写明是哪一节、合稿时怎样保护（项目配置的照录区，`out/` 的 `structure.verbatim_sections`）。
- 甲方原词白名单（`bid/SKILL.md:56`、`bid/references/subagents-and-audit.md:27-28`）是投标底稿特有的一节；组织 4.1 只写了依据里几种叫法定用哪一种，锁定的名称照标题 1.1。
- 审阅意见第四级叫“待确认”（组织 7.3）；并入投标的审阅模板时，`sub/references/brief-reviewer.md:37` 的“拿不准”改掉。
- 修订交回原来的写作者（组织 7.5），投标原来是另派一个（bid-steps.md“有一处取 sub 的”）。

## ⑨ 软件项目文档

- 几人分写时写底稿（组织 4.1，outline.md“做法不同”第 3 项）；原来分写时只给确认过的目录和样例（`spd/SKILL.md:108`）。
- 样例小节随目录一起确认（`spd/SKILL.md:93-102`）是本文档才有的步骤；组织 3.5“先写一个”管的是同类部分有好几个时，两者的关系在软件项目文档里写明。
- 材料清单（`spd/SKILL.md:26`）留在软件项目文档；缺的什么时候问照组织 2.5：影响拟目录的拟目录之前先问，其余的随目录一起问（`spd/SKILL.md:76`）。
- 不分写时整份写在文档文件里，出稿从统一编号开始（组织 8.1）；Visio、Word 是可选的（`spd/SKILL.md:126-142`），步骤里写明什么时候做。
- 正文的源头照上文“组织 6.1”一条里主会话定的做法写进步骤：分写的，分稿是源头到这次任务结束，修订各改各的分稿再重新合稿；一个人写成一份文件的，改那份文件，从统一编号起重做；修订已有的文档，改文档文件。旧技能草稿并进文档文件后就改文档文件（`spd/SKILL.md:108、116`），不照搬。样例小节和文档文件的骨架原来直接写在文档文件里（`spd/SKILL.md:97`），分写时放进哪一份分稿，由 ⑨ 定。
- 成套手册一路同样独立审阅（组织 7.1），审阅清单与单独的手册各自写。

## ⑩ 用户手册（软件项目文档里的手册一路同样要看）

- 单独的手册也做独立审阅（AGENTS.md 已定；组织 7.1）；原来只有主编审分稿（`um/SKILL.md:95-103`），要加审阅一步和审阅清单。
- 材料分四种（`um/SKILL.md:14-27`）与组织 2.1 的五种用途对齐；手册特有的一条留下：写法参考里的功能描述可能过时，写前对照界面核实（`um/references/brief-template.md:15`，placement 总表 M6 的拆分）。
- 共用约定（`um/references/brief-template.md`）里，名称、分界、术语对照、演示数据是底稿（组织 4.1）；截图、运行系统、禁止事项、交回报告是任务书的内容（组织 5.3、5.4），交回报告补上组织 5.4 的几样。
- “先复现再采信”的截图例子（`um/SKILL.md:99`）是组织 7.6 在手册里的具体做法，留在手册。

## ① 画图（已完成，本包没有改 doc-figures，只记下）

- 层次框图的流程称组织的人为“总设计”（`fig/references/layers/workflow.md:3`、`brief-draft.md:3`、`brief-inventory.md:3`、`rules.md:58`）；被文档技能调用时它就是组织者（bid-steps.md“层次框图的流程被调用时”），要不要改称由主会话定。
- `fig/references/layers/workflow.md:11` 写了具体的模型和推理强度；组织 5.6 只写“照用户的要求；没说时用最高一档”。
