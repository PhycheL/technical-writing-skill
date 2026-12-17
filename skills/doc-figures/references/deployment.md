# 部署图

画软件部署在哪些设备和执行环境上、节点之间怎样连接。命令、自检、网格写法见 [uml.md](uml.md)，样例是 `assets/examples/deployment-form-version.json`。

## 定义的写法

- `type`：`deployment`。节点与连线照 uml.md 的网格写法。
- `kind`：`component`（部件，缺省，框里第一行 «component»）、`artifact`（制品，框里第一行 «artifact»，如安装包、导出的文件）、`database`（数据存储，圆柱）、`node`（里面不画部件的运行节点，如一台终端）。
- `text` 的第一行是名称（粗体），其余各行是说明（小一号），如 `"数据目录\n构建产物、日志"`。
- `node` 必写 `stereotype`：`device`（设备，如服务器、计算机、终端）或 `executionEnvironment`（执行环境，如浏览器、虚拟机），画成方框，第一行构造型，下面是名称。别的种类不写 `stereotype`，构造型由脚本按种类加。执行环境写成 `execution environment` 的也认，图里同样画成 UML 的关键字 «executionEnvironment»。
- `groups`：画成框的运行节点（里面放着部件），以及外部边界。每项：
  - `id`：标识，必填，不与节点重名。
  - `kind`：`node`（运行节点，缺省）或 `external`（外部边界）。
  - `title`：名称，必填。运行节点的框是直角实线框，左上角第一行写构造型，下一行写名称（粗体）；外部边界是虚线框，左上角只写名称。
  - `stereotype`：运行节点必填，`device` 或 `executionEnvironment`；外部边界不写。
  - `members`：成员，写节点 id 或分组 id，必填。
- 框的规矩，不合时报错：
  - 部件、制品、数据存储都写进某个运行节点的 `members`。
  - 两个运行节点相套时，只能是设备（`device`）里放执行环境（`executionEnvironment`）：执行环境里放设备、设备里放设备、执行环境里放执行环境都报错，画成框的和 `node` 都算，报错写明是哪两个 id、哪个字段。所以运行节点最多套两层。外部边界不是运行节点，不受这一条限制。
  - 外部边界只圈不属于本系统的运行节点，放在最外层，不放进别的框。
  - 框画在成员所占行列的外围：这个范围里不能有别的节点；不相干的框放在不重叠的行列里；一个成员只归一个框。
- 连线：`line` 为 `solid`（实线，缺省，实心箭头）或 `dashed`（虚线，开口箭头）；`arrow` 为 `none`（不画箭头，缺省）、`end`（箭头在 `to` 一端）、`start`、`both`。`label` 写协议或交换的内容，如“HTTP”“采集任务”。
- 连线的两端是部件、制品、数据存储或 `node`，不接在框上：`from`、`to` 写了框的 id 时报错。
- 线怎样走由脚本定，几条硬规矩见 uml.md“排版规则”。落到部署图上：一条线只穿出两端各自所在的框，别的运行节点框和外部边界都挡路，线和线上的标签都不进去；同一侧的箭头按箭头的宽度隔开，排不下时报错。

```json
{
  "type": "deployment",
  "title": "表单管理分系统的运行环境",
  "nodes": [
    { "id": "page", "text": "表单设计页面", "row": 1, "col": 1 },
    { "id": "form_svc", "text": "表单管理服务", "row": 1, "col": 2 },
    { "id": "db", "kind": "database", "text": "表单数据库", "row": 2, "col": 2 },
    { "id": "terminal", "kind": "node", "stereotype": "device", "text": "离线填报终端", "row": 2, "col": 1 }
  ],
  "groups": [
    { "id": "browser", "stereotype": "executionEnvironment", "title": "浏览器", "members": ["page"] },
    { "id": "server", "stereotype": "device", "title": "应用服务器", "members": ["form_svc", "db"] }
  ],
  "edges": [
    { "from": "page", "to": "form_svc", "label": "HTTP", "arrow": "end" },
    { "from": "form_svc", "to": "db", "label": "读写", "arrow": "end" },
    { "from": "form_svc", "to": "terminal", "label": "导出文件", "line": "dashed", "arrow": "end" }
  ]
}
```

## 画什么

- 一张图画一个系统的运行环境：有哪些设备，设备上有哪些执行环境，各自上面跑哪些部件、放哪些数据，设备之间怎样连接。
- 设备是最外层的运行节点，浏览器、虚拟机这类执行环境放在设备里；只讲运行环境、不必画出设备时，执行环境也可以单独成框。
- 本系统的节点放在中间；不属于本系统的节点圈进外部边界，放在一侧，外部边界的名称写那个系统的名称。
- 实线是节点之间在线的网络连接；虚线是不经网络的间接交换，如导出文件、离线介质。箭头指向接收请求或数据的一方，只表示两端连通时不画箭头。
- 组件图里的虚线表示依赖或间接的关系，部署图里的虚线只表示不经网络：经网络的只读查询在组件图里可以是虚线，在部署图里是实线。两种图各按各的规定。
- 设备名可以带操作系统、处理器架构，如“服务器（Linux x86_64）”，里面的英文用 `render-figures.mjs --allow` 追加放行，并在汇报里说明。
- 节点（部件、制品、数据存储、`node`）16 个以内，超过时 `gen-figure.mjs` 报“需留意”；列 4 列以内，脚本不数，看图时数。
