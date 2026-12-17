# 带 Mermaid 图的旧文档

以前写成的文档里，图是 Mermaid 页面：一张图一个 HTML，页面里 `<pre class="mermaid">` 中是图的文字，浏览器用 Mermaid 库把它画出来。修订这类文档时，旧图不重画：改页面里的文字，再用本技能的两个脚本出图、查字；转 Visio、转 Word 与新图一样用出稿工具。这次新加的图照 figures.md 用画图技能画。

## 1 页面要的文件

页面在 `<文档目录>/diagrams/`，它引用的三个文件在 `<文档目录>/diagrams/assets/`：

- `mermaid.min.js`：Mermaid 12.3.0。本技能不带它。旧文档的 diagrams/assets/ 里一般已经有；没有时，在 `<工具目录>`（转 Word 的虚拟环境也在这里）装一份，再复制过去：

```
cd <工具目录> && npm install mermaid@12.3.0
mkdir -p <文档目录>/diagrams/assets
cp <工具目录>/node_modules/mermaid/dist/mermaid.min.js <文档目录>/diagrams/assets/
```

- `diagram.js`、`diagram.css`：统一的黑白样式和渲染脚本，旧文档里没有时从 `<本技能>/assets/mermaid/` 复制。`diagram.js` 画完图在页面上做记号，出图、转 Visio 都等这个记号。

做完：三个文件都在 diagrams/assets/ 里。

## 2 改图

- 只改页面里 `<pre class="mermaid">` 中的文字，以及 `<title>`、`<h1>` 里的图名。图名不带图号，与正文里的图注去掉图号后相同。
- 样式只来自 assets/ 里的两个文件：页面里不写 `<style>`、`%%{init}`、`classDef`、`style`、`linkStyle`。
- 图里看得见的字只用中文名称和通行缩写。节点编号是英文，只写在 Mermaid 的文字里，不显示在图上。
- 改动大到要重画的，经用户同意后照 figures.md 用画图技能重画，文件名照旧，旧页面删掉。

## 3 出图和查字

```
node <本技能>/scripts/render-mermaid.mjs <文档目录>/diagrams <文档目录>/images [文件名关键字]
node <本技能>/scripts/check-mermaid.mjs <文档目录>/diagrams [文件名关键字] [--allow 词,词]
```

- `render-mermaid.mjs` 截 Mermaid 画出的图，截的范围与转出的 Visio 页面同大，以同名 PNG 写进 images/，打印每张的宽高；宽超过 1500 像素或宽高比大于 2.2 时警告。目录里画图技能画的页面不截，只列出来。
- `check-mermaid.mjs` 查两样：页面的写法（标题不带图号，没有自带的样式，引用了 assets/ 的三个文件）；画出来的图里看得见的英文词。放行的只有 UML 的构造型和片段关键字、通行缩写、文件格式和运行环境的名称；项目里确实要用的英文词，加 `--allow`，与项目配置的 `words.allow` 一致。
- 两个脚本打开页面、等它画完，用的是出稿工具里转 Visio 的那一份，找浏览器的办法照 `<画图>/references/runtime.md`；本技能、出稿工具、画图技能要并排放着。
- 退出码：0 全部通过；1 有页面没画出来或没通过检查，或者目录里没有 Mermaid 页面；2 命令行或运行环境有错。

做完：两条命令退出码 0；PNG 都用 Read 看过。

## 4 转 Visio、转 Word

与新图相同，照 SKILL.md 甲 9：`to_visio.py` 认得 Mermaid 页面，单独压平。旧 Mermaid 图里的人形、圆柱转出来是线条，连到它们的线不粘连（`<出稿工具>/references/visio.md` 第 3 节）。

旧文档 tools/ 里以前的出图、转 Word 脚本，修订后不再用：问用户删不删，用户没说时留着不动。README 照本技能的模板改写，命令换成现在的。

## 5 颜色

旧 Mermaid 图不上色。用户指明颜色时，新画的图上色，旧图仍是黑白的；汇报时列出哪些图没有上色。
