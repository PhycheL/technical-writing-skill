# 类图（概念数据关系图）

画数据的实体与关系。脚本画的是概念一级的类图：每个类只有类名和属性两格。命令、自检、网格写法见 [uml.md](uml.md)，样例是 `assets/examples/class-version-model.json`。

## 定义的写法

- `type`：`class`。节点与连线照 uml.md 的网格写法。
- `kind` 只有 `class`（缺省，可不写）。`text` 是类名；`attributes` 是属性，一项一行，不换行（写了 `\n` 报错）；`stereotype` 写构造型，如 `enumeration`（枚举的取值也写在 `attributes` 里）、`abstract`、`external`。
- 连线的 `rel` 是关系种类（缺省 `association`）：
  - `association`：关联，实线，无箭头。
  - `directed`：有向关联，实线，开口箭头在 `to` 一端。
  - `composition`：组合，实心菱形在 `from` 一端。`from` 写整体，`to` 写部分。
  - `aggregation`：聚合，空心菱形在 `from` 一端。`from` 写整体，`to` 写部分。
  - `generalization`：泛化，空心三角在 `to` 一端。`from` 写子类，`to` 写父类。
  - `dependency`：依赖，虚线，开口箭头在 `to` 一端。
- `from_mult`、`to_mult`：两端的多重性，如 `"1"`、`"0..*"`、`"1..*"`，写在靠近对应节点的一端。`label` 写关系名称。

```json
{
  "type": "class",
  "title": "填报任务与表单",
  "nodes": [
    { "id": "task", "text": "填报任务", "attributes": ["任务名称", "截止日期"], "row": 1, "col": 1 },
    { "id": "form", "text": "表单", "attributes": ["表单名称", "版本号"], "row": 1, "col": 2 },
    { "id": "field", "text": "字段", "attributes": ["字段名称", "是否必填：是｜否"], "row": 2, "col": 2 },
    { "id": "channel", "text": "填报渠道", "stereotype": "enumeration", "attributes": ["网页", "移动端", "接口导入"], "row": 2, "col": 1 }
  ],
  "edges": [
    { "from": "task", "to": "form", "rel": "aggregation", "from_mult": "0..*", "to_mult": "1..*", "label": "使用" },
    { "from": "form", "to": "field", "rel": "composition", "from_mult": "1", "to_mult": "1..*", "label": "包含" },
    { "from": "task", "to": "channel", "rel": "dependency", "label": "取值于" }
  ]
}
```

## 画什么

- 类名、属性都用中文，属性不写类型；取值有限的列出取值，用“｜”隔开，如“状态：草稿｜已发布”。
- 关系用动词短语命名，如包含、引用、归属、复制自，两端标多重性。
- 整体与部分画组合（实心菱形在整体一端）或聚合（空心菱形）；“保存时复制自”这类只在某一刻发生、之后不再关联的关系画依赖（虚线开口箭头）；树形结构画成自关联，如“下级分类”“下级字段”。
- 别的系统的实体标 «external»，只列本图用到的属性。同一实体出现在第二张图里时，可以只列关键属性。
- 关系连成一条链时不要排成一行或一列，核心实体放在中间，其余围着它展开。
- 类 12 个以内，每个类的属性 8 个以内。类超过 12 个时 `gen-figure.mjs` 报“需留意”；属性的条数脚本不数，看图时数；属性的长短也不查，写长了类框跟着变宽。
- 类名照 uml.md“文字的行数与换行”；属性一项一行，不受那里的字数、行数限制。

## 已知限制

- 类只有名称格和属性格，不画操作。
