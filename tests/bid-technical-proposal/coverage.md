# 投标技术方案技能的覆盖对照

逐项对照五类来源，写明每一项落在新技能的哪里；没搬的写理由。

- 新技能 `skills/bid-technical-proposal/` 里的文件只写文件名：SKILL.md，framework.md、baselines.md、requirements.md、overall.md、subsystem.md、schedule.md、writing.md、figures.md、briefs.md、checks.md（都在 references/），bid.json（config/），bid_checks.py、check_schedule.py（scripts/）。
- `bid/` 是 `ref/bid-technical-proposal/`，`sub/` 是 `ref/subsystem-design/`；共用技能写作 `<写作原则>`、`<画图>`、`<出稿工具>`，写作原则的条目写作“行文 x.y”“标题 x.y”“组织 x.y”。
- “原则”指已写进写作原则、本技能只引用不重写的；“去掉”指按 AGENTS.md 原则 6 拿掉的项目词、行业词。

## 1 placement 第 3.1 节归投标的条目

### 1.1 整条 25 条

| 条目 | 内容 | 落在 |
|---|---|---|
| M2 | 不给自己找麻烦 | writing.md 第 3 节第 2 条；schedule.md 开头一段 |
| M13 | 界面级的琐碎情形删去 | subsystem.md 4.2 第 5 条（引行文 2.6） |
| M18 | 照录要求原文，一字不改 | subsystem.md 第 1 节第 1 条；framework.md 第 5 节第 5 条（照录区）；SKILL.md 第 3 步第 4 条（组织 5.5）；检查 BD08 |
| M20 | 点名的接口照原名，概括说法落到具体接口 | subsystem.md 2.3 第 4、5 条 |
| M35 | 零设计留白 | 原则（行文 4.2）；bid.json V02；briefs.md 第 3 节第 9 条 |
| M37 | 配置驱动不算留白 | 原则（行文 4.2 后半句，交接 05 已定不再单写）；briefs.md 第 3 节第 9 条点到 |
| M47 | 主语用系统整体，不拆前后端 | requirements.md 2.2 开头；subsystem.md 2.1 第 2 条、4.2 第 4 条 |
| M65 | 不写流水账，不数框框 | requirements.md 2.1 第 2 条（不按功能清单逐条复述）；subsystem.md 2.2 第 4 条（不数框） |
| M83 | 功能小节不套通用分段标题 | subsystem.md 4.2 第 5 条；检查 BD10 |
| M85 | 3.4 的标题不带括号提示语 | framework.md 第 2 节第 1 条 |
| M92 | 两种允许的加粗 | writing.md 第 1 节“行文 9.1”一行、第 2 节第 3、4 条；bid.json M03（`allow_standalone_item_title`，perf 范围 `allow_top_level_item_bold`） |
| M94 | 三级有序编号 1. →（1）→ a. | writing.md 第 2 节第 1 条；bid.json M09 |
| M95 | （1）（2）上下各空一行 | writing.md 第 2 节第 2 条；bid.json M10、M11 |
| M96 | 不硬造空壳父项 | writing.md 第 2 节第 5 条 |
| M105 | 层次框图、部署图的配文 | overall.md 第 7 节（四步） |
| M107 | 甘特图说明只做宏观概括 | schedule.md 第 2 节第 3 条 |
| M108 | 界面图标为原型 | subsystem.md 4.3 第 2 条（3）、4.1 第 3 条；figures.md 第 4 节第 2 条；检查 BD11；bid.json 禁用词“现有界面”“系统截图” |
| M110 | 图名的后缀 | figures.md 第 4 节 |
| M116 | 截图画面上的文字 | `<画图>/references/prototype.md` 第 2 节；subsystem.md 4.3 第 2 条（1） |
| M139 | 可行性分析不做性能算术 | overall.md 第 4 节第 3 条；检查 BD06 |
| M145 | 叫“进度节点”，不叫“里程碑” | schedule.md 第 1 节：节点的称呼照招标文件或用户给的叫法，没另给时叫“招标进度节点”“项目进度节点”；“不叫里程碑”照用户的决定不再写死，检查 BD04 删去，招标文件不许用某个叫法时由项目配置加进本章的禁用词（工作包 ⑮，见第 12 节） |
| M146 | 时间按周或按月，不用“旬” | 原则（行文 5.6，工作包 ⑮ 加）；schedule.md 第 3 节第 1 条；bid.json 禁用词“上旬”“中旬”“下旬”，schedule 范围加“旬” |
| M147 | 不写假精度承诺，不设责任主体列 | schedule.md 第 2 节第 6 条；检查 BD05 |
| M148 | 计划与风险分开 | schedule.md 第 2 节第 4 条；检查 BD02 |
| M149 | 涉密现场的应急增援 | 去掉（行业内容，placement 4.17）；售后的通用几项在 framework.md 第 8 节 |

### 1.2 拆分出的投标部分 27 处，另加 M73

| 条目 | 投标的那一半 | 落在 |
|---|---|---|
| M1 | 读者是评标专家和甲方技术人员，要让他们确认三件事 | writing.md 第 3 节第 1 条；briefs.md 第 2 节第 3 条（审阅者的眼光） |
| M4 | 只承诺能履约的指标，效果用量化指标和设计余量说 | writing.md 第 3 节第 3 条（引行文 1.3） |
| M7 | 前期材料先校准 | 原则（组织 2.3）；SKILL.md 第 1 步第 1 条引组织 2.1～2.3 |
| M8 | 投标写到概要设计这一层 | writing.md 第 1 节“行文 2.1”一行；subsystem.md 第 3 节 |
| M16 | 数据写到概念一级 | subsystem.md 第 3 节、2.5 第 2 条 |
| M17 | 接口写到功能一级 | subsystem.md 第 3 节、2.3 第 6 条 |
| M19 | 甲方原词、锁定名称原样保留 | writing.md 第 3 节第 5 条；baselines.md 第 1 节第 6 项 |
| M27 | 附属小功能不拔高 | 原则（组织 3.3）；requirements.md 2.3 末段；schedule.md 第 3 节第 4 条（附属部件不单列任务） |
| M28 | 正文不写条款号和对应关系 | writing.md 第 1 节“行文 3.7”一行；subsystem.md 2.4 第 2 条；检查 BD01 |
| M30 | 标准号克制，不自造规范帽子 | framework.md 第 6 节第 3 条；schedule.md 第 3 节第 5 条；检查 BD03；GJB 等行业标准号去掉，代号由项目配置 `references.standard_codes` 追加（checks.md 第 3 节第 3 条） |
| M36 | 甲方兜底条款写在偏离表和第 5 章 | writing.md 第 3 节第 4 条 |
| M46 | 全称、简称 | writing.md 第 1 节“行文 6.1”一行；framework.md 第 6 节第 1 条；subsystem.md 2.1 第 1 条 |
| M54 | 文档叫法与界面叫法不同时对上 | subsystem.md 4.3 第 2 条（2）、第 3 条；baselines.md 第 2 节第 7 项 |
| M55 | 界面上的文字照抄、加引号 | writing.md 第 1 节“行文 6.6”一行；subsystem.md 4.3 第 3 条 |
| M62 | 段落长度 | writing.md 第 2 节第 7 条（350 字拆条目）；bid.json V08（450 字预警） |
| M63 | 先说缺了它会怎样，再说它做什么 | subsystem.md 2.1 第 1 条、4.2 第 1 条（引行文 7.3） |
| M64 | 做法和原因写在一起 | writing.md 第 1 节“行文 7.4”一行；subsystem.md 4.2 第 3 条 |
| M66 | 篇幅 | 八步删减次序：briefs.md 第 4 节第 2 条；至少两张图：subsystem.md 4.2 第 6 条、bid.json F12；“800 到 1100 字”不当规定（brief-27 第 14 条：量页数和篇幅目标由任务定，组织 8.2） |
| M68 | 导语与收束 | writing.md 第 1 节“行文 7.5”“行文 11.2”两行；subsystem.md 4.1 第 4 条（层和分区两三句） |
| M69 | 开头交代结构与读法 | writing.md 第 1 节“行文 8.1”一行；framework.md 第 6 节第 1 条；subsystem.md 4.1 第 3 条 |
| M72 | 层次框图里的名称就是各级标题 | subsystem.md 4.1 第 1 条；figures.md 第 1 节边界第 2 条；检查 BD09 |
| M73 | 标题带编号 | framework.md 第 4 节（照框架逐级写、不跳级）；bid.json `numbering` |
| M74 | 锁定原话优先 | framework.md 第 1 节；requirements.md 2.4 第 2 条（引标题 1.1） |
| M79 | 标题和名称的字数 | writing.md 第 1 节“标题 3.2”一行；requirements.md 2.4 第 2 条；schedule.md 第 2 节第 7 条；overall.md 第 1 节第 1 条 |
| M104 | 图的记号讲不讲 | writing.md 第 1 节“行文 10.6”一行；overall.md 第 7 节第 3 条 |
| M109 | 原型图的图后说明不复述画面 | subsystem.md 4.3 第 3 条 |
| M123 | 什么时候用表 | writing.md 第 1 节“行文 11.2”一行；requirements.md 第 3 节第 2 条 |
| M124 | 不做复述前文的汇总表 | overall.md 第 4、5 节开头；schedule.md 第 2 节第 7 条；bid.json T05 |

### 1.3 S 与 B 说法不同的 17 项（照 B）

| 序号 | 事项 | 落在 |
|---|---|---|
| 1 | 无序列表不用 | writing.md 第 1 节“行文 9.2”一行；bid.json M09 `unordered` |
| 2 | 加粗两种例外，没有“零加粗” | writing.md 第 2 节第 3、4 条；bid.json M03 |
| 3 | 三级有序编号 | writing.md 第 2 节第 1 条 |
| 4 | 不解释基础图例，一两句点明 | writing.md 第 1 节“行文 10.6”一行 |
| 5 | 原型图后说明回答三个设计问题 | subsystem.md 4.3 第 3 条；S 的“画面三处”是项目特有，去掉 |
| 6 | “工作台”拿掉，主语不拆前后端 | 全技能不出现“工作台”；subsystem.md 2.1 第 2 条 |
| 7 | 层次框图配文不数框 | subsystem.md 2.2 第 4 条 |
| 8 | 交代读法 | 1.1 交代全书：framework.md 第 6 节第 1 条；功能设计开头交代读法：subsystem.md 4.1 第 3 条（S 的保留项，见 1.4） |
| 9 | 照录的位置 | framework.md 第 5 节第 5 条；subsystem.md 第 1 节第 1 条 |
| 10 | 对应关系放在响应对照表或偏离表 | writing.md 第 1 节“行文 3.7”一行；subsystem.md 2.4 |
| 11 | 技术栈：招标点名的照写 | overall.md 第 2 节第 1 条；subsystem.md 第 3 节第 1 条；“Java、微服务”去掉 |
| 12 | 正文英文缩写在 1.4 查得到 | framework.md 第 6 节第 4 条 |
| 13 | 构造型 | figures.md 第 1 节边界第 1 条，取值见 `<画图>/references/component.md` |
| 14 | 默认简称 | writing.md 第 1 节“行文 6.1”一行（分系统“本工具”或“本分系统”，见第 9 节待定事项） |
| 15 | 引用章节写准确节号 | writing.md 第 1 节“行文 12.2”一行 |
| 16 | 段落长度 | writing.md 第 2 节第 7 条 |
| 17 | 实现状态词 7 个 | bid.json `words.forbid` 前 7 个；S 多的“延展”拿不准，没收；“Mermaid”在词表里 |

### 1.4 B 没说、S 的保留（9 项）

| 项 | 落在 |
|---|---|
| M13 界面级琐碎情形删去 | subsystem.md 4.2 第 5 条 |
| M17 接口一览表 | subsystem.md 2.3 第 4 条（四列，照 B） |
| M20“供某某服务调用” | subsystem.md 2.3 第 4 条（2） |
| M66 字数、图数、八步删减次序 | 图数、八步留下（见 1.2 M66）；字数不当规定 |
| M68 层和分区的导语 | subsystem.md 4.1 第 4 条 |
| M54、M55 的投标部分（S48） | subsystem.md 4.3 第 2 条（2）、第 3 条 |
| M72 标题层级写法 | subsystem.md 4.1 第 1 条；framework.md 第 4 节 |
| M108 功能部分开头交代界面图都是原型 | subsystem.md 4.1 第 3 条 |
| M110 图名的后缀 | figures.md 第 4 节第 1 条 |

## 2 交接清单里归 ⑧ 的条目

### 2.1 01-doc-figures.md

| 条目 | 落在 |
|---|---|
| 甘特图每月几周按真实周次（四处一起改） | 已改：`<画图>/scripts/gen_gantt.mjs`（缺省按真实周次）、`<画图>/references/gantt.md`、`<画图>/assets/examples/schedule-example.json`、check_schedule.py（取不到时按真实周次算，写死又不同时提醒）；schedule.md 第 3 节第 1 条、第 4 节 |
| 甘特图脚本里写死的投标约定（旬、春节、里程碑，节点缺省叫“招标进度节点”） | 工作包 ⑮ 照用户的决定去掉了禁词：甘特图脚本不再查“旬”“春节”“里程碑”和 M1～M9，`--allow-milestones` 去掉；本技能删去 BD04，“旬”和节假日照旧由本章的禁用词、BD02 和 check_schedule.py 查，写法引行文 5.6（见第 12 节）。节点的缺省称呼留在脚本里没动 |
| check_schedule.py 留在投标，表和图共用一份数据 | check_schedule.py；schedule.md 第 4 节；数据与甘特图同名放在图目录，figures.md 第 3 节 |
| 甘特图脚本不核对进度节点，出图前先跑进度数据检查 | check_schedule.py 第 3 项；schedule.md 第 4 节做法第 1～3 条；figures.md 第 3 节第 3 条 |
| 正式甘特图不画风险因素，颗粒度止于分系统 | schedule.md 第 2 节第 4 条、第 3 节第 4 条；figures.md 第 1 节表 |
| 各章配哪种图、各章的边界 | figures.md 第 1 节 |
| 总体层次框图、部署图在正文里的四步 | overall.md 第 7 节 |
| 交互图只画确实存在的服务，用正式全称 | subsystem.md 2.3 第 2 条；figures.md 第 1 节边界第 6 条 |
| 图的文件名前缀 | figures.md 第 2 节 |
| 图高不超过 850 及量法 | figures.md 第 3 节第 4 条；bid.json F08 |
| 层次框图、组成图与正文同名同构 | figures.md 第 1 节边界第 2 条；subsystem.md 4.1 第 1 条；overall.md 第 2 节末段 |
| 扫图定义 JSON 里的禁用词 | bid.json `figures.definition.text_keys` 与 F11 |
| 图片尺寸告警阈值 | bid.json F08（宽 2200，折算高 850） |
| 同名图源，`ui-` 免查；层次框图 `--split` | bid.json `figures.source.exempt_prefixes`、F04；figures.md 第 3 节第 3 条 |
| 需求章禁时序图，禁“Mermaid”“功能框”“原子框”，原型图名 | BD07；bid.json `words.forbid`；BD11 |
| 转 Visio 的时机 | SKILL.md 第 8 步；figures.md 第 3 节第 6 条 |
| 层次框图的结构两边说法相反 | 照 B 不数框：subsystem.md 2.2 第 4 条 |
| 不画“前端界面”生命线和泳道 | subsystem.md 4.4 第 2 条；figures.md 第 1 节表 |
| 层次框图流程里的“总设计” | SKILL.md 第 2 步第 2 条（就是组织者） |

### 2.2 02-doc-output.md

| 条目 | 落在 |
|---|---|
| C28 条款报幕写成本技能的检查 | BD01（见第 8 节） |
| C32 进度章检查和出进度表；GJB 标准号改由项目配置给 | BD02、BD03、BD05（BD04 工作包 ⑮ 删去）、check_schedule.py；标准代号用 `references.standard_codes`（checks.md 第 3 节第 3 条） |
| C33 可行性分析里的性能算术 | BD06 |
| C38“需求章不用时序图” | BD07 |
| C52～C55 | BD08～BD11 |
| 临时图表号用不同号段，跨分稿引用同句写分稿名；一章拆几份时章标题放清单的 `heading` | baselines.md 第 3 节第 5 条；framework.md 第 5 节第 2、3 条 |
| 改了缺省章名时改项目配置里的 `match` | checks.md 第 1 节第 3 条、第 3 节第 4 条 |
| 旧脚本名、旧参数换成出稿工具的命令和配置 | SKILL.md 第 6～9 步；checks.md 第 1 节；全技能不再出现旧脚本名 |
| “功能小节至少两张图”是 F12，取法与旧参数不同 | bid.json F12（功能设计的直接下级，连下级一起数）；subsystem.md 4.2 第 6 条写明检查按层统计、每个功能小节由审阅查；一层只配一张图、理由成立的，项目配置放行（checks.md 第 3 节第 9 条），审阅核对理由（briefs.md 第 3 节第 14 条） |
| 按原则再看该开哪些检查（如 V05、V06） | 已对过：V01～V08 都开着（V04 只在需求章），V05、V06 为错误；V09 要项目给产品名表，V10 没开（见第 9 节） |
| 步骤里的命令要能照抄跑通 | tests/bid-technical-proposal/run.py 第一、二部分 |

### 2.3 03-to-visio.md

| 条目 | 落在 |
|---|---|
| 转 Visio 的时机是文档的步骤 | SKILL.md 第 8 步（只在出 Word 之前） |
| 三条旧命令换成一条 to_visio.py，完成标准写退出码 0 | SKILL.md 第 8 步 |
| 层次框图出图加 `--split <图目录>` | SKILL.md 第 2 步第 2 条；figures.md 第 3 节第 3 条 |
| 不转的页面用 `exempt_prefixes` 管，bid.json 已是 `["ui-"]` | bid.json；SKILL.md 第 8 步 |

### 2.4 04-to-word.md

| 条目 | 落在 |
|---|---|
| 实测页数的两个脚本不搬，步骤里不写量页数 | 没搬；SKILL.md 第 1 步第 4 条（篇幅目标和怎样量由任务定，组织 8.2） |
| 转 Word 的旧命令换成 to_word.py，完成标准“退出码 0，检查通过”；改版式写项目配置的 `word` | SKILL.md 第 9 步；framework.md 第 9 节 |
| `word.unsupported` 用 warning 还是 error | 保持缺省 warning（见第 9 节） |
| 页码列的写法与 `word.page_refs` 一致 | writing.md 第 1 节“行文 12.2”一行（“详见：3.2节”） |
| 前置标题跟着标题 1 分页 | 没改，要改先与用户定（见第 9 节） |
| 交稿时告诉用户的两件事 | SKILL.md 第 10 步第 3 条（5），指向 `<出稿工具>/SKILL.md` |
| 本机没有 Word 时看不到分页 | 汇报里交代由用户在 Word 里看：SKILL.md 第 10 步第 3 条（5）指向 `<出稿工具>/SKILL.md`“Markdown 转 Word”，那里写了打开时选更新域 |
| 先转 Visio、每张都通过再转 Word；改过的图要重转 | SKILL.md 第 8 步完成标准、第 9 步“成稿改过的，从第 7 步重做” |

### 2.5 05-doc-writing-principles.md

| 条目 | 落在 |
|---|---|
| 原有行文、标题规定删去，改成引用条目号 | 全技能引用条目号，测试第一部分核对每个条目都在 |
| 原则留给文档的 18 处 | writing.md 第 1 节，逐处见本文第 4 节 |
| 行文 2.6、4.2 只管写设计时，投标照用 | subsystem.md 4.2 第 5 条；briefs.md 第 3 节第 9 条 |
| 按原则对一遍各检查 | 见 2.2 最后两行 |
| 例子离开原项目也看得懂；跑项目词检查 | 例子换成预约、签到、图书借阅这类通用业务；`check_project_words.py` 零命中 |
| M37 已在行文 4.2，不再单写 | 没单写 |
| 条目标题也照标题规定起名 | writing.md 第 2 节第 6 条 |
| 投标的格式取值（无序列表、三级编号、两种加粗、同一句、不解释图例、章末两段收束） | writing.md 第 1 节、第 2 节 |
| M1、M4 的投标一半 | writing.md 第 3 节第 1、3 条 |
| 接口表前交代各组来历 | subsystem.md 2.3 第 5 条 |
| 参考标准的行业举例拿掉 | framework.md 第 6 节第 3 条只写“只列确实依据的标准” |
| “单句 40～80 字”“超过 350 字拆条目” | 前者不留（行文 7.1 已管句子长短）；后者留在 writing.md 第 2 节第 7 条 |
| 要不要列对应关系、列在哪里 | writing.md 第 1 节“行文 3.7”一行 |
| 层和分区的导语两三句 | subsystem.md 4.1 第 4 条 |
| 对保留下来的映射表逐格反查正文 | briefs.md 第 3 节第 6 条（表） |
| 跨语言执行端两处说法一致 | overall.md 第 2 节第 1 条；subsystem.md 第 3 节第 1 条；baselines.md 第 1 节第 4 项 |

### 2.6 06-usecase-deployment.md

| 条目 | 落在 |
|---|---|
| 部署图用 `deployment` 种类画，线型一致；云上区分交付与复用、镜像仓库不画构建脚本 | figures.md 第 1 节边界第 3 条（线型照 `<画图>/references/deployment.md`，投标只写云上的两点）；SKILL.md 第 2 步第 2 条 |
| 运行节点最多两层，三层以上写进图注或拆图 | 画图的规定（`<画图>/references/deployment.md`），本技能不重写；overall.md 第 3 节第 3 条的“容器集群”写在正文里 |
| 不再用组件图的分组画部署图 | figures.md 第 1 节“总体”一行只列部署图 |

### 2.7 07-organizing.md

| 条目 | 落在 |
|---|---|
| 组织部分留给文档的十处 | 本文第 4.2 节 |
| 原有组织做法删去、引用条目号 | SKILL.md、briefs.md、baselines.md 都只写投标那一层 |
| 叫法统一：组织者、任务书、分稿、成稿；两份基线写明是组织 4.1 的底稿 | 全技能照改；baselines.md 开头 |
| 每一步写完成标准 | SKILL.md 第 1～10 步都有 |
| 子代理的模型不写 | 没写 |
| 组织 8.1 的次序落到命令上 | SKILL.md 第 7～9 步 |
| 汇报的通用几项在组织 10.1，本文档的写在技能里 | SKILL.md 第 10 步第 3 条 |
| 对哪种依据都成立 | SKILL.md“开工前”第 2 条；subsystem.md 4.3 第 1 条（画面来源由 prototype.md 管） |
| 先逐章审、合稿后再做接缝审阅 | SKILL.md 第 6、7 步；briefs.md 第 5 节 |
| 修订说明七项里留给投标的四项 | briefs.md 第 4 节；SKILL.md 第 6 步 |
| 篇幅：800 到 1100 字、两张图、八步删减次序 | 见 1.2 M66 |
| 照录的技术要求由组织者拷出，合稿时怎样保护 | SKILL.md 第 3 步第 4 条；framework.md 第 5 节第 5 条；baselines.md 第 3 节第 6 条 |
| 甲方原词白名单是全书基线的一节 | baselines.md 第 1 节第 6 项 |
| 审阅意见第四级叫“待确认” | 照组织 7.3，briefs.md 第 2、5 节不另起级别 |
| 修订交回原写作者 | SKILL.md 第 6 步第 4 条；briefs.md 第 4 节末段 |

### 2.8 11-figure-color.md

| 条目 | 落在 |
|---|---|
| 用户指明颜色时写主题文件，只写指向 | SKILL.md 第 2 步第 2 条；figures.md 第 3 节第 5 条 |
| 定义分在几个目录时每个目录一份相同的主题文件，一份文档一个主题色 | figures.md 第 3 节第 5 条 |
| 核对“主题色”那一行 | figures.md 第 3 节第 5 条；briefs.md 第 3 节第 11 条 |
| 只说了颜色名时取值，汇报写明 | SKILL.md 第 10 步第 3 条（4） |
| 逐个调用生成脚本时跳过主题文件 | figures.md 第 3 节第 3 条（gen-figure.mjs 逐个给定义文件） |
| 写死“黑白”的说法改掉 | figures.md 第 3 节第 5 条“图缺省黑白”；全技能没有“四类黑白示意图”一类说法 |

## 3 outline.md“留在各文档技能里的”

| 项 | 落在 |
|---|---|
| 按什么单位分：按章和分系统 | baselines.md 第 3 节第 4 条；SKILL.md 第 3 步第 3 条 |
| 框架里有什么：缺省七章 | framework.md 第 2、3 节 |
| 底稿的骨架：全书基线七节、设计基线七节 | baselines.md 第 1、2 节 |
| 任务书里本文档特有的部分 | briefs.md 第 1、2 节 |
| 审阅清单：投标十项与分系统九项并成一份 | briefs.md 第 3 节（13 项，三个专项在组织 7.2） |
| 本文档才有的步骤：进度章 | SKILL.md 走法“只写或修订项目实施计划”一行、第 5 步第 3 条；schedule.md |
| 修改的源头：分稿，成稿由合稿生成 | SKILL.md 第 7 步第 3 条；figures.md 第 3 节第 2 条 |

## 4 写作原则留给各文档的 29 处

### 4.1 行文、标题的 19 处

都在 writing.md 第 1 节的表里，一处一行。行文 5.6 是工作包 ⑮ 加的。

| 条目 | 投标怎样定 |
|---|---|
| 行文 2.1 写到哪一层 | 投标阶段，分系统写到概要设计：数据概念一级、接口功能一级（subsystem.md 第 3 节） |
| 行文 3.7 对应关系 | 只在各分系统的技术要求响应对照表和技术响应偏离表里列；正文、普通表格不写（BD01） |
| 行文 4.1 还没有的功能 | 投标写的都是将来交付的设计，不标状态；界面一律标为原型 |
| 行文 5.6 时间单位 | 进度按真实公历周次排，跨度很长的按月排；节假日只写在 5.2 的进度风险里，算 5.6 说的特别指定（schedule.md 第 2 节第 4 条、第 3 节第 1 条） |
| 行文 6.1 简称 | 系统的简称在 1.1 给出，叫“本系统”；分系统在它的系统定位里给出，叫“本工具”或“本分系统”；服务叫“本服务”；各名称记在全书基线第 2 节 |
| 行文 6.6 界面上的名称 | 写，照原型抄、加引号 |
| 行文 7.4 原因 | 写在同一句里；只有设计原则逐条编号列出 |
| 行文 7.5 导语 | 章一段；层和分区两三句；功能小节一两句定调 |
| 行文 8.1 交代读法 | 1.1 的末段交代全书，功能设计开头交代与层次框图的对应 |
| 行文 9.1 标记 | 只放行两种加粗和公式的 `$`、`$$` |
| 行文 9.2 项目符号 | 不用 |
| 行文 10.2 引出句 | “……如图 X-Y 所示。” |
| 行文 10.3 图片目录与空行 | 图在分稿旁的 `images/`；图注紧接图片行，不空行 |
| 行文 10.6 记号 | 不讲基础图例；特殊的记号在布局段里一两句带过 |
| 行文 11.2 对照表与收束 | 规定要有的表逐个列出（含 3.2.2 节末的服务表，overall.md 第 2 节第 2 条）；关键技术、质量特性两节末各两段收束，项目实施计划章末一段 |
| 行文 11.4 不编号的表 | 修订记录、目录、照录区里的原表 |
| 行文 12.2 引用章节 | “3.6 节系统性能设计”“第 3 章总体技术方案设计”；偏离表页码列写“详见：3.2节” |
| 标题 3.2 字数 | 章节标题 4～10 字，可放宽到 11～14；条目标题 8～14 字，可放宽到 15～16 |
| 标题 3.5 固定标签 | 功能小节不设固定分段标签（BD10）；关键技术下固定四个子节名 |

### 4.2 组织的 10 处

| 条目 | 投标怎样定 | 落在 |
|---|---|---|
| 开头一段：步骤的先后、本文档才有的步骤 | 一套 10 步；进度章另有走法；界面原型在起草前备好 | SKILL.md 走法、步骤 |
| 组织 3.1 框架里有什么 | 缺省七章，第 4 章每个分系统三节 | framework.md 第 2 节 |
| 组织 3.2 缺省框架 | 七章；独立成篇的分系统三章 | framework.md 第 2、3 节 |
| 组织 4.1 底稿 | 全书基线七节加每个分系统一份设计基线七节 | baselines.md 第 1、2 节 |
| 组织 4.5 禁用词 | 缺省词表是 bid.json 的 `words.forbid` 和两个范围加的词；追加的词记进全书基线第 6 节、写进项目配置的 `words.forbid.add`，第 2 步写 | baselines.md 第 1 节第 6 项；checks.md 第 3 节 |
| 组织 5.1 按什么单位分 | 按章和分系统，大的分系统按层再分，组织者直接派 | baselines.md 第 3 节第 4 条 |
| 组织 5.3 任务书 | 先读五样、要交三样、投标的报告项和约束 | briefs.md 第 1 节 |
| 组织 6.1 正文的源头 | 分稿；成稿由合稿生成；图改定义 | SKILL.md 第 7 步第 3 条；figures.md 第 3 节第 2 条 |
| 组织 7.1 分几份审 | 需求、总体（含性能）、进度、每个分系统各一个审阅者，第 1、6、7 章可合一个；合稿后另派一个接缝审阅 | briefs.md 第 2 节第 1 条、第 5 节 |
| 组织 7.2 审阅清单 | 13 项（投标十项与分系统九项合并，去掉已是专项的） | briefs.md 第 3 节 |

## 5 旧技能的步骤

### 5.1 bid/SKILL.md

| 原来 | 落在 |
|---|---|
| 走法路由八行 | SKILL.md 走法（照 bid-steps.md“走法”八行；“只画图、只转”一行改为直接用共用技能） |
| 参考文档表 | SKILL.md“参考” |
| 工序解耦铁律第 1 条（分章独立源） | SKILL.md 第 7 步第 3 条；组织 6.1 |
| 第 2 条（显式整合） | SKILL.md 第 7 步（assemble.py 同时统一编号） |
| 第 3 条（转 Visio 的阶段边界） | SKILL.md 第 8 步；figures.md 第 3 节第 6 条 |
| 第 1 步：框架 | SKILL.md 第 1 步第 3 条；framework.md 第 1～3 节 |
| 第 1 步：Docx 版式 | SKILL.md 第 1 步第 4 条；framework.md 第 9 节（项目配置的 `word`，替代 `docx-style.json`） |
| 第 1 步：材料分量、原词白名单 | SKILL.md 第 1 步第 1 条（组织 2.1～2.3）；writing.md 第 3 节第 5 条 |
| 第 1 步：工作目录 | SKILL.md 第 1 步第 6 条 |
| 第 1 步：图表编号风格 | framework.md 第 9 节第 3 条 |
| 第 2 步：全书基线 | SKILL.md 第 2 步第 1 条；baselines.md 第 1 节 |
| 第 2 步：核心总图 | SKILL.md 第 2 步第 2 条 |
| 第 2 步：呈报确认 | SKILL.md 第 2 步第 3 条（组织 3.4） |
| 第 3 步：各章起草（五类） | SKILL.md 第 5 步第 1 条；requirements.md、overall.md、subsystem.md、schedule.md、framework.md 第 6～8 节 |
| 第 3 步：先写首个分系统定调 | SKILL.md 第 5 步第 2 条（组织 3.5） |
| 第 3 步：并行纪律、按前缀自检、目视核验 PNG | briefs.md 第 1 节；figures.md 第 2 节、第 3 节第 3、4 条 |
| 第 4 步：单章重编与检查 | SKILL.md 第 6 步第 1 条（只交一章时才编号：一份分稿的用 renumber.py，几份分稿的写本章的合稿清单合成后一次编号，见第 9 节） |
| 第 4 步：一文档一专审 | SKILL.md 第 6 步第 2 条；briefs.md 第 2 节 |
| 第 4 步：裁决回改 | SKILL.md 第 6 步第 3、4 条 |
| 第 5 步：清单、合稿、汇集、统一编号、引用核对 | SKILL.md 第 7 步第 1 条；framework.md 第 5 节 |
| 第 5 步：全书检查、接缝终审 | SKILL.md 第 7 步第 1、3 条；briefs.md 第 5 节 |
| 第 6 步：转 Visio | SKILL.md 第 8 步 |
| 第 7 步：转 Word 及版式细节 | SKILL.md 第 9 步；版式细节由出稿工具的缺省版式和 bid.json `word` 定（framework.md 第 9 节） |
| 第 8 步：清洁收尾（未用、无自检清单和路径） | SKILL.md 第 10 步第 1 条；bid.json V03、M12 |
| 第 8 步：汇报五项 | SKILL.md 第 10 步第 3 条（组织 10.1 加五样） |
| 用户看过提意见时 | SKILL.md“用户提意见时”（组织 9.1～9.3） |
| 脚本速查及其后五节 | 共用技能：`<画图>` 的出图脚本，`<出稿工具>` 的五个命令；投标自己的 check_schedule.py 见 schedule.md 第 4 节 |

### 5.2 sub/SKILL.md

| 原来 | 落在 |
|---|---|
| 走法五行 | SKILL.md 走法“只写一个或几个分系统，独立成篇”“独立审阅已有的一章”“独立审阅已有的全书”“用户提意见”几行和表后一段（不从第 1 步走起时先接手已有的配置、基线和图的定义）；只画图走画图技能 |
| 各篇 | SKILL.md“参考” |
| 子代理（模型、并行） | 组织 1.1、5.6；不写模型名 |
| 第 1 步：范围、框架、九件事落到框架 | SKILL.md 第 1 步；subsystem.md 第 1 节（目录落位表）；九件事按 bid-steps.md 改为四个基础小节加“需要时再加”（subsystem.md 2.5） |
| 第 1 步：用户的规定、技术路线 | SKILL.md 第 1 步第 4 条 |
| 第 1 步：有没有现成系统 | SKILL.md“开工前”第 2 条；第 4 步（问用户缺的画面怎样办） |
| 第 1 步：先写一个交用户看 | SKILL.md 第 5 步第 2 条 |
| 第 2 步：层次框图交用户定稿，HTML 与 PNG 同名进图目录 | SKILL.md 第 2 步；figures.md 第 3 节第 3 条 |
| 第 3 步：设计基线 | SKILL.md 第 3 步第 2 条；baselines.md 第 2 节 |
| 第 4 步：大纲到功能小节、逐句指派、号段、原文由组织者拷 | SKILL.md 第 3 步；baselines.md 第 3 节 |
| 第 5 步：界面原型 | SKILL.md 第 4 步；subsystem.md 4.3 |
| 第 6 步：起草 | SKILL.md 第 5 步；briefs.md 第 1 节 |
| 第 7 步：合稿与检查（重编、check-doc、实测页数、英文词） | 合稿与检查：SKILL.md 第 7 步；实测页数不搬；英文词由检查和审阅清单第 9 条管 |
| 第 8 步：审阅、裁决、修订说明七项、修订交回 | SKILL.md 第 6 步；briefs.md 第 2～4 节 |
| 第 9 步：定稿、未用、存底稿、汇报 | SKILL.md 第 10 步 |
| 用户看过提意见时 | SKILL.md“用户提意见时” |
| 脚本 | 见第 7 节 |

### 5.3 十步各取了什么

| 新的步骤 | 取自 bid | 取自 sub |
|---|---|---|
| 1 定范围、框架、版式与材料 | 第 1 步：框架、版式、材料分量、工作目录 | 第 1 步：每个分系统对应的条款、用户的规定 |
| 2 全书基线与总图 | 第 2 步：全书基线、核心总图、停下确认 | 第 2 步：层次框图交用户定稿、HTML 与 PNG 同名 |
| 3 大纲、设计基线与分工 | 第 2 步的分工表 | 第 3、4 步：设计基线，大纲写到功能小节，逐句指派，号段，原文由组织者拷 |
| 4 界面原型 | 第 3 步里“精选 3～6 张” | 第 5 步：起草前备好画面和截图清单 |
| 5 分章起草与配图 | 第 3 步：各章各守规定，先写首个分系统 | 第 6 步：照任务书起草，交回清单 |
| 6 单章检查、审阅、裁决、修订 | 第 4 步：单章检查、一文档一专审、裁决 | 第 8 步：修订说明七项（留四项）、修订交回原写作者 |
| 7 全书合稿 | 第 5 步：清单、合稿、统一编号、全书检查、接缝终审 | 第 7 步：草稿是源头，问题回草稿改再合 |
| 8 转 Visio | 第 6 步 | 无 |
| 9 转 Word | 第 7 步 | 无 |
| 10 收尾与汇报 | 第 8 步：未用、汇报、Word 和 Visio 提醒 | 第 9 步：存好工作底稿，规模数 |

## 6 旧技能的参考文件

### 6.1 bid/references/

| 文件与节 | 落在 |
|---|---|
| assembly-and-word.md 一 分章整合 | framework.md 第 5 节；SKILL.md 第 7 步；命令和清单字段在 `<出稿工具>/references/commands.md` |
| assembly-and-word.md 二 转 Word | SKILL.md 第 9 步；framework.md 第 9 节；版式字段在 `<出稿工具>/references/config.md` 3.12 |
| chapter-overall-and-perf.md 一 总体六节 | overall.md 第 1～6 节 |
| chapter-overall-and-perf.md 二 四步固定节奏 | overall.md 第 7 节 |
| chapter-requirements.md 一 站位与材料 | requirements.md 第 1 节；材料校准归组织 2.3 |
| chapter-requirements.md 二 四节演绎 | requirements.md 第 2 节 |
| chapter-requirements.md 三 方法论导语与零汇总表 | requirements.md 第 3 节；bid.json 需求章范围（V04 与禁用词） |
| chapter-schedule.md 一 前置澄清与双轨节点 | schedule.md 第 1 节 |
| chapter-schedule.md 二 结构与内容边界 | schedule.md 第 2 节 |
| chapter-schedule.md 三 粒度、标准克制、工程逻辑 | schedule.md 第 3 节 |
| chapter-schedule.md 四 单源 JSON 与工序 | schedule.md 第 4 节 |
| chapter-schedule.md 五 七项盲审清单 | schedule.md 第 5 节 |
| chapter-subsystem.md 一 内部结构与框架适配 | subsystem.md 第 1 节 |
| chapter-subsystem.md 二 五大核心要素 | subsystem.md 第 2 节（基础四小节）、第 3 节 |
| chapter-subsystem.md 三 原型与 UML 配图 | subsystem.md 4.3、4.4；figures.md 第 1 节 |
| chapter-subsystem.md 四 标杆写法要点 | subsystem.md 4.5 样例 |
| diagrams-and-visio.md 一 选图与各章边界 | figures.md 第 1 节 |
| diagrams-and-visio.md 二 逻辑与语义质量 | figures.md 第 1 节边界第 4～6 条；briefs.md 第 3 节第 11 条；各种图的画法在画图技能（评审、校验的分支见 `<画图>/references/activity.md`） |
| diagrams-and-visio.md 三 绘图引擎用法 | 画图技能；figures.md 第 3 节只写投标的命令和放法 |
| diagrams-and-visio.md 四 转 Visio | SKILL.md 第 8 步；出稿工具 |
| framework-and-defaults.md 一 框架确定规则与缺省框架 | framework.md 第 1～4 节 |
| framework-and-defaults.md 二 Docx 格式确定规则 | framework.md 第 9 节 |
| framework-and-defaults.md 三 第 1、5、6、7 章要点 | framework.md 第 6～8 节；第 5 章在 schedule.md；参考标准的行业举例去掉 |
| subagents-and-audit.md 一 全书基线骨架 | baselines.md 第 1 节 |
| subagents-and-audit.md 二 并行协作与一文档一专审 | 原则（组织 5.x、7.1）；briefs.md 第 2 节第 1 条 |
| subagents-and-audit.md 三 写作者提示词模板 | briefs.md 第 1 节（通用部分在组织 5.3） |
| subagents-and-audit.md 四 盲审模板与十项接缝清单 | briefs.md 第 2、3、5 节 |
| writing-and-guardrails.md 一 1 技术选型真实 | overall.md 第 2 节第 1 条；subsystem.md 第 3 节第 1 条；briefs.md 第 3 节第 9 条 |
| 一 2 零留白与配置驱动 | 原则（行文 4.2）；bid.json V02 |
| 一 3 概要设计粒度 | 原则（行文 2.1～2.6）；subsystem.md 第 3 节 |
| 一 4 平实直白命名 | 原则（标题 1.x～5.x）；writing.md 第 1 节“标题 3.2”一行、第 2 节第 6 条 |
| 一 5 公式、参数出处、客观防自伤 | 原则（行文 9.4、13.1～13.4，M08）；overall.md 第 6 节；writing.md 第 3 节第 3 条 |
| 二 1 公文三级编号、独立短标题、性能原文段 | writing.md 第 2 节；overall.md 第 6 节第 1 条；bid.json M03、M09、M10、M11 |
| 二 2 纯文本、标准克制、独立成文、元话语、文末清洁 | 原则（行文 9.1、3.8、3.7、8.2、8.3）；writing.md 第 1 节；bid.json V03、V05、M12；BD01、BD03 |
| 二 3 图四件套、表、编号引用 | 原则（行文第 10、11、12 组）；writing.md 第 1 节 10.2、10.3、11.2、11.4、12.2 各行 |
| 二 4 平实书面语与禁词 | 原则（行文第 5 组）；bid.json `words.forbid` |
| 二 5 标题命名（三段光谱、八类问题、七条正名法） | 原则（标题部分）；字数取值 writing.md 第 1 节；关键技术四个固定子节名 overall.md 第 4 节；“六性”去掉，改“质量特性”（framework.md 第 2 节第 2 条） |

### 6.2 sub/references/

| 文件 | 落在 |
|---|---|
| baseline.md | baselines.md 第 2 节（骨架七节和各节写法） |
| brief-reviewer.md | briefs.md 第 2、3 节；“拿不准”改为组织 7.3 的“待确认” |
| brief-writer.md | briefs.md 第 1 节 |
| describe.md 一 九件事 | subsystem.md 第 2 节（基础四小节）和 2.5（需要时再加：设计原则、数据设计、内部结构、典型场景） |
| describe.md 二 写到多细 | subsystem.md 第 3 节；“Java、微服务”去掉 |
| describe.md 三 功能小节怎么写 | subsystem.md 4.2；字数不当规定 |
| describe.md 四 样例 | subsystem.md 4.5（换成预约改期） |
| figure-definition.md | 画图技能（`<画图>/references/uml.md` 和各种图的文件） |
| figures.md 1～5 节 | 画图技能；投标的选图、边界、尺寸在 figures.md 第 1、3 节 |
| figures.md 6 怎样画出来 | figures.md 第 3 节 |
| prototype.md | `<画图>/references/prototype.md`；投标的三条在 subsystem.md 4.3 |
| writing.md 1 格式 | 照 B：writing.md 第 2 节（S 的无序列表、零加粗不用） |
| writing.md 2 表 | 原则（行文第 11 组）；接口表 subsystem.md 2.3 |
| writing.md 3 图 | 原则（行文第 10 组）；writing.md 第 1 节；图名后缀 figures.md 第 4 节 |
| writing.md 4 编号与引用 | 原则（行文第 12 组）；writing.md 第 1 节“行文 12.2”一行；framework.md 第 4 节 |
| writing.md 5 称谓与术语 | writing.md 第 1 节“行文 6.1”一行；“工作台”去掉 |

## 7 旧脚本与资源

| 原来 | 落在 |
|---|---|
| bid/scripts/assembly/assemble_bid.py | `<出稿工具>/scripts/assemble.py`；SKILL.md 第 7 步 |
| bid/scripts/assembly/renumber_all.py | `<出稿工具>/scripts/renumber.py`（合稿时由 assemble.py 统一编号）；SKILL.md 第 6 步第 1 条 |
| bid/scripts/assembly/check_bid.py | 共用部分：`<出稿工具>/scripts/check.py` 加 bid.json；投标专有部分：bid_checks.py（BD01～BD03、BD05～BD11，见第 8 节） |
| bid/scripts/figure/（gen-figure、render-figures、gen-layers、check-layers、gen-composition、lib） | `<画图>/scripts/`；figures.md 第 3 节 |
| bid/scripts/schedule/check_schedule.py | check_schedule.py（规则改由配置取，见第 8 节） |
| bid/scripts/schedule/gen_gantt.mjs | `<画图>/scripts/gen_gantt.mjs`（每月几周改为真实周次） |
| bid/scripts/visio/（export-html-to-svg、html_to_vsdx、check_vsdx、vsdx_writer、模板） | `<画图>` 的压平脚本和 `<出稿工具>/scripts/to_visio.py`；SKILL.md 第 8 步 |
| bid/scripts/word/（build_docx、check_docx、math_to_omml） | `<出稿工具>/scripts/to_word.py`；SKILL.md 第 9 步 |
| bid/assets/default-docx-style.json | 出稿工具的缺省版式加 bid.json `word` 一节；项目的改动写项目配置（framework.md 第 9 节） |
| bid/assets/examples/（7 个） | `<画图>/assets/examples/`；进度数据样例 schedule.md 第 4 节指向 |
| sub/scripts/renumber-captions.py | `<出稿工具>/scripts/renumber.py` |
| sub/scripts/check-doc.py | check.py 加 bid.json；照抄、层次框图、功能小节、原型图名四组成了 BD08～BD11 |
| sub/scripts/gen-figure.mjs、render-figures.mjs、lib | `<画图>/scripts/` |
| sub/scripts/md-to-html.py、html-to-pdf.mjs | 不搬：量页数不进技能（bid-steps.md“用户定的”第 3 条） |
| sub/assets/examples/ | `<画图>/assets/examples/` |

## 8 检查：旧查什么、新查什么

共用的检查项（加粗、列表、图注、编号、禁用词等）的新旧对应在 `tests/doc-output/compare/differences.md` 和 `tests/doc-output/traceability.md`；这里只列交接 02 归 ⑧ 的几组。

| 新 | 旧（清点号） | 旧查什么 | 新查什么 | 有意的差别 |
|---|---|---|---|---|
| BD01 | C28（H26，check_bid.py:84-87） | 正文里的条款报幕说法：“技术要求第……”“满足第……”“响应第……”“依据条款”“对应技术要求”“（对应 3.2…” | 认条款号连同它前后的说法，如“符合《技术要求》第 3.2 条”“（对应 3.2.1）”“满足 3.2.1 的要求”；没有号的说法不报；“招标文件第 3 章”这类整章的出处不报；表格行不查（对照表、偏离表在表里）；按字面认 | 没有号的“对应技术要求”“依据条款”不再报；多认书名号、“符合”“对应”后面的条款号（差别写在 differences.md“样稿上没有触发的有意差别”） |
| BD02 | C32（check_bid.py 进度章，H37 风险节名） | 进度安排里写春节、假期 | 加查“国庆”“节假日”；风险节（节名含“风险控制”“风险与应对”）放行；按字面认 | 多认“国庆”“节假日” |
| BD03 | C32（H22） | 进度章的 GJB、GB/T 标准号 | 标准代号取 `references.standard_codes`，缺省国家标准和国际标准，行业代号由项目配置追加 | GJB 不再写死；每行只报一次 |
| （BD04，已删） | C32（H23、H45） | 里程碑、M1～M9；`--allow-milestones` 放行 | 不查（工作包 ⑮ 照用户的决定删去）：招标文件不许用某个叫法时，项目配置把它加进项目实施计划章的禁用词，正文报 V01、进度数据报 F11 和 check_schedule.py | 旧的预警没有对应的检查（`tests/doc-output/compare/differences.md`“样稿上没有触发的有意差别”） |
| BD05 | C32（H24） | 假精度说法 | 同一组说法 | 每行只报一次 |
| BD06 | C33（H27、H35） | 可行性分析节里的性能算术词 | 只查真正的可行性分析小节：标题含“可行性分析”的小节下面另有这样的小节时，只查下面那些；节名含“性能”的不查；认“余量”“裕度”；按字面认 | ms、MB、GB 加了前后界；“关键技术实现方案与可行性分析”不再整节都查；“余量”“裕度”替代“安全余量”“倍以上裕度” |
| BD07 | C38（H39） | 需求章的图用了 sequence 定义 | 同 | 无 |
| BD08 | C52（D01、D02，check-doc.py） | 技术要求一章与原文逐字相同，参数 `--req-file`、`--req-section` | 同；参数写在项目配置的 `params.copies`，可以一次核对几个分系统；从文件第一行找起；框架里没有照抄原文的小节时不配参数、不查；独立成篇的几份文档各用继承共用配置的自己的项目配置 | 命令行参数改为项目配置 |
| BD09 | C53（D03～D05） | 功能章的标题与层次框图逐级对照，含编号 | 只取带编号的标题，比标题文字、级别和次序，不比编号的数字；不编号的主题小标题不算，功能标题丢了编号报缺；侧栏不设标题；次序可设自下而上或自上而下；级别超过六级时报出；从文件第一行找起；带 `--part` 时只核对写到的层，没有功能设计标题、从某一层写起的分稿按名称认出是哪几层 | 不比编号的数字、侧栏不算；分稿只核对写到的层，没写到的留给合稿后的检查和交一章时的 `--only BD09` |
| BD10 | C54（D06、D21） | 功能小节用了通用分段标题 | 同 | 无 |
| BD11 | C55（D12，P16） | 原型图名以“（原型）”结尾 | 同，按 `ui-` 前缀认原型 | 无 |
| check_schedule.py | C32 里出进度表的部分，B26～B29 | 进度数据：时间轴、阶段与任务、节点、依赖、禁词；出表；`--doc` 比对 | 同；每月几周缺省按真实周次；任务的 scope、deliverable 必写，起止时间和阶段的范围、交付成果没写时由脚本推出（schedule.md 第 4 节）；节点的 month、short_month 都与时槽的月核对；印在图上的 node_label 也查用词；`--doc` 查表头正是五列、每行五格、每一格；有错误时不出表；禁词、放行词、节假日、标准代号都取自 bid.json 和项目配置（`--project`）；按月排时统计写“几个月（按月）” | 真实周次；不单查“里程碑”和 M1～M9，`--allow-milestones` 去掉（工作包 ⑮）；文档里写节假日改由 BD02 查；time_range 不再必写；不出“（补上……）”的占位；旧的 `--doc` 跳过数据里空的格、不查表头和多出的列 |

没搬的：旧 check-doc.py 打印每个功能小节字数、图数的统计（篇幅由任务定，`check.py --stats` 有全文统计）；“功能小节至少一张原型”（照 B，每个分系统 3～6 张，由审阅查）。

## 9 留给主会话的事

都写在 `work/handover/08-bid-technical-proposal.md`，标注照那里的说法：

1. 分系统的默认简称：placement 4.6 的 B 是“本工具”，本技能写“本工具”或“本分系统”，样稿用“本分系统”（执行者定，主会话认可）。
2. 甘特图脚本里写死的投标约定留在画图还是挪进配置（交接 01）：工作包 ⑮ 照用户的决定去掉了禁词（见第 12 节），节点的缺省称呼没动。
3. `word.unsupported` 保持 warning；“目录”跟着标题 1 分页没改（交接 04）（执行者定，主会话认可）。
4. V10（实现标识）没开：旧检查不查，开了会把产品名的大小写混写报出来（执行者定，主会话认可）。
5. 写全书时分稿不各自统一编号，只交一章时才编（bid-steps.md 写的是“每份分稿各自统一编号”）（执行者定，主会话认可）。
6. 审计后修订时定的：独立成篇各用自己的项目配置、3.2.2 的服务表必写、功能小节按内容配图（主会话定）；阶段没写的格怎样填、BD09 按层算“写到”、只交一章时另跑 `--only BD09`、BD01 的取舍、样稿第 3 章的办法（执行者定）。

## 10 汇总

| 来源 | 项数 | 有着落 | 不搬（理由已写） |
|---|---|---|---|
| placement 3.1 整条 | 25 | 24 | 1（M149 行业内容） |
| placement 3.1 拆分出的部分，另加 M73 | 28 | 28 | 0（M66 的字数一半不当规定） |
| S 与 B 不同 | 17 | 17 | 0 |
| B 没说、S 的保留 | 9 | 9 | 0 |
| 交接 01、02、03、04、05、06、07、11 | 82 | 82 | 0（其中 4 项报主会话定） |
| outline.md 留给文档技能 | 7 | 7 | 0 |
| 写作原则留给各文档 | 29 | 29 | 0（行文 5.6 是工作包 ⑮ 加的） |
| bid/SKILL.md 各段 | 27 | 27 | 0 |
| sub/SKILL.md 各段 | 17 | 16 | 1（实测页数） |
| bid、sub 参考文件各节 | 53 | 53 | 0 |
| 旧脚本与资源 | 15 | 14 | 1（实测页数的两个脚本） |
| 归 ⑧ 的检查 | 12 | 11 | 1（BD04，工作包 ⑮ 照用户的决定删去） |

## 11 照试写记录改的（工作包 ⑭）

试写小样在 `trial/`，记录逐条的处理写在 `trial/试写记录.md` 末尾的“处理结果”。这里按任务书的 37 条列去处；“记录 N”是试写记录的条号。

### 11.1 脚本和配置

| 条 | 记录 | 落在 | 测试 |
|---|---|---|---|
| 1 同名标题时 `_target` 取哪一处 | 46 | bid_checks.py `_target`、`_children`；checks.md 第 2 节 BD08、BD09 参数后一段 | run.py 四：同名照样找对；同名又认不出时报出各处的行 |
| 2 缺省禁用词“门禁”换成“质量门禁” | 2 | bid.json `scopes.requirements.words` | run.py 四：“门禁设备”不报、“质量门禁”报；三：小样的项目配置不再放行 |
| 3 BD12 对照表对照原文 | 33 | bid_checks.py `check_response_table`；bid.json BD12；checks.md 第 2 节；subsystem.md 2.4 第 3 条；SKILL.md 第 3 步第 4 条；`tests/doc-output/compare/configs/` 两份叠加配置关掉 | run.py 四：多列全系统条款、漏一句、一句只剩前半句或后半句都报 |
| 4 进度数据的三个字段和任务上的 `node` | 16 | check_schedule.py（去掉 `slot_labels`、`allow_non_critical_node`，`node` 对不上报错）；schedule.md 第 4 节 | run.py 四：`node` 写错报错，`allow_overlap` 不再提醒 |
| 5 打开 R03（`prefix`） | 40 | bid.json R03；checks.md 第 1 节第 6 条；writing.md 第 1 节“行文 12.2”；叠加配置关掉 | run.py 四：章名、节名写错报，只写节号不报 |
| 6 成对说法写进 `words.order_pairs` | 27 | checks.md 第 3 节第 1 条（连同例子）；baselines.md 第 1 节第 5 条 | run.py 四：冒号接同一对不报，写反了报 |

### 11.2 说法对不上的

| 条 | 记录 | 落在 |
|---|---|---|
| 7 全系统要求在哪里承接 | 21 | writing.md 第 1 节“行文 3.7”；subsystem.md 2.4 第 2 条 |
| 8 总体层次框图与分系统图的分工 | 9、48 | overall.md 第 2 节第 2 条；subsystem.md 2.2 第 1 条；figures.md 第 1 节第 2 条 |
| 9 对着相邻分系统核对接口输出 | 32 | baselines.md 第 2 节第 5 条；briefs.md 第 2 节第 2 条 |
| 10 接缝审阅 | 47 | briefs.md 第 5 节 |
| 11 引用别的分稿写临时号 | 49 | briefs.md 第 1 节第 5 条、第 4 节 |
| 12 任务书里不带组织的条目号 | 39 | briefs.md 开头、第 1 节第 2 条（5）、第 3 节开头、第 4 节第 2 条 |
| 13 引用别章的图表只写图表号 | 29 | writing.md 第 1 节“行文 12.2” |
| 14 属于整节的内容放在节首 | 25 | writing.md 第 1 节“行文 7.5”“行文 11.2”；overall.md 第 2 节第 2 条、第 4 节开头、第 5 节第 1 条；schedule.md 第 2 节（章首导语、第 7 条） |
| 15 不停时先写一个、审阅分批 | 7、20 | SKILL.md 第 5 步第 2 条、第 6 步第 2 条 |
| 16 定稿的总图审出问题时 | 38 | SKILL.md 第 6 步第 3 条 |

### 11.3 说不清的

| 条 | 记录 | 落在 |
|---|---|---|
| 17 没有标准时的 1.3 | 4 | framework.md 第 6 节第 3 条 |
| 18 质量特性设计的节名 | 5 | framework.md 第 2 节第 2 条 |
| 19 几章交给同一个写作者 | 6 | baselines.md 第 3 节第 4 条 |
| 20 界面原型的张数 | 10 | subsystem.md 4.3 第 1 条；SKILL.md 第 4 步；baselines.md 第 3 节第 2 条；figures.md 第 1 节 |
| 21 画面说法的对应由谁记 | 12 | subsystem.md 4.3 第 2 条（2） |
| 22 术语表、先用后讲、1.2 的章节号 | 17 | framework.md 第 6 节第 2、4 条 |
| 23 子节号按节名说；黑盒不标构造型 | 18 | requirements.md 2.1～2.3、2.4 第 1 条；baselines.md 第 1 节第 3 条；briefs.md 第 5 节第 3 项；figures.md 第 1 节第 1 条 |
| 24 缺省框架的名称照用 | 22 | writing.md 第 3 节第 5 条 |
| 25 运行环境写一处；不重叠只论证一次 | 23 | requirements.md 2.2 第 2 条、第 3 节第 1 条 |
| 26 条目标题字数只管上限 | 24 | writing.md 第 1 节“标题 3.2 字数” |
| 27 对照表列举项、分号、对应小节 | 28 | subsystem.md 2.4 第 1 条 |
| 28 “（N）”之后不接游离段 | 30 | writing.md 第 2 节第 2 条 |
| 29 分系统里一件事只讲一处；共用约定；未知的外部接口名 | 35、42 | subsystem.md 2.1 第 2 条、2.3 第 3 条和第 4 条（3）、第 3 节第 3 条、4.1 第 4 条；overall.md 第 2 节第 2 条；writing.md 第 1 节“行文 7.5” |
| 30 设计原则的编号；可行性分析不套骨架 | 37 | writing.md 第 1 节“行文 7.4”；overall.md 第 4 节第 3 条 |
| 31 “供某某调用”“向某某下发” | 41 | subsystem.md 2.3 第 4 条（2）；baselines.md 第 2 节第 5 条 |
| 32 协同活动图的泳道、拆图 | 36、45 | overall.md 第 2 节第 3 条 |
| 33 系统定位不限段数；三个数 | 50 | subsystem.md 2.1；writing.md 第 2 节第 7 条 |
| 34 收尾挪的是哪个图目录 | 51 | SKILL.md 第 10 步第 1 条 |
| 35 WBS 收进术语表 | 15 | schedule.md 第 2 节第 3 条 |
| 36 总图的文件名不带短名 | 26 | figures.md 第 2 节、第 3 节第 3 条 |
| 37 原型的颜色、截图宽度指向共用技能 | 13、14 | subsystem.md 4.3 第 2 条 |

另跟着共用技能改的：subsystem.md 4.3 第 2 条里 prototype.md 第 2 节的节名“画面上的文字”改成“画面上的内容”。

### 11.4 样稿和小样

- 样稿 `sample/`：照 R03 改了第 1 章读法一段、第 2 章两处“2.1.1 节”、4.1.2.2 的“4.1.3 节”；部署图 `deploy-c3-local` 改名 `deploy-c3`，定义里的执行环境改写 `executionEnvironment`；借阅分系统的对照表补上第（3）条整句的一行；第 5 章章末一段挪进导语；进度数据去掉 `end_month`。`sample/expected/` 由 `run.py --update` 改写。
- 小样 `trial/`：照新规定改的地方见“处理结果”（审计后又改了两处：2.3.3 的两个半句合回整句；两个服务共用的接口约定挪进 3.2.2.3、两处系统定位删去逐项的接口）；删去能重新生成的 HTML、PNG 和 `交付/vsdx/`；`交付/` 由 `run.py --update` 生成；原型截图脚本按自己的位置找画图技能，也可以用 `--shot` 指明。
- `run.py`：第三部分“试写小样”从出图重跑到转 Word；第四部分加了用试写原话的一组正反例；`--trial run/only/skip` 开关；样稿和小样自检部署图的关键字是 `deploy-`。

## 12 去掉写死的禁词（工作包 ⑮）

用户定：“里程碑”是项目特例，技能里不禁，M1～M9 一起；“旬”“春节”从甘特图脚本里去掉，写作原则加一条“优先以月、周、日为单位，除非特殊指定不用旬、春节等非书面语”（行文 5.6）。画图一侧的改动记在 `tests/doc-figures/run.mjs` 的改动 18。

| 改了什么 | 落在 |
|---|---|
| 删去 BD04（别的检查号不变） | bid_checks.py（连同认“里程碑”、M1～M9 的正则）；bid.json `scopes.schedule.checks`；checks.md 第 2 节的表（十二项变十一项）；check_schedule.py 的规则和文件头；schedule.md 第 4 节的检查第 5 项、步骤 3 |
| 节点的称呼不靠检查 | schedule.md 第 1 节的表：照招标文件或用户给的叫法，没另给时用两个缺省称呼；表后一段：招标文件不许用某个叫法时，项目配置把它加进本章的禁用词，写法 `"scopes": {"schedule": {"words": {"forbid": {"add": ["里程碑"]}}}}`，分稿和成稿的检查、进度数据的检查都报。checks.md 第 3 节第 5 条改成指向这一段，条号不变（第 6～9 条别处有引用） |
| 图定义查用词的键加 `display_id`（审计后） | bid.json `figures.definition.text_keys`，`_text_keys` 的说明写明这些键放的是印在图上的文字。进度节点的显示名印在菱形旁、图例、说明栏三处，原来不在这张表里，项目配置禁了“里程碑”、节点的显示名写“里程碑 1”时分稿的检查不报。`id` 不加：别的图拿它作内部标识；节点没写 `display_id`、图上印 `id` 的，由 check_schedule.py 报 |
| 引行文 5.6 | writing.md 第 1 节的表加“行文 5.6 时间单位”一行；schedule.md 第 2 节第 4 条（5.2 里写节假日算 5.6 说的特别指定）、第 3 节第 1 条 |
| 照旧的 | 本章禁用词“旬”，全局禁用词“上旬”“中旬”“下旬”；BD02 和 check_schedule.py 查节假日；节点的缺省称呼、`node_source`、`node_label` |
| 小样 | `trial/工作/任务书/写作者-甲乙丙己.md` 去掉“里程碑（BD04）”一句；成稿不变 |

run.py 跟着改的：

- 第一部分：注册的检查号是 BD01～BD03、BD05～BD12。
- 第四部分，分稿的检查：正文写“里程碑（M1、M2）”，项目配置没有禁它时一项也不报，禁了报 V01；甘特图的进度数据把 `node_label` 写成“里程碑”、把一个节点的 `display_id` 写成“里程碑 1”，各试一次，没禁时不报，禁了报 F11，报在改的那个键上；正文写“3 月上旬”报 V01。
- 第四部分，完全不给项目配置（审计后补）：分稿和成稿的正文写“里程碑（M1、M2）”，两份进度数据（分稿的、成稿收进 images/ 的）的 `node_label` 写“里程碑”、节点写 M1、交付成果写“对应里程碑 M1”，分稿、成稿的检查都一项不报，进度数据的检查通过、不报。检查跳过 M11：不给项目配置就没有 Pandoc 的桩程序。
- 第四部分，成稿的检查（审计后补）：同样的改动，项目配置禁了“里程碑”，不带 `--part` 的成稿检查正文报 V01、进度数据报 F11，退出码 1。
- 第四部分，进度数据的检查：任务名写“旬”报；交付成果、`node_label` 写“里程碑”，没禁时通过、输出里没有“里程碑”，禁了报在对应的字段上。原来“写里程碑报 BD04”“关掉 BD04 放行”的几条换成这些。
- 第四部分，“里程碑”的路径：节点叫“里程碑”、编号写 M1、交付成果写“对应里程碑 M1”，照常的项目配置下检查数据、出表、出甘特图都通过；出甘特图带 `--allow-milestones` 时按未知选项报错，退出码 2。
