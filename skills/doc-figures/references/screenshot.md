# 截图标注

在运行着的软件画面上叠加红框、红字标签与箭头，再按区域裁剪截图，用来指出操作的位置。一份文档的截图统一用 `<技能目录>/scripts/shot.mjs`，标注的样子才一致。截哪些画面、画面上的内容对不对、演示数据怎样准备，由调用的文档技能定。

## 怎样用

`shot.mjs` 是函数库，在自己写的截图脚本里 import。照着 `assets/examples/shot-example.mjs` 写：它打开同目录的 `shot-example.html`，圈出按钮并标步骤号，圈出面板并标区域名，画一个箭头，再裁剪截图。

```js
import { launch, annotate, clearAnnotations, capture } from '<技能目录>/scripts/shot.mjs';

const { browser, page } = await launch();                      // 缺省视口 1440×900、2 倍像素、zh-CN
await page.goto('http://localhost:<前端端口>/#/...');
await page.waitForTimeout(1500);                                // 等数据加载与动画结束
await annotate(page, {
  boxes: [{ target: page.getByRole('button', { name: '新建' }), label: '1' }],
  arrows: [{ from: locator_a, to: locator_b }],
});
await capture(page, '/绝对路径/out.png', { clip: page.locator('main') });   // 不给 clip 截整个视口
await clearAnnotations(page);
await browser.close();
```

- `launch({ width, height, scale })`：起本机 Chrome（无头），开一个页面。缺省 1440、900、2。
- `annotate(page, { boxes, arrows })`：叠加标注，重复调用时先清掉上一次的。
  - `boxes` 每项：`target`（要圈的东西）、`label`（标签文字，选填）、`label_side`（`top`、`bottom`、`left`、`right`，缺省 `top`）、`padding`（框离目标多远，缺省 4）。
  - `arrows` 每项：`from`、`to`。箭头从起点中心指向终点中心，起止落在两个目标的边上。
- `capture(page, out_path, { clip, padding })`：给 `clip` 时按它的外接矩形加 `padding`（缺省 12）裁剪，超出视口的部分截掉；不给时截整个视口。
- `clearAnnotations(page)`：去掉标注。
- `target`、`from`、`to`、`clip` 都可以是 Playwright 的 Locator、视口坐标矩形 `{ x, y, width, height }`，或它们的数组（取外接矩形）。Locator 取第一个匹配的元素。画布里在 DOM 中定位不到的东西，直接传矩形。

## 标注怎样用

- 红框圈出要操作的按钮、菜单项或输入区。
- 配合操作步骤时，标签写步骤号，与正文的步骤号一致；说明区域划分时，标签写区域名。
- 表示“单击这里，出现那里”时用箭头。
- 标签放在不遮挡关键文字的一侧（`label_side`）。框贴着视口的边时，标签放在朝视口里面的一侧：越出视口的标签会被挪回视口里，可能压到框上。

## 截图怎样截

- 视口缺省 1440×900、2 倍像素。画布类页面可以放宽，详情面板截不全时可以加高。
- 截与说明相关的区域，保留能认出位置的上下文；只有讲整体布局时截整屏。
- 等数据加载与动画结束再截，一般等 800 到 1500 毫秒。画面里只留要说明的内容，没有加载中的状态、无关的提示气泡或 toast。
- 先把页面滚动、展开到位，再标注、截图：标注层固定在窗口上，坐标是标注那一刻算的。截完一张、要滚动页面前先 `clearAnnotations`，到位后重新标注。
- 要标、要截的东西必须可见且在视口里；不可见时报“标注或裁剪的目标不可见，找不到位置”。

## 看图

- 正式截之前，先在一个页面上试一次，用 Read 亲眼看过效果。
- 每张图截好后用 Read 看一遍：标注的位置对，画面内容与正文一致，不合格就重截。

## 样式

样式写死在脚本里，一份文档的截图因此一样：

- 颜色 `#E02424`。
- 框：线宽 2，圆角 3，不填充。框限在视口以内：目标贴着视口的边、框加上 `padding` 后越出视口的那一条边，收到离视口的边 1 像素处，框线整条看得见；别的边不动。
- 箭头：线宽 2.5，实心三角箭头，终点离目标边缘缩回 6 像素。
- 标签：14 号字，字重 600，白色描边垫在字下；只有一行，不折行，没有底框。照收好的框放：左右离框 6 像素，下方 16 像素，上方 6 像素。标签也限在视口以内：左右越出的横着挪回来，越出顶边的把基线挪到离顶边 14 像素，越出底边的往上挪。
