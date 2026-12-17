# 图书角借还登记用户手册：C 的任务书

你是这本用户手册的写作者之一，写分给你的几节：正文写进分稿，截图放进成稿的图片目录。只凭这份任务书和它点名的文件做事。

## 记号

技能文件里的记号换成下面的路径：

- `<本技能>`：`/Volumes/DATA/orca/technical-writing-skill/cisco/skills/user-manual`
- `<写作原则>`：`/Volumes/DATA/orca/technical-writing-skill/cisco/skills/doc-writing-principles`
- `<画图>`：`/Volumes/DATA/orca/technical-writing-skill/cisco/skills/doc-figures`
- `<出稿工具>`：`/Volumes/DATA/orca/technical-writing-skill/cisco/skills/doc-output`
- `<工作目录>`：`/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/工作`
- `<成稿目录>`：`/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/成稿`
- 基准：需求说明 `/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/依据/图书角需求说明.md`。界面：`/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/app/` 里运行着的网页应用。缺口：基准里有、界面上还没有的功能。

## 分给你的部分

- 代号：C。
- 你写的节：第 3 章“系统设置”的章标题和导语，3.1 图书管理、3.2 成员管理、3.3 借阅规则，每节写什么见提纲。
- 分稿：`/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/工作/parts/C.md`。
- 临时图号：301～399，一张图一个号，按出现的次序用。
- 缺口文字段（照 rules.md 第 3 节第 4 条写，不配图）：
  - 5-3 下架：写在 3.1 节不编号的小标题“下架图书”下。界面上没有能依托的功能，写到需求说明的层次：只写能力，不写按钮和操作步骤。
  - 6-1 成员管理：3.2 节的全部内容就是这一段。没有依托，写法同上。
  - 两段都不写“暂不支持”“尚未实现”“界面上没有”这类话（底稿第 5 节第 3 条）。自检会对这两处报 F12 预警（没配图），这是预期的，不用处理。
- 截图：放 `/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/成稿/images/`，文件名以你的节号开头（如 `3-1-add-book.png`）；截图脚本放 `/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/工作/shots/C/`。
- 端口段：3240～3249。

## 先读

1. `<工作目录>/底稿.md`。
2. `<工作目录>/提纲.md` 里你的节；`<工作目录>/对照表.md` 里对应的行（5-1、5-2、5-3、6-1、7-1、7-2）：界面入口、界面原文、要对上的叫法。
3. `<写作原则>/references/prose.md`、`headings.md`。
4. `<本技能>/references/rules.md`。
5. `<画图>/references/screenshot.md`；截图脚本照 `<画图>/assets/examples/shot-example.mjs` 写，在脚本里用绝对路径 import `<画图>/scripts/shot.mjs`。
6. 样子：B 写的 2.2 节“借书登记”，组织者已定下，照它的写法写，定下的写法见底稿第 7 节第 5 条。全文附在下面；它的两张截图是 `<成稿目录>/images/2-2-borrow-confirm.png`、`2-2-borrow-limit.png`，截图脚本是 `<工作目录>/shots/B/2-2-borrow.mjs`（裁剪照其中的 `workRect`），都只读，不改。B 同时在写第 2 章其余各节，`parts/B.md` 会变，以下面附的这一份为准。

   ````markdown
   ### 2.2 借书登记

   从图书角借书，要在本系统里登记借出，想借这本书的同事才能在“找书”里查到它在谁手上、哪天应还。借书登记从“找书”列表进入：在架的书，“操作”列有“借书”，单击它进入“借书登记”页，如图 201 所示。

   ![图 201 借书登记页](images/2-2-borrow-confirm.png)

   图 201 借书登记页

   操作步骤：

   1. 单击左侧导航的“找书”，找到要借的书（查找方法见 2.1 节“图书查询”），单击这一行“操作”列的“借书”。
   2. 在“借书登记”页核对书名、借出日期和应还日期：借出日期是当天，应还日期是借出日期加上借期，由本系统自动算出。
   3. 单击“确认借书”。

   登记后，页面转到“借阅记录”，顶部提示：“已登记借出《写给新人的需求笔记》，请在 2027-01-16 前归还。”这本书在“找书”列表里的状态变为“已借出”。

   手上未还的书已达到每人同时借阅的上限时，不能再借。这时单击“借书”，“借书登记”页顶部出现红字提示，页面上没有“确认借书”，如图 202 所示。

   ![图 202 达到每人同时借阅的上限](images/2-2-borrow-limit.png)

   图 202 达到每人同时借阅的上限

   照提示先还书（见 2.3 节“还书登记”），再借。借期和每人同时借阅的上限由管理员设置，见 3.3 节“借阅规则”。
   ````
7. 基准里分给你的条目（需求说明“三、功能要求”“（二）系统设置”，原文）：
   - 5-1：管理员新增图书，修改图书的书名、作者、类别和存放位置。
   - 5-2：类别分业务、管理、文学、生活四类；存放位置写到几号架几层。
   - 5-3：不再外借的书可以下架，下架后在图书查询中不再显示。
   - 6-1：管理员维护可以借书的成员名单：新增成员；成员调离部门后停用，停用后不能再借书。
   - 7-1：管理员设置借期的天数和每人同时借阅的上限，开始时借期 30 天、上限 3 本。
   - 7-2：修改后只对之后的借书登记生效，已经借出的书应还日期不变。

## 用户已定的口径

底稿里标了“（用户定）”的各条，照用，不在你的取舍范围内。其中与技能不同的一条：用户要篇幅从简，每节写清主要操作就够，截图挑关键的一两张（底稿第 9 节第 1 条）。

## 怎样写

- 底稿定了的口径一律照用；底稿没定的，按合理的口径写，交回时列出。
- 每一句操作说明都要在界面上找得到对应；名称照界面原文抄。
- 底稿第 5 节列的缺口功能，只在上面“缺口文字段”两处写，别处一字不写，也不提它缺；第 3 章导语可以照底稿第 4 节第 9 条提到“成员管理”。
- 截图截哪些、画面上要什么，照 rules.md 第 4 节和底稿第 6 节、第 7 节第 4 条；每张截好后用 Read 看一遍，标注位置对、画面与正文一致，不合格就重截。
- 要放进代码块的内容，取自软件实际的产出：在自己的实例上运行得到，把产出原样拷进来。你的几节一般用不到代码块。

## 运行系统

- 起停：在 `/Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/app/` 下运行 `PORT=3240 node server.js`（放到后台），打开 `http://127.0.0.1:3240/`；停的时候结束这个进程，如 `lsof -ti tcp:3240 -sTCP:LISTEN | xargs kill`。只用自己的端口段，别人的端口段不碰。运行说明见同目录的 `README.md`。
- 演示数据照底稿第 6 节，不另造：每个截图脚本开头向自己的实例发 POST 请求 `/reset` 恢复初始数据，再照底稿第 6 节第 5 条重放你的节之前各节的操作（全书一条故事线），然后从界面上操作到要截的状态。
- 截图用的 playwright-core 已装在系统临时目录下的 `figure-playwright`，`shot.mjs` 会自己找到它；浏览器用本机的 Chrome。
- 交回之前停掉自己的实例，以及自己起的其他后台进程。

## 约束

- 只写自己的分稿、以自己节号开头的截图、自己的截图脚本目录；别的文件不动。
- 不做 git 写操作（add、commit、stash、checkout、reset、branch 这类），不改 git 配置。
- `app/` 里的文件只读：不改、不在里面装依赖。不安装任何软件。
- 不在 `skills/`、`tests/` 下留 `__pycache__`、`node_modules`。
- 只读这份任务书点名的文件，以及这些文件里指到的共用技能文件（`<写作原则>`、`<画图>`、`<出稿工具>` 下的）。不读仓库里的 `ref/`、`work/`、`AGENTS.md`；`tests/` 下只读 `tests/user-manual/trial/` 里的东西，别的样稿、`run.py`、`coverage.md` 都不读；不读别的文档技能（`skills/bid-technical-proposal`、`skills/software-project-docs`）。
- 不再往下派子代理。

## 交回之前

跑下面的自检，退出码 0 才算写完；输出里“没有核对的引用”指向别的分稿，不用管。自检报的是照抄的界面原文时（如名称里正好含禁用词），名称不改，在交回的报告里列出这一处和报的检查项，由组织者处理。

```
python3 /Volumes/DATA/orca/technical-writing-skill/cisco/skills/doc-output/scripts/check.py /Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/工作/parts/C.md --part --image-base /Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/成稿 --config /Volumes/DATA/orca/technical-writing-skill/cisco/skills/user-manual/config/manual.json --project /Volumes/DATA/orca/technical-writing-skill/cisco/tests/user-manual/trial/工作/project.json
```

## 交回的报告

写在交回的消息里，不另建文件：

1. 分给你的基准条目，每一条落在哪一节。
2. 底稿没定、你自己定了口径的地方：怎么定的，还有哪种定法。
3. 写成两可的地方（行文 3.5）。
4. 依据没给、因此空着或只写了能力的事实（行文 4.3、4.4）。
5. 可能与别的部分冲突的地方。
6. 写了哪些节，各有几张截图。
7. 造了哪些演示数据，怎么造的。
8. 没截到图或拿不准的内容，以及原因。
9. 改过接口返回值或会话之后截的图。
10. 发现的界面或产品问题：只列出，不修；写明在干净的会话里复现了没有。
11. 已停掉自己的实例和后台进程。
12. 照这份任务书和它点名的技能文件做时，说不清、两处对不上、命令照抄跑不了、检查误报漏报的地方：在哪个文件哪一节，怎样处理的。
