# 组件图

画组成与调用关系：一个系统或服务与周边的交互（上下文），或它的内部结构。命令、自检、网格写法见 [uml.md](uml.md)，样例是 `assets/examples/component-version-arch.json`。

## 定义的写法

- `type`：`component`。节点与连线照 uml.md 的网格写法。
- `kind`：`component`（组件，缺省）、`actor`（角色，框里加 «actor»）、`database`（数据库，圆柱）、`external`（外部系统，缺省加 «system»）。
- `text` 的第一行是名称（粗体），其余各行是说明（小一号），如 `"表单管理服务\n无状态微服务"`。`component` 与 `external` 可写 `stereotype`，如 `service`、`component`、`device`、`artifact`。
- 连线：`line` 为 `solid`（实线，缺省，实心箭头）或 `dashed`（虚线，开口箭头）；`arrow` 为 `end`（箭头在 `to` 一端，缺省）、`start`、`both`、`none`。`label` 写交换的内容，如“请求与应答”。
- `groups`：分组框，选填。每项：
  - `id`：标识，必填，不与节点重名。
  - `title`：标题，必填，写在框内左上角；`stereotype` 选填，如 `service`、`device`。
  - `members`：成员，写节点 id 或分组 id，必填。
  - 框画在成员所占行列的外围：这个范围里不能有别的节点；分组最多套一层（分组里的分组不能再含分组）；不相干的分组放在不重叠的行列里；一个成员只归一个分组。
- 从外面连进分组的线，尽量从侧面或标题右边进；脚本会自动避开标题，实在避不开时加宽分组左侧的留白。
- 一条线只穿出两端各自所在的分组框，别的分组框挡路，线和线上的标签都不进去；绕不开时报错，见 uml.md“排版规则”。

```json
{
  "type": "component",
  "title": "表单管理的组成",
  "nodes": [
    { "id": "user", "kind": "actor", "text": "表单设计人员", "row": 1, "col": 1 },
    { "id": "edit", "text": "表单编辑", "row": 2, "col": 1 },
    { "id": "check", "text": "发布校验", "row": 2, "col": 2 },
    { "id": "db", "kind": "database", "text": "表单数据库", "row": 3, "col": 2 },
    { "id": "collect", "kind": "external", "text": "数据填报系统", "row": 2, "col": 3 }
  ],
  "groups": [
    { "id": "svc", "title": "表单管理服务", "stereotype": "service", "members": ["edit", "check"] }
  ],
  "edges": [
    { "from": "user", "to": "edit", "label": "编辑表单" },
    { "from": "edit", "to": "check", "label": "提交校验" },
    { "from": "check", "to": "db", "label": "读写", "arrow": "both" },
    { "from": "check", "to": "collect", "label": "下发", "line": "dashed" }
  ]
}
```

## 画什么

- 上下文图（服务交互关系图）：本系统或本服务画成居中的分组框，框里是它的服务和自有的数据存储；相邻的系统、平台的公共能力（«system»）、角色（«actor»）分在两侧。
- 内部结构图：服务画成分组框，框里是接口层、业务模块（可再套一层分组）和数据访问；调用方在左，数据存储在右。有层次框图时，模块名与层次框图的分区同名。
- 组件按真实的服务和模块划分，不为凑图拆出虚构的内部子组件。
- 节点第一行是名称，下面一两行是说明，如“无状态微服务”“浏览器中的一组页面”。
- 箭头指向被调用的一方，线上写调用的内容，几项内容分行写。两个方向的调用各是一件事时画两条线，各写各的；一来一回是同一件事（请求与应答、读写）时画一条双向箭头。
- 实线实心箭头表示调用；虚线开口箭头表示依赖或间接的关系，如导出的文件、只读的查询。一份文档里虚线的意思统一。
- 外部系统缺省标 «system»；静态文件、导出物这类不是系统的对象写 `"stereotype": "artifact"`。
- 节点 16 个以内，列 4 列以内，分组套一层。节点超过 16 个时 `gen-figure.mjs` 报“需留意”，分组套得更深时报错；列数脚本不数，看图时数。
