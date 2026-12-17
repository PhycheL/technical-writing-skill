# “长文档怎样组织写作”提纲

写作原则的第三部分。只有组织整份文档的人读；要写作者照做的，由组织者写进任务书。

状态：用户已确认（2026-12-17）。第 33 条照用户的意见改过：量页数不进技能。

## 来源

主会话对照了五个技能里讲步骤和分工的 14 个文件：

- 五个技能的 SKILL.md。
- bid：references/subagents-and-audit.md、framework-and-defaults.md、assembly-and-word.md。
- sub：references/baseline.md、brief-writer.md、brief-reviewer.md。
- um：references/brief-template.md。
- layer：references/brief-draft.md、brief-inventory.md。

简称：bid 是 bid-technical-proposal，sub 是 subsystem-design，spd 是 software-project-docs，um 是 user-manual，layer 是 layer-diagram。路径都在 `ref/` 下。

标“已有”的 7 条，是 `work/expression-inventory/placement.md` 第 2 节第三部分原来就有的，条目号是那里的 M 号。

## 提纲（38 条）

### 1 谁来组织

1. 一份文档一个组织者：定框架、定共用的口径、分工、裁决、合稿、汇报都由他做；起草和审阅交给子代理。（bid SKILL.md:8；sub SKILL.md:8；um SKILL.md:8；layer SKILL.md:8）
2. 每一步写明做到什么算完，做到了才进下一步。（五个技能的每一步都有“完成标准”）

### 2 依据与材料

3. 每份材料先定分量：哪份是唯一的依据，哪些只学写法，哪些只借结构，哪些只作背景，哪些不用。（um SKILL.md:14-27；bid SKILL.md:55-58）
4. 依据里的条目先编号，后面逐条对照；每一条都要在框架里有去处。（um SKILL.md:26；sub SKILL.md:75、78；spd SKILL.md:110）
5. 事实只来自依据。依据没给的数值、编号、名称，列出来问用户，不编。（spd SKILL.md:26、154；bid framework-and-defaults.md:79）
6. 已有 M5：用户另有规定时照用户的，与技能不一致的地方逐条列出。（sub SKILL.md:48；layer SKILL.md:23）
7. 已有 M6：样例只学写法，不搬其中的名称、功能和术语。
8. 已有 M7：背景材料里没有出处的数字、超范围的设想和比喻不进正文。

### 3 先定框架

9. 先定框架，再写正文；框架定到要分给写作者的那一级。（bid SKILL.md:51-69；sub SKILL.md:43-78；spd SKILL.md:93-102；um SKILL.md:39-62）
10. 用户给了框架就一字不差地照做；没给时提出缺省框架。（bid SKILL.md:53；sub SKILL.md:46）
11. 框架交用户确认后再铺开。用户要求一次写完不停顿时，把替他定的口径记下来，汇报时逐条列出。（前半句各技能都有；后半句只有 bid SKILL.md:67）
12. 同类的部分有好几个时，先写一个交用户看，认可后再铺开。（sub SKILL.md:51；bid SKILL.md:77；spd SKILL.md:97-100）
13. 已有 M27：依据里只占半句的附属功能，不单列标题，不与主体并列。

### 4 分工之前先定共用的口径

14. 已有 M52，补全：几人分写之前，把两个以上写作者会碰到的东西写成一份底稿：名称和简称、术语、各部分的分界、全文统一的说法、演示数据。（bid subagents-and-audit.md:5-32；sub baseline.md:3；um brief-template.md 全篇；layer SKILL.md:38-46 的分界表）
15. 底稿只写结论，逐条编号，任务书和裁决里直接引用。（sub baseline.md:5）
16. 用户定的口径和组织者自己定的分开标明：前者不在审阅范围内，后者汇报时逐条列给用户确认。（sub baseline.md:5）
17. 底稿没定的，写作者按合理的口径写，交稿时列出来；组织者定了再补进底稿。口径变了，先改底稿，再改正文。（sub baseline.md:3、7；bid SKILL.md:149）
18. 已有 M39：禁用词由缺省词表加项目追加的词组成，写作者交稿前自查。

### 5 分工与任务书

19. 按文档的天然边界分，一个单位只归一个写作者。每人一个草稿文件、自己的图文件前缀、不与别人重叠的临时图表号。（bid subagents-and-audit.md:36、47-51；sub SKILL.md:76；spd SKILL.md:108；um SKILL.md:83）
20. 写作者没有上下文，任务书要能独立读懂。几份任务书只在“分给你的部分”上不同。（sub brief-writer.md:3；layer brief-inventory.md:3）
21. 任务书依次写：分给你的部分、按顺序先读什么、用户已定的口径、要交什么、约束、交回时报告什么。（sub brief-writer.md；bid subagents-and-audit.md:44-68；um brief-template.md）
22. 交回时报告：依据的每一条落在哪一节；自己定了口径的地方，怎么定的、还有哪种定法；可能与别的部分冲突的地方。（sub brief-writer.md:34-38；bid subagents-and-audit.md:66-67）
23. 照录的原文由组织者从原文件里拷出，不经写作者转手。（sub SKILL.md:76）
24. 子代理的模型和推理强度照用户的要求；没说时用最高一档。（sub SKILL.md:39 和 layer SKILL.md:16 写 Opus Max；um SKILL.md:91 写照用户的要求）

### 6 改只在一个地方改

25. 每样东西只有一个修改的地方：正文改分稿，图改定义。合出来的总稿、生成的图和 Word 不手改；发现问题回到源头改，再重新生成。（bid SKILL.md:45-46；sub SKILL.md:96；layer SKILL.md:102；um SKILL.md:101）

### 7 审阅与裁决

26. 交付前请没有参与写作的子代理独立审阅。一份文档一个审阅者，不把几份长文档交给同一个。（bid subagents-and-audit.md:37；sub SKILL.md:102；spd SKILL.md:122）
27. 给审阅者成稿和依据，不给组织者自己的结论。用户确认过的口径列给它，不在审阅范围内。（sub brief-reviewer.md:3；spd SKILL.md:122；bid subagents-and-audit.md:94）
28. 审阅意见分四级：必须改、应该改、可以改、待确认。每条写位置、原文、问题、改法；没来得及查的另列。（bid subagents-and-audit.md:101-104；sub brief-reviewer.md:33-43）
29. 组织者逐条裁决：回到原文核对，定下采纳、怎样改或不采纳。全文统一的口径先写定，再把意见分到各稿。裁决与审阅意见、与底稿不一致时以裁决为准。（sub SKILL.md:104-114；bid SKILL.md:89）
30. 修订交回原来的写作者，各改各的文件；交回的每一条组织者都核对。（sub SKILL.md:116；um SKILL.md:101；layer SKILL.md:74）
31. 子代理报告的问题和结论，先复现或回到原文核实，再采信。（um SKILL.md:99；sub SKILL.md:104；layer SKILL.md:36）

### 8 合稿与出稿

32. 次序：分稿各自检查，合稿，统一图表编号，检查格式，独立审阅和修订，用户确认，转 Visio，转 Word。转 Visio 只在出 Word 之前做。（bid SKILL.md:47、85-134；spd SKILL.md:112-142）
33. 已有 M66，照用户的意见改过：篇幅目标和怎样量由任务定；超了删重复，不删内容。
34. 底稿、大纲、草稿、修订说明放在工作目录里，不随成果交付，后面的部分还要用。（bid SKILL.md:59；sub SKILL.md:50、124；um SKILL.md:74）

### 9 用户看过提意见

35. 先分清意见说的是这一处，还是口径：会在别处重复出现的写法和做法都是口径。（sub SKILL.md:135；bid SKILL.md:148；layer SKILL.md:103）
36. 是口径的，先改底稿，再把全文过一遍；后面的部分照新口径写。（sub SKILL.md:136；bid SKILL.md:149；layer SKILL.md:106）
37. 汇报改动用“原来 → 现在”对照；没动、但用户可能有不同看法的地方单列。（sub SKILL.md:138；bid SKILL.md:149；layer SKILL.md:105）

### 10 汇报

38. 交付时汇报：成果在哪；规模；做了哪些检查和审阅、结果怎样；替用户定的口径，逐条列；待用户定的事，每件写成一个问题。（bid SKILL.md:139-144；sub SKILL.md:125-129；spd SKILL.md:134；um SKILL.md:135-140；layer SKILL.md:93-96）

## 留在各文档技能里的

这些各文档不同，而且不同得有道理：

- 按什么单位分：投标按章和分系统；软件项目文档按章；手册按整节，子代理 5 到 6 个；层次框图每个子代理 2 到 3 张图。
- 框架里有什么：投标缺省七章；需求规格说明和设计方案各有骨架；手册的提纲跟着基准的条目号。
- 底稿的骨架：投标的全书编写基线七节（bid subagents-and-audit.md:9-32）；分系统的设计基线七节（sub baseline.md:11-23）；手册的共用约定（um brief-template.md）。
- 任务书里本文档特有的部分：先读哪几份、红线、截图和运行环境。
- 审阅清单：投标十项（bid subagents-and-audit.md:72-83）；分系统九项（sub brief-reviewer.md:19-31）；手册对照界面（um SKILL.md:97-101）。
- 本文档才有的步骤：手册的逐条对照软件、备环境、缺口；投标的进度章；软件项目文档先写一个样例小节给用户确认。
- 修改的源头是哪一份：投标、分系统、手册是分稿，合稿由脚本生成；软件项目文档写在文档文件里，分写时草稿并进去之后以文档文件为准（spd SKILL.md:97、108）。

## 做法不同的地方和处理建议

1. 审阅意见第四级的叫法：bid 叫“待确认”，sub 叫“拿不准”。建议用“待确认”。
2. 独立审阅：bid、sub、spd 都请没有参与写作的子代理审；um 是主编自己审分稿（um SKILL.md:95-103），没有独立审阅。第 26 条进原则后，手册也要做。用户已定：单独的用户手册也做独立审阅。
3. 共用的底稿：bid、sub、um、layer 都有；spd 没有单独的底稿，分写时给每个代理的是确认过的目录和样例（spd SKILL.md:108）。第 14 条进原则后，软件项目文档几人分写时也要写。
4. 不停下来确认：只有 bid 写了“用户要求一次直出不中断时，记入口径假设继续推进”（bid SKILL.md:67）。第 11 条把它推广到各文档。
5. 返工找谁：sub、um、layer 都用 SendMessage 交回原来的子代理；bid 用同一份模板另派。第 30 条取前者。
6. 子代理的模型：见第 24 条。

## 以“手里有已实现的系统”为前提的步骤

- um 全流程以运行的软件为前提（um SKILL.md:8-12、29-37、64-79）。已定为例外：依据里必须有界面，运行着的软件或用户认可的原型都可以。两份手册的步骤要补上“依据是原型时怎样做”。
- bid 第 1 步把“已有系统代码、架构图”列为一类材料（bid SKILL.md:57），是“有就用”，不是前提；“核实真实技术栈”的说法在没有现成系统时不成立，要改写。
- sub 第 1 步“看有没有现成系统”（sub SKILL.md:49）、layer 第 2 步“没有现成系统时跳过”（layer SKILL.md:31）都按有没有分情况，不是前提。
- spd 写明“即使系统已经实现，每份文档也只写它所处阶段能确定的内容”（spd SKILL.md:149），不以实现为前提。

## 投标与分系统设计的步骤怎样并

两边各有一套步骤：bid 是全书的 8 步，sub 是一个分系统的 9 步；各有一份基线（全书编写基线、设计基线）、一份写作任务书模板、一份审阅清单。说法不同的地方已定以 bid 为准，但 sub 在分系统这一章里写得更细（大纲与分工、起草前先备界面原型、修订说明七项）。并法的方案在同目录的 `bid-steps.md`，用户已确认。
