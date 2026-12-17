# 测试

改了技能，重跑测试，全部 0 项不通过才算改完。每套查什么、要什么运行环境，写在各脚本开头。

| 测试 | 命令 |
|---|---|
| 出稿工具：合稿、统一编号、检查 | `python3 -B tests/doc-output/run_tests.py` |
| 出稿工具：与旧脚本对照 | `python3 -B tests/doc-output/compare/run_compare.py` |
| 出稿工具：转 Word | `python3 -B tests/doc-output/word/run_word.py` |
| 出稿工具：转 Visio | `python3 -B tests/doc-output/visio/run_visio.py` |
| 画图 | `node tests/doc-figures/run.mjs` |
| 投标技术方案 | `python3 -B tests/bid-technical-proposal/run.py` |
| 软件项目文档 | `python3 -B tests/software-project-docs/run.py` |
| 用户手册 | `python3 -B tests/user-manual/run.py` |
| 不该进技能的词 | `python3 tests/common/check_project_words.py skills/<技能目录>` |

写作原则没有脚本：`tests/doc-writing-principles/` 是提纲与正文的对照表，文档技能引用的条目号由三个文档技能的测试核对。

## 跑哪几套

缺省全跑，本机一遍约十分钟。出稿工具的几套拿三个文档技能的配置作输入，文档技能的测试又照技能里的命令调用画图和出稿工具，改一处常牵动别的几套。

只改了一个文档技能的正文（`SKILL.md`、`references/`）时，可以只跑它自己的一套和“不该进技能的词”。

## 怎样跑

- Python 的各套用 3.9 和 3.12 各跑一次，都带 `-B`：仓库里留下 `__pycache__` 时测试不通过。
- 一套跑完再跑下一套。出图的几套逐字节比 PNG，机器忙时偶尔有一张字节不同；碰到了单独重跑这一套确认。
- 运行环境（playwright-core、Mermaid、转 Word 的虚拟环境）装在系统临时目录，重启后会被清掉。缺了时脚本报出缺什么，装法在它打印的提示和脚本开头。

## 样稿和试写小样

每个文档技能的目录下有两套稿子，测试照技能里的命令把它们重跑到转 Word。

- `sample/`：缩小的样稿，界面是 HTML 原型，截图每次重截。
- `trial/`：试写小样，用编出来的小题目照技能从定框架写到 Word。`任务.md` 和 `依据/` 是当时给的任务和材料，`工作/` 是底稿、任务书、分稿和审阅意见；成稿在 `交付/`（投标技术方案）、`文档/`（软件项目文档）、`成稿/`（用户手册）；软件项目文档、用户手册的界面是 `app/` 里能运行的网页应用。重跑时合出的成稿要与留在仓库里的逐字相同；截图用留在仓库里的，不重截（用户手册只重截一张）。`试写记录.md` 记着试写中发现的技能问题，末尾的“处理结果”逐条写了改在哪里。

规定改了、成稿应当跟着变时，先改分稿，再换掉留在仓库里的成稿：各 `run.py` 加 `--keep`，重跑出的成稿留在它打印的临时目录里；投标技术方案、用户手册的另有 `--update` 直接改写，改写哪些见 `--help`。
