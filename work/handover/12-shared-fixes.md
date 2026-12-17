# 交接清单：工作包 ⑫ 共用技能的五处修补

工作包 ⑫ 没做、留给后面的事，以及要主会话看的决定，一条一行，写明出处；归谁看所在的小节。

路径缩写：`out/` 是 `skills/doc-output/`，`fig/` 是 `skills/doc-figures/`，`btp/` 是 `skills/bid-technical-proposal/`，`spd/` 是 `skills/software-project-docs/`，`um/` 是 `skills/user-manual/`。

标“执行者定，主会话认可”的是执行时拿的主意，主会话看过、认可了，用户还没看过；有不同意见时照改。

## 主会话要看的

- `btp/scripts/bid_checks.py` 找小节的止行、BD08 和 BD09 找“技术要求”“功能设计”标题时，改用 `doc_headings`（照录区里的标题不算）：止行的结果不变；照录区里正好有同名标题时，不再把它算进去报“有几个同名的小节”（执行者定，主会话认可）。
- `fig/scripts/render-figures.mjs` 直接认以“-”开头的关键字，参数写错时由抛栈、退出码 1 改成打印用法、退出码 2，与 `fig/references/uml.md` 写的“参数不对退出码为 2”一致（执行者定，主会话认可）。

## 以后改画图时（归谁未定）

- 已做（工作包 ⑫，主会话定）：`fig/scripts/shot.mjs` 的红框也限在视口以内：目标贴着视口的边、框加上 `padding` 后越出视口的那一条边，收到离视口的边 1 像素处（框线宽 2，一半在框外），别的边不动；标签照收好的框放（`fig/references/screenshot.md`“样式”）。样稿 `tests/user-manual/sample/work/shots/A/shoot.mjs` 的 `menu_rect` 已去掉，菜单的框四条边、标签都看得见。
- `fig/scripts/check-layers.mjs` 用 `parseArgs` 读参数没有接住报错：参数写错（如认不出的选项）时抛栈、退出码 1；`render-figures.mjs`、`gen-layers.mjs` 是打印用法、退出码 2。这次不在范围里，没动；要改照 `render-figures.mjs` 的写法接住，退出码 2。
