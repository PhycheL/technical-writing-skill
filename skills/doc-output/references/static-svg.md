# 静态 SVG 的约定

图转 Visio 分两段：压平脚本把图的页面压成静态 SVG，转换脚本把静态 SVG 转成 `.vsdx`。本文是两段之间唯一的格式说明：压平脚本必须照它写，转换脚本只按它认。

- 压平脚本有两个：画图技能（doc-figures）的 `scripts/export-html-to-svg.mjs`，本技能的 `scripts/visio/export-mermaid-svg.mjs`。
- 转换脚本是本技能的 `scripts/visio/svg_to_vsdx.py`，写包用同目录的 `vsdx_writer.py`，查结果用 `check_vsdx.py`。
- `scripts/visio/check_static_svg.py` 照本文查静态 SVG，约定以外的写法一律报错。`to_visio.py` 转换前先跑它，不合约定的图不转。查约定查不了的几条由压平脚本保证，列在第 9 节。

数、points、viewBox，查约定与转换脚本用同一组函数读（`svg_to_vsdx.py` 的 `number`、`points`、`viewbox`），一份静态 SVG 只有一种读法：查约定报错的，转换脚本也不读。

给新的图种加压平办法、改压平脚本的输出时，照本文写，写完用 `check_static_svg.py` 查。转换脚本还认 `<path>`、`<line>`、`<circle>`、`transform` 和 class 样式，那些是没有压平脚本写的读法，不算约定，查约定时照样报错。改约定见第 9 节。

## 1 文件

- 一张图一个静态 SVG 页面，文件名与图的 HTML 相同，只认 `.html`。转出的 `.vsdx` 也同名，转 Word 时按图片的文件名找它。
- 页面是 UTF-8 的 HTML，里面有且只有一个 `<svg>`，不嵌套。转换脚本用正则取出这一段，按 XML 解析；XML 不认的 HTML 实体（如 `&nbsp;`）先换成字符。
- 页面要有 `<title>`。它的文字是 Visio 的页名，空着时用文件名。
- 页面的 `<style>` 里不设 fill、stroke、stroke-width、stroke-dasharray、font-size、font-weight、text-anchor、paint-order、marker-start、marker-end、opacity、visibility，也不写 `display: none`：转换脚本会把 `<style>` 里按元素名、类名写的规则套到图元上。图元的样式一律写成元素属性。
- `<svg>` 以外的部分（`<head>` 的其余内容、`<body>`、包着 `<svg>` 的元素）只给浏览器预览，转换脚本不读。

一个完整的页面：两个方框、一条带箭头的连线、连线上带底色的标签。它合约定，转出来是两个带字的形状、一条粘连连接线和一个文字框。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>提交与审核</title>
</head>
<body>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 80" width="320" height="80">
  <defs><marker id="filled-triangle" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#000000"/></marker></defs>
  <rect x="10" y="20" width="100" height="40" rx="4" fill="#ffffff" stroke="#000000" stroke-width="1"/>
  <rect x="210" y="20" width="100" height="40" fill="#ffffff" stroke="#000000" stroke-width="1"/>
  <polyline points="110,40 210,40" fill="none" stroke="#000000" stroke-width="1" marker-end="url(#filled-triangle)"/>
  <text x="60" y="44.34" text-anchor="middle" font-size="14" fill="#000000" font-weight="bold"><tspan x="60" y="44.34" font-size="14" fill="#000000" font-weight="bold">提交</tspan></text>
  <text x="260" y="44.34" text-anchor="middle" font-size="14" fill="#000000" font-weight="bold"><tspan x="260" y="44.34" font-size="14" fill="#000000" font-weight="bold">审核</tspan></text>
  <text x="160" y="33.72" text-anchor="middle" font-size="12" fill="#000000" font-weight="normal" paint-order="stroke" stroke="#ffffff" stroke-width="4" stroke-linejoin="round"><tspan x="160" y="33.72" font-size="12" fill="#000000" font-weight="normal">送审</tspan></text>
</svg>
</body>
</html>
```

## 2 画布

- 根 `<svg>` 写 `xmlns="http://www.w3.org/2000/svg"` 和 `viewBox`。可以写 `width`、`height`（浏览器预览用）和 `font-family`（转换脚本不读）。
- `viewBox` 是四个数：原点的 x、y 和宽、高，宽高大于 0。原点可以不是 0，转换脚本把所有坐标减去原点。
- 1 个用户单位是 1 个 CSS 像素，每英寸 96 像素。Visio 页面的宽高是 viewBox 的宽高除以 96，单位英寸。
- 任何元素都不带 `transform`。压平脚本把坐标换算到根 `<svg>` 的坐标系再写。

## 3 元素和属性

根 `<svg>` 下只放下表的元素，各元素只写表里的属性，“必写”的不能省。

| 元素 | 必写 | 可写 | 转换成 |
|---|---|---|---|
| `<rect>` | x、y、width、height、fill、stroke | rx、stroke-width、stroke-dasharray | 方框；rx 大于 0 是圆角框 |
| `<ellipse>` | cx、cy、rx、ry、fill、stroke | stroke-width、stroke-dasharray | 椭圆框；圆也写成 `<ellipse>` |
| `<polygon>` | points、fill、stroke | stroke-width、stroke-dasharray | 4 个点、有填充时：边都水平竖直的是方框，菱形是菱形框；其余是闭合线条 |
| `<polyline>` | points、fill（写 none）、stroke | stroke-width、stroke-dasharray、marker-start、marker-end | 线；两端落在不同形状上时是粘连连接线（第 8 节） |
| `<g data-shape="cylinder">` | 见第 4 节 | | 圆柱 |
| `<text>` | 见第 7 节 | | 文字 |
| `<defs>` | | | 不转换，只放箭头的 `<marker>`（第 5 节） |

- 数写成普通的十进制小数，如 `12`、`-3.5`、`.5`：不带单位，不用科学计数法（`2.1E2`），前后不留空白。压平脚本写到小数点后两位；viewBox 照来源原样写。
- width、height、rx、ry、stroke-width 大于 0。stroke-width 省略时按 1 算。
- points 写成空格分隔的 `x,y`，`<polyline>` 至少 2 个点，`<polygon>` 至少 3 个点。
- 不写 class、id、style、opacity 这类属性。
- 浏览器里常见的另几种写法要在压平时换掉：直线 `<path>`、`<line>` 写成 `<polyline>`；曲线折成折线；`<circle>` 写成 rx、ry 相等的 `<ellipse>`；`<use>` 展开成它引用的图元；`<foreignObject>` 里的字压成 `<text>`；不放 `<image>`。

线的条数：每个 `<polyline>` 转成一条线；不转成方框、菱形框的 `<polygon>` 各转成一条闭合线条。转换时线不合并、不拆分；圆柱 `<g>` 里的 `<path>`、`<defs>` 里的箭头不转成线。`check_vsdx.py` 照这条数线，`.vsdx` 里的线条和连接线要一样多。加的写法会合并、拆分线或不转成线时，在这里写明，并改 `check_vsdx.py` 的数法。

## 4 圆柱

数据库一类的圆柱写成一个 `<g>`，转成 Visio 里一个原生的圆柱形状。

- `<g>` 上写 `data-shape="cylinder"`，外接框 `data-x`、`data-y`、`data-w`、`data-h`，顶面椭圆的高 `data-cap-h`，再写 fill、stroke；可写 stroke-width、stroke-dasharray。
- data-w、data-h、data-cap-h 大于 0，data-cap-h 不大于 data-h。
- `<g>` 里放两个 `<path>` 给浏览器预览：筒身轮廓和顶面的前沿弧线，都写 d。`<g>` 里不放别的。转换脚本只读 `<g>` 上的属性。
- 圆柱上的字写成 `<g>` 后面的 `<text>`，按第 7 节并入圆柱，在 Visio 里避开顶面居中。

## 5 箭头

线端的箭头写在 `<polyline>` 的 `marker-start`（第一个点）、`marker-end`（最后一个点）上，值是 `url(#名字)`，名字只用下表六个。

| 名字 | 画的是 | Visio 线端 |
|---|---|---|
| filled-triangle | 实心三角 | 4 |
| hollow-triangle | 空心三角 | 16，填白色 |
| filled-diamond | 实心菱形 | 22（空心菱形），把连线的填充设为线色 |
| hollow-diamond | 空心菱形 | 22，填白色 |
| open-arrow | 开口箭头 | 1 |
| filled-circle | 实心圆点 | 10 |

`<defs>` 里只放这六个名字的 `<marker>`，给浏览器预览箭头；两个压平脚本都放齐了六个。转换脚本只看线上写的名字，不看 marker 里画了什么。

## 6 颜色和虚线

- fill、stroke 写 `none`，或 `#` 加 6 位十六进制数（压平脚本写小写）；`#` 加 3 位的短写也认。颜色名、`rgb()`、`url(#…)` 都不认。
- 半透明的颜色在压平时按白底混成实色，全透明写 none。
- 虚线写 `stroke-dasharray`，值是空格分隔的非负数，至少一个大于 0。转换脚本只看有没有：有就是 Visio 的虚线（线型 2），不照搬长短。

## 7 文字

一段文字（一个框里的字、一个标签）写成一个 `<text>`，每行一个 `<tspan>`，例子见第 1 节。

- `<text>` 写 x、y、text-anchor、font-size、fill、font-weight。其中 x、y、font-size、fill、font-weight 与第一个 `<tspan>` 相同：转换脚本按 `<text>` 的 x、y 放第一行，浏览器按 `<tspan>` 的放，两处不同时查约定报错。
- 每个 `<tspan>` 写 x、y、font-size、fill、font-weight。x 是这一行的对齐点：text-anchor 为 start 时是左端，middle 时是中点，end 时是右端。y 是这一行的基线（第 8 节）。
- text-anchor 只写 start、middle、end。font-weight 只写 bold、normal，bold 在 Visio 里是粗体。
- font-size 是像素数，大于 0。
- 字只写在 `<tspan>` 里：`<text>` 里不直接写字，`<tspan>` 里不再放元素。竖排的字一字一行，各是一个 `<tspan>`。
- 字压在线上要衬底色时，`<text>` 上加 `paint-order="stroke" stroke="<底色>" stroke-width="4" stroke-linejoin="round"`：四个一起写，值就是这样，底色不写 none。浏览器在字后面画一圈底色；转换脚本把它转成带这个底色的单独文字框，不并入形状。
- `<text>`、`<tspan>` 上不写 font-family。Visio 里一律用微软雅黑，文档语言 zh-CN。
- 转换脚本不量字形，按字符估宽：汉字 1 个字号，大写字母和数字 0.62 个，其余 0.55 个，空格 0.3 个，粗体再乘 1.05。

## 8 次序和数值

下面四个数两边各写一处，一边改了另一边要跟着改，否则转出的图会悄悄变样：

| 约定 | 压平脚本这样写 | 转换脚本这样认 |
|---|---|---|
| 框先于字 | 先写形状，后写它上面的文字 | 文字只并入文档顺序在它之前的形状 |
| 基线在行中心下方 0.31 倍字号 | tspan 的 y = 行中心 + 0.31 × 字号 | 一行的上下范围取基线上方 0.88、下方 0.26 倍字号，中心正在基线上方 0.31 倍字号 |
| 粘连容差 5 像素 | 连线的端点写在所连形状的边上；Mermaid 压平脚本把离边 5～8 像素的端点吸到边上 | 端点离形状的边或中心不超过 5 像素才粘连 |
| 居中容差 max(4, 形状宽 × 3%) | Mermaid 压平脚本用同一个数判断没写对齐方式的标签是否居中 | text-anchor 为 middle、各行 x 与形状中心相差不超过这个数，才算居中 |

转换脚本另外按几何认图，下面这些数改压平脚本时要心里有数：

- 文字的中心落在形状里、宽度不超过形状宽加 6 像素，才并入包着它的最小形状。
- 并入的文字整体垂直居中（与形状中心相差不超过 max(6, min(14, 形状高 × 14%))，圆柱不算顶面）时作为形状文字；否则靠顶的几行（离顶不超过 min(42, 形状高 × 45%)）作为方框的顶部标题；其余各成文字框。形状里还有别的形状或线时，只认顶部标题。
- 并入一个形状的几行，行距在 0.75～2.4 倍字号之间。单独的文字框之间，对齐方式和底色相同、x 相差不超过 1.5 像素、行距在 0.8～2.1 倍字号之间的相邻几段合成一个多行文字框。
- 短边不超过 6 像素的形状、既没有填充也没有描边的形状，不当连线的目标。
- 两端都没有箭头的线，总长不超过 20 像素、或一端连着长边不超过 20 像素的小形状时，保留为普通线条。

## 9 查约定与改约定

`check_static_svg.py` 每个问题报一行：`<文件名>:<行>: [<类别>] <元素>：<说明>`。类别对应本文的节：

| 类别 | 节 | 报什么 |
|---|---|---|
| 页面 | 1 | 没有 `<title>`；没有 `<svg>`、不止一个或不是合格的 XML；`<style>` 里设了图元的样式 |
| viewBox | 2 | 根 `<svg>` 没有 viewBox，或不是四个普通小数、宽高不大于 0 |
| 变换 | 2 | 任何元素上有 transform，`<defs>` 里的箭头和圆柱的预览路径也算 |
| 元素 | 3 | 约定以外的元素，或元素放错了地方 |
| 属性 | 3 | 约定以外的属性；形状缺必写的属性；`<polyline>` 有填充；xmlns 不对 |
| 数值 | 3 | 数带了单位、用了科学计数法或不是数；该大于 0 的不大于 0；points 写法不对或点不够 |
| 圆柱 | 4 | 圆柱缺 data-* 或值不对；`<g>` 里不是两个带 d 的 `<path>` |
| 箭头 | 5 | marker-start、marker-end 或 `<defs>` 里的 marker 不是六个名字之一 |
| 颜色 | 6 | fill、stroke 不是 none 或十六进制颜色 |
| 虚线 | 6 | stroke-dasharray 不是空格分隔的非负数 |
| 文字 | 7 | 字没写在 `<tspan>` 里；缺 x、y 这类属性；text-anchor、font-weight 的值不对；`<text>` 的 x、y、fill、font-weight 与第一个 `<tspan>` 不同；标签底色的四个属性不全或值不对 |
| 字号 | 7 | `<text>`、`<tspan>` 缺 font-size，或不是大于 0 的数；`<text>` 的 font-size 与第一个 `<tspan>` 不同 |

下面几条查约定查不了，由压平脚本保证；转换脚本照它们认图，错了多半在查结果时报出来（字少了、线少了、连接线只连一端）：

- 静态 SVG 页面与图的 HTML 同名（第 1 节）。`to_visio.py` 和两个压平脚本都按输入页面的文件名写。
- 圆柱的两个 `<path>` 一个画筒身轮廓、一个画顶面的前沿弧线（第 4 节）。转换脚本不读它们，画错了只影响浏览器预览。
- 半透明的颜色按白底混成了实色（第 6 节）。
- tspan 的 x 是这一行的对齐点、y 是基线；竖排的字一字一行（第 7 节）。
- 第 8 节的次序和四个数。

改约定（加一种写法、改一个数）时，两个压平脚本、`check_static_svg.py`、`svg_to_vsdx.py`、`check_vsdx.py` 和本文一起改。脚本里与本文对应的常量旁都有注释指向本文的节，搜 `static-svg.md` 就能找到。改完用 `to_visio.py` 把画图技能 `assets/examples/` 里的各种图转一遍，都要通过。
