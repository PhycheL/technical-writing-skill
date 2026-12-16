# 状态图

画有生命周期的对象，如草稿、版本、任务、设备。命令、自检、网格写法见 [uml.md](uml.md)，样例是 `assets/examples/state-form-version.json`。

## 定义的写法

- `type`：`state`。节点与连线照 uml.md 的网格写法。
- `kind`：`state`（状态，圆角框，缺省）、`initial`（初始伪状态）、`final`（终止状态）、`choice`（选择伪状态，菱形）。
- `state` 可加 `activity`：一行内部活动，画在状态名下方的分隔格里，如 `"activity": "每十秒发心跳"`。
- 迁移的 `label` 写“事件[守卫]/动作”，三部分按需取，可以只有事件或只有守卫，可用 `\n` 换行。从 `choice` 引出的迁移只写守卫。
- 自迁移：`from` 与 `to` 相同。缺省画在节点右上角（`from_side` 为 `right`、`to_side` 为 `top`）；换角时写相邻的两侧，如 `"from_side": "bottom", "to_side": "right"`，只写一侧时另一侧自动取相邻的。

```json
{
  "type": "state",
  "title": "终端设备的状态",
  "nodes": [
    { "id": "init", "kind": "initial", "row": 1, "col": 1 },
    { "id": "offline", "text": "离线", "row": 2, "col": 1 },
    { "id": "online", "text": "在线", "activity": "每十秒发心跳", "row": 2, "col": 2 },
    { "id": "busy", "text": "执行任务", "row": 3, "col": 2 },
    { "id": "end", "kind": "final", "row": 3, "col": 1 }
  ],
  "edges": [
    { "from": "init", "to": "offline" },
    { "from": "offline", "to": "online", "label": "注册成功" },
    { "from": "online", "to": "busy", "label": "收到任务" },
    { "from": "busy", "to": "online", "label": "任务结束" },
    { "from": "busy", "to": "busy", "label": "下一项任务" },
    { "from": "online", "to": "offline", "label": "心跳超时" },
    { "from": "offline", "to": "end", "label": "注销" }
  ]
}
```

## 画什么

- 状态是圆角框；状态里持续的活动写在名称下面的分隔格里，如“编辑时自动保存”“内容冻结”。
- 迁移写“事件[守卫]/动作”，如“提交审核[字段完整]/通知审核人”。
- 一个事件按条件去往不同状态时，先到选择伪状态（菱形），再引出只带守卫的迁移：“提交审核”之后，“[有缺漏]”回到草稿，“[字段完整]”进入待审核。
- 待评审、待回滚这类等待裁决的状态，都经选择伪状态同时画出“[批准]”和“[驳回]”两条迁移。
- 除终止状态外，每个状态都有出去的迁移；不跳过中间状态。
- 被拒绝、状态不变的事件画成自迁移，如已发布状态上的“删除字段/拒绝并说明原因”。
- 状态 8 个左右以内，连同伪状态 14 个以内。连同伪状态超过 14 个时 `gen-figure.mjs` 报“需留意”；状态本身的个数脚本不单数，看图时数。

## 已知限制

- 没有复合状态：状态里不能再套状态。要表达一组状态共有的迁移时，拆成两张图，或在每个状态上各画一条。
