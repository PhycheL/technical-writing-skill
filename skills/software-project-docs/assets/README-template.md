# <软件名称>项目文档

<!-- 填写说明（交付前删掉这段注释）：尖括号里的换成实际内容。<画图工具目录>、<出稿工具目录>、<软件项目文档工具目录> 换成写 README 时这几个工具实际所在的路径（相对本目录或绝对路径都行），命令照抄能跑；<本地目录> 是读者自己放虚拟环境的目录，因人而异，保留占位，“转 Word”一节里有一句说明。没有的文档、没有转 Visio 或 Word 时，删去相应的行和小节；没有旧 Mermaid 图时，删去“旧 Mermaid 图”一节。 -->

本目录是<软件名称>的<文档名称，如“需求规格说明、设计方案”>及其配图。

## 文件清单

| 路径 | 内容 |
|---|---|
| 需求规格说明.md | 需求规格说明 |
| 设计方案.md | 设计方案，功能章节的编号与需求规格说明相同 |
| 用户手册.md | 用户手册，功能章节的编号与需求规格说明相同 |
| 需求规格说明.docx、设计方案.docx、用户手册.docx | 由同名的 Markdown 转出的 Word 文档 |
| figures/ | 图的定义，一张图一个 JSON 文件：uml/ 下是 UML 图，composition/ 下是组成图。改图改这里 |
| diagrams/ | 由定义生成的图的页面，一张图一个 HTML 文件；srs- 开头的属于需求规格说明，design- 开头的属于设计方案 |
| images/ | 图的 PNG 和用户手册的截图，文档里引用的就是这些图片 |
| vsdx/ | 由图的页面转出的 Visio 文件，与页面同名 |
| tools/word/、tools/word-manual/ | 把 Markdown 转成 Word 的工具，前一个转需求规格说明、设计方案，后一个转用户手册 |

## 查看

- 文档：用支持 Markdown 的编辑器打开，图片按相对路径显示。
- 图：用 Chrome 或 Edge 直接打开 diagrams/ 下的 HTML，不需要网络。

## 编号规则

- 设计方案、用户手册的功能章节与需求规格说明同号：需求规格说明 2.1.1 节的需求，在设计方案 2.1.1 节设计，在用户手册 2.1.1 节说明怎样使用。
- 需求编号形如 XQ-2.1.1-03，表示需求规格说明 2.1.1 节的第 3 条需求。需求与设计的对应关系集中在设计方案的最后一章“需求与设计映射表”。
- 需求规格说明、设计方案的图号、表号按章编号，如“图 2-3”“表 2-3”；用户手册的图号全书连续，如“图 3”。

## 改图

图的页面和 PNG 由 figures/ 里的定义生成，不直接改。改图要用编写本文档时用的画图工具（doc-figures）和出稿工具（doc-output），两者并排放在同一个目录下；没有这两样工具时，请联系文档编制方。

1. 改 figures/ 里的定义。
2. 重新生成页面和 PNG。UML 图在本目录执行，`<临时目录>` 是本目录以外的一个目录：

```
node <画图工具目录>/scripts/gen-figure.mjs figures/uml/<图名>.json <临时目录>
node <画图工具目录>/scripts/render-figures.mjs <临时目录> <图名>
cp <临时目录>/<图名>.html diagrams/
cp <临时目录>/<图名>.png images/
```

   组成图一条命令：

```
node <画图工具目录>/scripts/gen-composition.mjs figures/composition/<图名>.json diagrams/<图名>.html --png images/<图名>.png
```

3. 重新转 Visio，再照“转 Word”重新转 Word：

```
python3 <出稿工具目录>/scripts/to_visio.py diagrams --out vsdx
```

## 旧 Mermaid 图

<以前写成的图是 Mermaid 页面的，写：><图名列表>是 Mermaid 页面，图的文字在页面的 `<pre class="mermaid">` 里，样式和 Mermaid 库在 diagrams/assets/ 下。改了页面以后，用编写本文档时用的软件项目文档工具（software-project-docs）重新截图，再重新转 Visio、转 Word：

```
node <软件项目文档工具目录>/scripts/render-mermaid.mjs diagrams images <图名>
```

## 转 Word

Word 文档由 tools/ 里的工具从同名的 Markdown 转出。需求规格说明、设计方案的图是嵌入的 Visio 对象，数据是 vsdx/ 里的同名文件；用户手册的截图嵌的是 PNG。

转 Word 要 Python 3.9 或更新，加 python-docx 1.2.0，装在本地的一个虚拟环境里（只需一次）。下面命令里的 `<本地目录>` 换成自己放这个虚拟环境的目录：

```
python3 -m venv <本地目录>/venv
<本地目录>/venv/bin/pip install python-docx==1.2.0 latex2mathml
```

在本目录执行：

```
<本地目录>/venv/bin/python tools/word/to_word.py 需求规格说明.md --config tools/word/word-config.json
<本地目录>/venv/bin/python tools/word/to_word.py 设计方案.md --config tools/word/word-config.json
<本地目录>/venv/bin/python tools/word-manual/to_word.py 用户手册.md --config tools/word-manual/word-config.json
```

只改了正文时，执行这几条即可。改了图的，先照“改图”重新生成、重新转 Visio，再执行。

在 Word 里使用：

- 打开时 Word 问是否更新文档中的域，选“是”，目录和页码才准。
- 装了 Visio 的电脑上，双击图能用 Visio 编辑；没装时显示图片，不影响阅读和打印。
- <在没有 Word 的电脑上生成时写：本文档在没有 Word、Visio 的电脑上生成，只做了结构检查；分页、目录页码和双击编辑的效果，以在 Word 里打开为准。>
