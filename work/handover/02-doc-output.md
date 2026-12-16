# 工作包 ② 交接清单：合稿、统一图表编号、检查格式

工作包 ② 没做、留给后面工作包的事，一条一行。“来源”指清点（work/script-inventory/assemble-renumber-check.md）的编号或主会话的决定。

- ⑧ 投标技术方案：清点 C28 条款报幕（H26），写成文档技能自己的检查，经配置的 `extensions` 接入 check.py。
- ⑧ 投标技术方案：清点 C32 进度章检查（H22～H24、H37、H45）和 check_schedule.py 生成进度表的部分；里面的 GJB 标准号（W09、W10）改由项目配置给出。
- ⑧ 投标技术方案：清点 C33 可行性分析里的性能算术（H27、H35）。
- ⑧ 投标技术方案：清点 C38 里“需求章不用时序图”一项（H39）。
- ⑧ 投标技术方案：清点 C52 照抄技术要求逐字核对、C53 对照层次框图、C54 功能小节的通用分段标题、C55 原型图名以“（原型）”结尾（P16）。
- ⑧ 投标技术方案：步骤里写明各分稿的临时图表号用不同的号段，或跨分稿引用时在同一句里写明分稿名；否则同号的引用解析到本分稿或报歧义（主会话第二阶段补充第 7 条；doc-output 的 references/recognition.md“合稿时的引用”）。本分稿也有同号的图时必须换号段，只点名仍会报歧义；一章拆成几份时，章标题放清单的 `heading` 项（单章自检时这些分稿的根不是章，本章找不到的号留到合稿核对，见 recognition.md 第 2 节）。
- ⑧ 投标技术方案：步骤里写明改了缺省章名（需求理解分析、项目实施计划、系统性能设计）时，在项目配置里改 bid.json 范围规则的 `match`（清点 H36、H42）。
- ⑧ 投标技术方案：步骤里的旧脚本名、旧参数（assemble_bid.py、renumber_all.py、check_bid.py 的 `--pandoc-check`、`--scope`、`--skip-sections` 等）换成 doc-output 的 assemble.py、renumber.py、check.py 和配置（来源：第一阶段整理；旧参数和新配置的对应见 tests/doc-output/traceability.md 的 P 表）。
- ⑧ 投标技术方案：分系统的检查并进投标后，分系统旧检查里“功能小节至少两张图”在 bid.json 里是 F12（功能设计下的各小节，含下级，至少 2 张）；功能小节的取法和旧的 `--func-chapter`、`--func-level` 不同，定步骤时核对一遍（清点 C18、C54）。
- ⑨ 软件项目文档：清点 C46 Mermaid 图源的写法（图源引用 assets 里的脚本和样式、图源标题不带图号）。
- ⑨ 软件项目文档：清点 C49 需求编号（含 XQ 前缀，W19；I01 现在照旧跳过 XQ 开头的词）、C50 需求与设计映射、C51 映射表章的有无。
- ⑨ 软件项目文档：refresh_toc.py 里生成“需求与设计映射表”的部分另写脚本，在统一编号之后跑（清点 1.7）。
- ⑨ 软件项目文档：成套手册“还没实现的部分保留章节，写一句固定的提示”，提示句由 ⑨ 定；定了以后在成套手册的配置里写 `checks.V01.params.allow_lines`（必要时 `checks.F12.params.exempt_lines`），样稿 tests/doc-output/fixtures/spd-manual/broken 第 25～27 行的 V01、F12 改为不报（AGENTS.md 已定事项；清点 W25）。
- ⑨ 软件项目文档：需求规格说明、设计方案、成套手册的图片和图源放在成稿所在目录的 `images/`、`diagrams/` 下（配置的 `assemble.image_base` 为 `output`），分稿放在哪里都行，不汇集；步骤里写明分稿自检加 `--image-base <成稿目录>`（doc-output 的 references/commands.md 4.2；样稿 tests/doc-output/fixtures/srs/split、design/split）。
- ⑨ 软件项目文档：需求规格说明、设计方案配置里的产品名（29 个，W01）、实现标识的扩展名（vue，W02）是否合用，复核一遍；两份配置的公共部分在 config/common.json，改公共规定改那里。
- ⑨ 软件项目文档：成套手册正文里能不能夹小图、F14（图片独占一行）定什么级别，由 ⑨ 定；现在是缺省的预警，夹在文字里的图片照样按 F07 的命名规则查。
- ⑩ 用户手册：手册写“如下图所示”（分稿模板），写作原则不用“上图”“下图”这类说法；手册配置现在不开 V06，和 ⑤ 一起定（清点 P11、C27）。
- ⑩ 用户手册：截图和图源放在成稿所在目录下（配置的 `assemble.image_base` 为 `output`），分稿放在哪里都行，不汇集；步骤里写明分稿自检加 `--image-base <成稿目录>`，没给时 F01 的说明会提示（doc-output 的 references/commands.md 4.2）。
- ⑩ 用户手册：手册正文里能不能夹小图（如按钮图标）、F14（图片独占一行）定什么级别，由 ⑩ 定；现在手册配置不写 F14，用缺省的预警，夹在文字里的图片照样按 F07 的命名规则查（images/ 下、“节号-英文短名.png”）。
- ⑩ 用户手册：F12（每节至少一张图）现在是预警，和 ⑤ 一起定级别（主会话第一阶段答复第 1 条）。
- ① 画图：清点 C38 里“构造型不写中文”一项（H40）；画图脚本里的 W06、W07、W11、W12、W14、W15。
- ① 画图：bid.json 的 `figures.definition.text_keys` 要和 ① 定的图定义格式对上；现在按 skills/doc-figures/references 下 layers/rules.md 第 6 节、composition.md、gantt.md 补到 18 个键。
- ⑤ 之后的 ⑧⑨⑩：写作原则写成后，按原则再看各文档配置该开哪些检查（如 V05、V06），在各自的配置里改。
- ⑧⑨⑩：各文档技能步骤里引用的旧脚本名、旧参数，换成 doc-output 的三个命令；SKILL.md 里写的命令例子要能照抄跑通。
- ③ 转 Visio、④ 转 Word：doc-output 的 SKILL.md 和 references/ 里留了这两个命令的位置；配置里新加的一节（如 ④ 的 `word`）先在 scripts/lib/config.py 的 DEFAULTS 和 references/config.md 的字段表里登记，没登记的键照旧报错。
- ④ 转 Word：软件项目文档三份文档共用一份版式时用 `extends`（可以是列表，按先后合并），见 references/config.md。
- 主会话：第一阶段最没把握的“图表引用的判定”还没在真实稿子上跑过；拿到旧投标书和一套软件文档后，只读地跑 `check.py --json`，看 refs 里的 uncertain 和 N06。
